"""Temporary, secret-URL upload service for the existing Round 2 evaluator."""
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
import uuid

DATASET = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
MAX_UPLOAD = 1024 * 1024


def evaluate(root):
    sys.path.insert(0, str(root))
    from experiment_tools.store import Store
    store = Store(root)
    meta = json.loads((root / 'upload.json').read_text())
    store.add_hypothesis(dict(id='upload', revision=1, claim=meta['hypothesis'],
                             rationale='User supplied policy; infrastructure makes no improvement claim.',
                             success_criterion='Complete all five locked Round 2 train folds.'))
    store.add_candidate(dict(candidate='upload', hypothesis_revision='upload-r1',
                             dataset=DATASET, strategy='strategy.py'))
    command = [sys.executable, 'experiment.py', 'run', '--config', 'experiments/configs/upload.json',
               '--member', meta['member'], '--model', meta['model'], '--effort', meta['effort']]
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    (root / 'response.json').write_text(result.stdout)
    (root / 'evaluation.stderr').write_text(result.stderr)
    return result.returncode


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
    for key, value in dict(HOME='/tmp', PATH='/usr/bin:/bin', QMINERS_FOLD_JOBS='5',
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
                    process.wait(timeout=1020)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                    raise TimeoutError('Compilation/evaluation exceeded 17 minutes')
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
                                    'initial_train_fraction': 0.375, 'dataset': DATASET})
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
            self.server.save(job, {'outcome': {'status': 'running'}})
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
        if json.loads(path.read_text()).get('outcome', {}).get('status') == 'running':
            path.write_text(json.dumps({'outcome': {'status': 'failed', 'error': 'Service restarted'}}))
    Server(('127.0.0.1', args.port), args.repo.resolve(), args.state.resolve(),
           args.runtime.resolve(), secret, args.workers).serve_forever()


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '_evaluate':
        raise SystemExit(evaluate(Path(sys.argv[2])))
    main()
