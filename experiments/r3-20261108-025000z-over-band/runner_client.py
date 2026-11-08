"""Submit generated strategy variants to the HTTP upload runner (runner/README.md) and collect fold results.

usage: runner_client.py <base_strategy.py> <configs.json> <out.jsonl> [--inflight 30] [--src-dir DIR]
configs.json: list of {"name": str, "params": {CONSTANT: value}, "base": optional alternative base path}
RUNNER_URL is read from the repository .env (never printed). Each variant is the base file with class-level
constant lines replaced, so the uploaded file is a standalone strategy. Already-recorded names are skipped.
"""
import argparse
import hashlib
import json
import re
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import os
ATTRIBUTION = {'X-Member': 'Padias', 'X-Model': os.environ.get('SWEEP_MODEL','none'), 'X-Reasoning-Effort': os.environ.get('SWEEP_EFFORT','none')}
EXPERIMENT = 'r3-20261108-025000z-over-band'


def runner_url(env_path):
    for line in Path(env_path).read_text().splitlines():
        if line.startswith('RUNNER_URL='):
            return line.split('=', 1)[1].strip().strip('"\'')
    raise SystemExit('RUNNER_URL missing from .env')


def generate(base_src, params):
    src = base_src
    for key, value in params.items():
        pattern = re.compile(rf'^    {key} = .*$', re.M)
        if len(pattern.findall(src)) != 1:
            raise KeyError(f'constant {key} not found exactly once')
        src = pattern.sub(f'    {key} = {value!r}', src, count=1)
    return src


def request(url, data=None, headers=None, timeout=60):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method='POST' if data else 'GET')
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def submit_and_wait(base_url, name, src, hypothesis):
    headers = {**ATTRIBUTION, 'Content-Type': 'text/x-python', 'X-Hypothesis': hypothesis[:400]}
    delay = 5
    while True:
        try:
            job = request(f'{base_url}/jobs', data=src.encode(), headers=headers)['job']
            break
        except urllib.error.HTTPError as e:
            if e.code == 409:
                time.sleep(delay)
                delay = min(delay * 1.5, 30)
                continue
            raise RuntimeError(f'submit {name}: HTTP {e.code} {e.read()[:300]!r}')
    started = time.time()
    while True:
        time.sleep(4)
        try:
            res = request(f'{base_url}/jobs/{job}')
        except (urllib.error.URLError, TimeoutError):
            continue
        status = (res.get('outcome') or {}).get('status')
        if status in ('completed', 'failed'):
            return job, res, time.time() - started
        if time.time() - started > 1500:
            return job, {'outcome': {'status': 'client-timeout'}}, time.time() - started


def compact(res):
    out = res.get('outcome') or {}
    folds = []
    for f in out.get('folds') or []:
        m = f.get('metrics', {})
        folds.append({k: m.get(k) for k in ('pnl', 'breach_penalty', 'fills', 'traded_volume', 'inventory',
                                            'drawdown_sampled', 'abs_inventory_q50', 'abs_inventory_q95')})
    row = {'status': out.get('status'), 'error': out.get('error'), 'folds': folds,
           'runtime_seconds': out.get('runtime_seconds'), 'run_id': res.get('run')}
    for key in ('request', 'evaluation', 'run'):
        if isinstance(res.get(key), dict):
            row[key + '_keys'] = sorted(res[key])[:20]
    if folds and all(f['pnl'] is not None for f in folds):
        row['total_pnl'] = sum(f['pnl'] for f in folds)
        row['positive_folds'] = sum(f['pnl'] > 0 for f in folds)
        row['total_penalty'] = sum(f['breach_penalty'] for f in folds)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base')
    ap.add_argument('configs')
    ap.add_argument('out')
    ap.add_argument('--inflight', type=int, default=30)
    ap.add_argument('--env', default='.env', help='file containing RUNNER_URL= (kept out of Git)')
    ap.add_argument('--src-dir', default=None, help='also save each generated source here')
    ap.add_argument('--raw-dir', default=None, help='save the full runner response JSON here')
    a = ap.parse_args()
    base_url = runner_url(a.env)
    base_src = Path(a.base).read_text()
    cfgs = json.loads(Path(a.configs).read_text())
    outp = Path(a.out)
    done = set()
    if outp.exists():
        done = {json.loads(line)['name'] for line in outp.read_text().splitlines() if line.strip()}
    lock = threading.Lock()

    def work(cfg):
        src = generate(Path(cfg['base']).read_text() if cfg.get('base') else base_src, cfg['params'])
        digest = hashlib.sha256(src.encode()).hexdigest()
        if a.src_dir:
            Path(a.src_dir).mkdir(parents=True, exist_ok=True)
            (Path(a.src_dir) / f"{cfg['name']}.py").write_text(src)
        hyp = f"{EXPERIMENT} {cfg['name']}: " + json.dumps(cfg['params'], sort_keys=True)
        try:
            job, res, wall = submit_and_wait(base_url, cfg['name'], src, hyp)
            row = {'name': cfg['name'], 'params': cfg['params'], 'base': cfg.get('base', a.base),
                   'sha256': digest, 'job': job, 'wall_seconds': round(wall, 1), **compact(res)}
            if a.raw_dir:
                Path(a.raw_dir).mkdir(parents=True, exist_ok=True)
                (Path(a.raw_dir) / f"{cfg['name']}.json").write_text(json.dumps(res))
        except Exception as e:  # keep failures recorded
            row = {'name': cfg['name'], 'params': cfg['params'], 'sha256': digest, 'status': 'client-error',
                   'error': repr(e)}
        with lock, outp.open('a') as f:
            f.write(json.dumps(row) + '\n')
        print(cfg['name'], row.get('status'), row.get('total_pnl'), flush=True)

    todo = [c for c in cfgs if c['name'] not in done]
    with ThreadPoolExecutor(max_workers=a.inflight) as ex:
        list(ex.map(work, todo))


if __name__ == '__main__':
    main()
