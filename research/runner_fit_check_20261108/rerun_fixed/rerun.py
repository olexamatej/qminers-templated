"""Resubmit promising runner jobs (positive refit delta vs their control) with X-Fit: fixed.

usage: python rerun.py <rows.json>   (rows.json from the selection step; writes results.jsonl here)
"""
import json, sys, os, time, hashlib, importlib.util, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('rc', 'experiments/r3-20261108-025000z-over-band/runner_client.py')
rc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rc)
URL = [l.split('=', 1)[1].strip() for l in open('.env') if l.startswith('RUNNER_URL=')][0]
CONTROLS = [('P', 'P00', 'research/r3_preevent_20261108/runner/P00.py'), ('P', 'B00', 'research/r3_preevent_20261108/runner/B00.py'),
            ('P', 'H00', 'research/r3_preevent_20261108/runner/H00.py'), ('B', 'base', 'sprint/laneB/base.py'),
            ('L', 'c003_base', 'sprint/laneL/c003_base.py'), ('L', 'c006_base', 'sprint/laneL/c006_base.py'),
            ('O', 'parity', 'experiments/r3-20261108-025000z-over-band/base.py')]

def source(row):
    src = open(row['src']).read()
    if row.get('gen'):
        params, sha = row['gen']
        src = rc.generate(src, params)
        row['sha_match'] = hashlib.sha256(src.encode()).hexdigest() == sha if sha else None
    return src.encode()

def call(path, data=None, headers=None):
    req = urllib.request.Request(URL + path, data=data, headers=headers or {}, method='POST' if data else 'GET')
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())

def run(row):
    src = source(row)
    h = {'Content-Type': 'text/x-python', 'X-Member': 'Padias', 'X-Model': 'claude-opus-5-5', 'X-Reasoning-Effort': 'none',
         'X-Fit': 'fixed', 'X-Model-Available-Us': '1350000000',
         'X-Hypothesis': f"fixed-fit rerun of {row['group']}/{row['name']} (refit job {row.get('refit_job','-')[:12]})"}
    while True:
        try: job = call('/jobs', src, h)['job']; break
        except urllib.error.HTTPError as e:
            if e.code == 409: time.sleep(5); continue
            raise
    while True:
        time.sleep(5)
        try: r = call(f'/jobs/{job}')
        except Exception: continue
        st = r.get('status') or r.get('outcome', {}).get('status')
        if st in ('completed', 'failed'): break
    o = r.get('outcome', {})
    folds = [f['metrics']['pnl'] for f in o.get('folds', [])]
    pen = sum(f['metrics']['breach_penalty'] for f in o.get('folds', []))
    out = {**{k: row.get(k) for k in ('group', 'name', 'src', 'refit_job', 'refit_pnl', 'refit_ctrl', 'delta', 'sha_match')},
           'job': job, 'run': r.get('run'), 'status': st, 'fit': r.get('fit'), 'folds': folds, 'pnl': sum(folds) if folds else None,
           'penalty': pen, 'error': (o.get('error') or r.get('error'))}
    print(row['group'], row['name'], st, out['pnl'], flush=True)
    return out

rows = [r for r in json.load(open(sys.argv[1])) if r['delta'] > 0]
rows = [{'group': g, 'name': n, 'src': s} for g, n, s in CONTROLS] + rows
with ThreadPoolExecutor(12) as ex, open(os.path.join(HERE, 'results.jsonl'), 'w') as f:
    for out in ex.map(run, rows): f.write(json.dumps(out) + '\n')
