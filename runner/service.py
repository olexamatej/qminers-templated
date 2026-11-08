"""Temporary, secret-URL upload service for the existing Round 3 evaluator."""
import argparse
import ast
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid

DATASET = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
MAX_UPLOAD = 1024 * 1024
FULL_TAPE_ENABLED = False  # Temporary: restore True to re-enable continuous replays.


def full_replay(root, captured):
    """Continuous replay of the uploaded policy, independent of fold-specific fits."""
    directory = root / 'full-tape'
    directory.mkdir()
    command = [sys.executable, '-c',
               "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'; from simulator.main import main; main()",
               '--strategy', str(captured / 'strategy.py'), '--backtest', f'/data/{DATASET}.csv',
               '--log-dir', str(directory), '--no-logs']
    (directory / 'command.json').write_text(json.dumps(command))
    started = time.monotonic()
    try:
        with (directory / 'stdout.txt').open('w') as stdout, (directory / 'stderr.txt').open('w') as stderr:
            result = subprocess.run(command, cwd=captured, stdout=stdout, stderr=stderr, timeout=900)
        if result.returncode:
            raise RuntimeError((directory / 'stderr.txt').read_text()[-8192:] or f'Worker exited {result.returncode}')
        outcome = {'status': 'completed', 'backend': 'simulator._engine_native',
                   'metrics': json.loads((directory / 'result.json').read_text())}
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        outcome = {'status': 'failed', 'error': str(error)}
    outcome.update(protocol='continuous-full-tape-uploaded-policy-v1', dataset=DATASET,
                   coefficient_policy='uploaded-weights-no-refit', runtime_seconds=time.monotonic()-started)
    (root / 'full-tape.json').write_text(json.dumps(outcome))
    return outcome


def evaluate(root):
    sys.path.insert(0, str(root))
    from experiment_tools.store import Store
    store = Store(root)
    meta = json.loads((root / 'upload.json').read_text())
    store.add_hypothesis(dict(id='upload', revision=1, claim=meta['hypothesis'],
                             rationale='User supplied policy; infrastructure makes no improvement claim.',
                             success_criterion='Complete all five locked Round 3 train folds.'))
    store.add_candidate(dict(candidate='upload', hypothesis_revision='upload-r1',
                             dataset=DATASET, strategy='strategy.py'))
    command = [sys.executable, 'experiment.py', 'run', '--config', 'experiments/configs/upload.json',
               '--member', meta['member'], '--model', meta['model'], '--effort', meta['effort']]
    if meta.get('fit') == 'fixed':
        command += ['--fit', 'fixed', '--model-available-us', str(meta['model_available_us'])]
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    (root / 'evaluation.stderr').write_text(result.stderr)
    try:
        response = json.loads(result.stdout)
    except ValueError:
        response = {'outcome': {'status': 'failed', 'error': result.stderr[-8192:] or 'Evaluator returned no JSON'}}
    response['dataset'] = DATASET
    response['requested_fit'] = meta.get('fit', 'auto')
    response['model_available_us'] = meta.get('model_available_us', 0)
    if response.get('run'):
        request_path = store.run_dir(response['run']) / 'request.json'
        if request_path.exists():
            evaluation = json.loads(request_path.read_text()).get('evaluation', {})
            response['fit'] = evaluation.get('fit')
            response['model_available_us'] = evaluation.get('model_available_us', response['model_available_us'])
    (root / 'walk-forward.json').write_text(json.dumps(response))
    if not FULL_TAPE_ENABLED:
        response['full_tape'] = {'status': 'disabled', 'reason': 'Temporarily disabled for faster iteration'}
    elif response['outcome']['status'] == 'completed':
        response['full_tape'] = full_replay(root, store.run_dir(response['run']) / 'source')
    else:
        response['full_tape'] = {'status': 'not-run', 'error': 'Five-fold evaluation failed'}
    response['status'] = ('completed' if response['outcome']['status'] == 'completed'
                          and response['full_tape']['status'] in ('completed', 'disabled') else 'failed')
    (root / 'response.json').write_text(json.dumps(response))
    return 0 if response['status'] == 'completed' else 1


def sandbox_command(runtime, root):
    # Expose only system tools, the Python runtime, this upload and read-only market data.
    command = ['bwrap', '--unshare-all', '--die-with-parent', '--new-session', '--clearenv',
               '--ro-bind', '/usr', '/usr', '--symlink', 'usr/lib', '/lib',
               '--symlink', 'usr/lib64', '/lib64', '--symlink', 'usr/bin', '/bin',
               '--ro-bind', '/etc/ld.so.cache', '/etc/ld.so.cache',
               '--ro-bind', '/etc/alternatives', '/etc/alternatives',
               '--ro-bind', str(runtime), str(runtime), '--bind', str(root), str(root),
               '--ro-bind', str(runtime.parent / 'data'), '/data',
               '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--chdir', str(root)]
    for key, value in dict(HOME='/tmp', USER='runner', LOGNAME='runner', PATH='/usr/bin:/bin', QMINERS_FOLD_JOBS='5',
                           QMINERS_NATIVE_CACHE=str(root / 'native-cache'),
                           OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1').items():
        command += ['--setenv', key, value]
    return command + [str(runtime / 'venv/bin/python'), str(root / 'service.py'), '_evaluate', str(root)]


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, repo, state, runtime, secret, workers=32):
        super().__init__(address, Handler)
        self.repo, self.state, self.runtime, self.secret = repo, state, runtime, secret
        self.workers = workers
        self.busy = threading.BoundedSemaphore(workers)
        self.running = set()

    def execute(self, directory):
        try:
            for name in ('experiment_tools', 'simulator'):
                shutil.copytree(self.repo / name, directory / name,
                                ignore=shutil.ignore_patterns('__pycache__', '*.so', '_native_manifest.py'))
            for name in ('experiment.py', 'build_native.py', 'pyproject.toml', 'uv.lock'):
                shutil.copy2(self.repo / name, directory / name)
            shutil.copy2(Path(__file__), directory / 'service.py')
            target = directory / 'experiments/datasets'
            target.mkdir(parents=True)
            shutil.copy2(self.repo / f'experiments/datasets/{DATASET}.json', target)
            (directory / 'data').mkdir()
            (directory / 'data/snapshots').symlink_to('/data')
            # Each upload gets its own writable cache; uploaded code cannot poison later builds.
            shutil.copytree(self.runtime / 'native-cache', directory / 'native-cache')
            with (directory / 'process.log').open('w') as log:
                process = subprocess.Popen(sandbox_command(self.runtime, directory), stdout=log,
                                           stderr=log, start_new_session=True)
                try:
                    process.wait(timeout=1920)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                    raise TimeoutError('Compilation and both evaluations exceeded 32 minutes')
            response = directory / 'response.json'
            if response.exists() and response.stat().st_size < 2_000_000:
                result = json.loads(response.read_text())
            else:
                raise RuntimeError('Worker failed; inspect the retained process.log on the node')
            self.save(directory.name, result)
        except Exception as error:
            self.save(directory.name, {'outcome': {'status': 'failed', 'error': str(error)}})
        finally:
            self.running.discard(directory.name)
            self.busy.release()

    def save(self, job, value):
        value.setdefault('dataset', DATASET)
        value.setdefault('status', value.get('outcome', {}).get('status', 'unknown'))
        target = self.state / f'{job}.json'
        temporary = target.with_suffix('.tmp')
        temporary.write_text(json.dumps(value))
        temporary.replace(target)


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(30)

    def log_message(self, *args):
        pass  # Secret URLs must not enter access logs.

    def reply(self, code, value):
        content = json.dumps(value).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(content)
        self.close_connection = True

    def route(self):
        pieces = self.path.split('/')
        if len(pieces) < 3 or not hmac.compare_digest(pieces[1], self.server.secret):
            return None
        return '/'.join(pieces[2:])

    def do_GET(self):
        route = self.route()
        if route == 'health':
            return self.reply(200, {'status': 'ok', 'busy': len(self.server.running) >= self.server.workers,
                                    'active_evaluations': len(self.server.running),
                                    'max_parallel_evaluations': self.server.workers,
                                    'protocol': 'expanding-walk-forward-v1', 'folds': 5,
                                    'initial_train_fraction': 0.375, 'dataset': DATASET,
                                    'full_tape_enabled': FULL_TAPE_ENABLED,
                                    'fit_modes': ['auto', 'fixed'], 'default_fit': 'auto',
                                    'full_tape_protocol': 'continuous-full-tape-uploaded-policy-v1' if FULL_TAPE_ENABLED else None})
        if route and re.fullmatch(r'jobs/[a-f0-9]{32}', route):
            target = self.server.state / f'{route[5:]}.json'
            if target.exists():
                return self.reply(200, json.loads(target.read_text()))
        self.reply(404, {'error': 'Not found'})

    def do_POST(self):
        if self.route() != 'jobs':
            return self.reply(404, {'error': 'Not found'})
        try:
            if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length', [])) != 1:
                raise ValueError('Supply one Content-Length; chunked uploads are unsupported')
            size = int(self.headers['Content-Length'])
            if not 0 < size <= MAX_UPLOAD:
                return self.reply(413, {'error': 'Upload must be 1 byte through 1 MiB'})
            meta = {key: self.headers.get(header, '').strip() for key, header in
                    [('member', 'X-Member'), ('model', 'X-Model'), ('effort', 'X-Reasoning-Effort'),
                     ('hypothesis', 'X-Hypothesis')]}
            if not all(meta.values()):
                raise ValueError('Required: X-Member, X-Model, X-Reasoning-Effort, X-Hypothesis')
            meta['fit'] = self.headers.get('X-Fit', 'auto').strip()
            if meta['fit'] not in ('auto', 'fixed'):
                raise ValueError('X-Fit must be auto or fixed')
            if meta['fit'] == 'fixed':
                available = self.headers.get('X-Model-Available-Us', '').strip()
                if not re.fullmatch(r'[0-9]+', available) or int(available) <= 0:
                    raise ValueError('X-Fit: fixed requires positive integer X-Model-Available-Us')
                meta['model_available_us'] = int(available)
            source = self.rfile.read(size)
            if len(source) != size:
                raise ValueError('Incomplete upload')
            compile(source, 'strategy.py', 'exec', ast.PyCF_ONLY_AST)
        except (ValueError, SyntaxError, UnicodeError) as error:
            return self.reply(400, {'error': str(error)})
        if not self.server.busy.acquire(blocking=False):
            return self.reply(409, {'error': 'All evaluation slots are occupied; retry later'})
        job = uuid.uuid4().hex
        directory = self.server.state / job
        try:
            directory.mkdir()
            (directory / 'strategy.py').write_bytes(source)
            (directory / 'upload.json').write_text(json.dumps(meta))
            self.server.save(job, {'dataset': DATASET, 'outcome': {'status': 'running'}})
            self.server.running.add(job)
            threading.Thread(target=self.server.execute, args=(directory,), daemon=True).start()
        except Exception:
            self.server.running.discard(job)
            self.server.busy.release()
            raise
        self.reply(202, {'job': job, 'poll': f'/{self.server.secret}/jobs/{job}'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repo', 'state', 'runtime', 'secret-file'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--workers', type=int, default=32, help='Maximum simultaneous evaluations (five folds each)')
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('--workers must be positive')
    args.state.mkdir(parents=True, exist_ok=True)
    secret = args.secret_file.read_text().strip()
    if not re.fullmatch(r'[a-f0-9]{64}', secret):
        raise ValueError('Secret must be 32 random bytes, hex encoded')
    # A restart cannot resume a killed evaluation; make stale polls explicit.
    for path in args.state.glob('*.json'):
        record = json.loads(path.read_text())
        if record.get('outcome', {}).get('status') == 'running':
            record.update(status='failed', outcome={'status': 'failed', 'error': 'Service restarted'})
            path.write_text(json.dumps(record))
    Server(('127.0.0.1', args.port), args.repo.resolve(), args.state.resolve(),
           args.runtime.resolve(), secret, args.workers).serve_forever()


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '_evaluate':
        raise SystemExit(evaluate(Path(sys.argv[2])))
    main()
