"""Bounded remote evaluator; private URL is supplied only through the environment.

Saved request.json is explicitly a client receipt, not a server filesystem receipt.
POST ambiguity stops that candidate rather than risking duplicate execution.
"""
import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
DATASET = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
ATTR = {'member': 'Dominik Huml', 'model': 'gpt-6-astra', 'reasoning_effort': 'high'}
FULL = {'status': 'unavailable', 'pnl': None, 'reason': 'Verified remote API only offers expanding WF; continuous full replay mode unavailable.', 'start_us': 67, 'end_us': 5999996014, 'account_mode': 'continuous cold-start replay, not sum of folds'}


def save(path, obj):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(obj, indent=2) + '\n')
    temp.replace(path)


def generate(source, params):
    for key, value in params.items():
        source, count = re.subn(r'^    ' + re.escape(key) + r' = .*$',
                                '    ' + key + ' = ' + repr(value), source, flags=re.M)
        if count != 1:
            raise ValueError(f'{key}: expected one constant, found {count}')
    compile(source, '<candidate>', 'exec')
    return source


def call(base, route, data=None, hypothesis=''):
    headers = {'Content-Type': 'text/x-python', 'X-Member': ATTR['member'],
               'X-Model': ATTR['model'], 'X-Reasoning-Effort': ATTR['reasoning_effort'],
               'X-Hypothesis': hypothesis[:500]}
    req = urllib.request.Request(base + '/' + route, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=45) as response:
        return json.load(response)


def safe_error(error):
    # Never persist remote exception URLs, redirect paths or HTTP response bodies.
    return {'type': error.__class__.__name__, 'http_status': getattr(error, 'code', None)}


def run_one(base, spec, health):
    name = spec['name']
    directory = ROOT / 'research/ifj_astra_20261107/runner-records' / ('client-ifj-' + name)
    if (directory / 'outcome.json').exists():
        return
    directory.mkdir(exist_ok=True)
    receipt_path = directory / 'request.json'
    if receipt_path.exists():
        receipt = json.loads(receipt_path.read_text())
        source = (directory / 'source/strategy.py').read_bytes()
    else:
        source = generate((ROOT / spec['base']).read_text(), spec.get('params', {})).encode()
        (directory / 'source').mkdir(exist_ok=True)
        (directory / 'source/strategy.py').write_bytes(source)
        receipt = {'receipt_kind': 'client-generated; original server request not exported',
                   'hypothesis': {'id': spec['experiment'], 'claim': spec.get('hypothesis', spec['name'])},
                   'candidate': {'candidate': name, 'dataset': DATASET},
                   'segment': {'name': 'train', 'start_us': 67, 'end_us': 3600000000},
                   'evaluation': {'protocol': 'expanding-walk-forward-v1', 'folds': 5,
                                  'initial_train_fraction': .375, 'account_mode': 'reset each fold; market prefix reconstruction'},
                   'final': False, 'attribution': ATTR, 'params': spec.get('params', {}),
                   'strategy_sha256': hashlib.sha256(source).hexdigest(), 'source_base': spec['base'],
                   'client_git_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                   'created_utc_epoch': time.time(), 'server_health': health, 'transport_errors': [],
                   'full_tape': FULL, 'job': None}
        save(receipt_path, receipt)
    if not receipt['job']:
        if receipt.get('post_ambiguous'):
            print(name, 'ambiguous upload requires reconciliation', flush=True)
            return
        delay = 5
        for attempt in range(40):
            try:
                result = call(base, 'jobs', source, spec['experiment'] + ' ' + name + ': ' + spec.get('hypothesis', json.dumps(spec.get('params', {}))))
                receipt['job'] = result['job']  # Deliberately discard private poll capability.
                receipt['submitted_utc_epoch'] = time.time()
                save(receipt_path, receipt)
                print(name, 'submitted', receipt['job'], flush=True)
                break
            except urllib.error.HTTPError as error:
                receipt['transport_errors'].append(safe_error(error))
                save(receipt_path, receipt)
                if error.code not in (409, 429):
                    save(directory / 'outcome.json', {'status': 'client-error', 'error': safe_error(error), 'full_tape': FULL})
                    return
                time.sleep(delay)
                delay = min(45, delay * 1.5)
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                receipt['post_ambiguous'] = True
                receipt['transport_errors'].append(safe_error(error))
                save(receipt_path, receipt)
                print(name, 'ambiguous upload; not resubmitting', flush=True)
                return
        if not receipt['job']:
            return
    for poll in range(150):
        time.sleep(10 if poll < 15 else 20)
        try:
            response = call(base, 'jobs/' + receipt['job'])
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            receipt['transport_errors'].append(safe_error(error))
            save(receipt_path, receipt)
            continue
        outcome = response.get('outcome', {})
        if outcome.get('status') not in ('completed', 'failed'):
            continue
        serialized = json.dumps(response)
        if base in serialized or base.rsplit('/', 1)[-1] in serialized:
            raise ValueError('Server response contains private capability; refusing to store')
        save(directory / 'server_response.json', response)
        receipt['run_id'] = response.get('run')
        save(receipt_path, receipt)
        save(directory / 'outcome.json', outcome)
        folds = outcome.get('folds', [])
        metrics = [f.get('metrics', {}) for f in folds]
        result = {'strategy_sha256': receipt['strategy_sha256'], 'dataset': DATASET,
                  'wf': {'status': outcome['status'], 'folds': folds,
                         'aggregate_pnl': sum(m['pnl'] for m in metrics) if len(metrics) == 5 else None,
                         'account_mode': receipt['evaluation']['account_mode']}, 'full_tape': FULL}
        save(directory / 'reported_metrics.json', result)
        print(name, outcome['status'], result['wf']['aggregate_pnl'], flush=True)
        return
    print(name, 'polling budget exhausted; resumable by job ID', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('manifest')
    parser.add_argument('--inflight', type=int, default=28)
    args = parser.parse_args()
    base = os.environ['RUNNER_URL'].rstrip('/')
    health = call(base, 'health')
    assert health['dataset'] == DATASET and health['protocol'] == 'expanding-walk-forward-v1'
    assert health['folds'] == 5 and health['initial_train_fraction'] == .375
    specs = json.loads(Path(args.manifest).read_text())
    assert len({s['name'] for s in specs}) == len(specs)
    limit = min(args.inflight, health['max_parallel_evaluations'])
    print('capacity', health['active_evaluations'], '/', health['max_parallel_evaluations'], 'client_limit', limit, 'candidates', len(specs), flush=True)
    pending = iter(specs)
    exhausted = False
    futures = set()
    refresh_at = 0
    target = 0
    with ThreadPoolExecutor(max_workers=limit) as executor:
        while futures or not exhausted:
            if time.monotonic() >= refresh_at:
                current = call(base, 'health')
                available = current['max_parallel_evaluations'] - current['active_evaluations']
                target = min(limit, len(futures) + available)
                refresh_at = time.monotonic() + 20
            while not exhausted and len(futures) < target:
                spec = next(pending, None)
                if spec is None:
                    exhausted = True
                else:
                    futures.add(executor.submit(run_one, base, spec, health))
            if futures:
                done, futures = wait(futures, timeout=2, return_when=FIRST_COMPLETED)
                for future in done:
                    future.result()
            elif not exhausted:
                time.sleep(2)


if __name__ == '__main__':
    main()
