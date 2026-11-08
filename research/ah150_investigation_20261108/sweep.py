"""One-at-a-time sensitivity of the lane-H alarm (Ah150) on the upload runner, fixed fit (X-Fit: fixed, model available 1350 s).

uv run python research/ah150_investigation_20261108/sweep.py   -> sweep.jsonl (per-fold PnL; control = Ah150 defaults)
"""
import json, os, time, importlib.util, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('rc', 'experiments/r3-20261108-025000z-over-band/runner_client.py')
rc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rc)
URL = [l.split('=', 1)[1].strip() for l in open('.env') if l.startswith('RUNNER_URL=')][0]
BASE = open(os.path.join(HERE, 'src/ah150_research.py')).read()
GRID = [('ctrl', {})] + [(f'{k}={v}', {k: v}) for k, vs in {
    'HI_MODE': [0, 1], 'HI_DIRMULT': [-1], 'HI_AGREE': [False],
    'HI_CALM_US': [50_000, 100_000, 300_000, 500_000, 1_000_000], 'HI_SPREAD': [1, 3, 4],
    'HI_CONFIRM_US': [10_000, 20_000, 60_000, 100_000], 'HI_DIR_US': [20_000, 100_000, 200_000],
    'HI_HOLD_US': [50_000, 75_000, 300_000, 600_000], 'HI_TAKE_MAX': [50, 100], 'HI_SLIP': [1, 2]}.items() for v in vs]

def call(path, data=None, headers=None):
    req = urllib.request.Request(URL + path, data=data, headers=headers or {}, method='POST' if data else 'GET')
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())

def run(item):
    name, params = item
    src = rc.generate(BASE, params).encode()
    h = {'Content-Type': 'text/x-python', 'X-Member': 'Padias', 'X-Model': 'claude-opus-5-5', 'X-Reasoning-Effort': 'none',
         'X-Fit': 'fixed', 'X-Model-Available-Us': '1350000000', 'X-Hypothesis': f'Ah150 alarm sensitivity (fixed fit): {name}'}
    while True:
        try: job = call('/jobs', src, h)['job']; break
        except urllib.error.HTTPError as e:
            if e.code == 409: time.sleep(5); continue
            raise
    while True:
        time.sleep(5)
        try: r = call(f'/jobs/{job}')
        except Exception: continue
        if (r.get('status') or r.get('outcome', {}).get('status')) in ('completed', 'failed'): break
    o = r.get('outcome', {}); folds = [f['metrics']['pnl'] for f in o.get('folds', [])]
    out = {'name': name, 'params': params, 'job': job, 'run': r.get('run'), 'status': o.get('status'), 'folds': folds,
           'pnl': sum(folds) if folds else None, 'penalty': sum(f['metrics']['breach_penalty'] for f in o.get('folds', [])),
           'error': o.get('error')}
    print(name, out['pnl'], flush=True); return out

with ThreadPoolExecutor(16) as ex, open(os.path.join(HERE, 'sweep.jsonl'), 'w') as f:
    for out in ex.map(run, GRID): f.write(json.dumps(out) + '\n')
