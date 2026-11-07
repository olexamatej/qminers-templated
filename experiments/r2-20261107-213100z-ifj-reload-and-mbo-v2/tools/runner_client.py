"""Submit generated strategy variants to the HTTP upload runner and collect fold results.

usage: runner_client.py <base_strategy.py> <configs.json> <out.jsonl> --url-file <path> [--inflight 16]
Never prints or records the secret RUNNER_URL. Retries HTTP 409, 429, 502, 503, 504 with backoff.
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

ATTRIBUTION = {
    'X-Member': 'Padias',
    'X-Model': 'gemini-4-argon',
    'X-Reasoning-Effort': 'low',
}
EXPERIMENT = 'r2-20261107-213100z-ifj-reload-and-mbo-v2'


def load_runner_url(url_file):
    text = Path(url_file).read_text().strip()
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith('RUNNER_URL='):
            return line.split('=', 1)[1].strip().strip('"\'').rstrip('/')
        return line.rstrip('/')
    raise SystemExit('Runner URL file is empty')


def generate(base_src, params):
    src = base_src
    for key, value in params.items():
        pattern = re.compile(rf'^    {key} = .*?(?=\n    [A-Z0-9_]+ = |\n    # |\n    def )', re.M | re.S)
        matches = pattern.findall(src)
        if len(matches) != 1:
            raise KeyError(f'constant {key} matched {len(matches)} times')
        src = pattern.sub(f'    {key} = {value!r}', src, count=1)
    return src


def request(url, data=None, headers=None, timeout=60):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method='POST' if data else 'GET')
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def submit_and_wait(base_url, name, src, hypothesis):
    headers = {**ATTRIBUTION, 'Content-Type': 'text/x-python', 'X-Hypothesis': hypothesis[:400]}
    delay = 4.0
    while True:
        try:
            job = request(f'{base_url}/jobs', data=src.encode(), headers=headers)['job']
            break
        except urllib.error.HTTPError as e:
            if e.code in (409, 429, 502, 503, 504):
                time.sleep(delay)
                delay = min(delay * 1.5, 30.0)
                continue
            body = e.read()[:300]
            raise RuntimeError(f'submit {name}: HTTP {e.code} {body!r}')
        except (urllib.error.URLError, TimeoutError):
            time.sleep(delay)
            delay = min(delay * 1.5, 30.0)
    started = time.time()
    while True:
        time.sleep(3.5)
        try:
            res = request(f'{base_url}/jobs/{job}', timeout=60)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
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
    row = {
        'status': out.get('status'),
        'error': out.get('error'),
        'folds': folds,
        'runtime_seconds': out.get('runtime_seconds'),
        'run_id': res.get('run'),
    }
    if folds and all(f['pnl'] is not None for f in folds):
        row['total_pnl'] = round(sum(f['pnl'] for f in folds), 2)
        row['positive_folds'] = sum(f['pnl'] > 0 for f in folds)
        row['total_penalty'] = round(sum(f['breach_penalty'] for f in folds), 2)
        row['fold_pnls'] = [round(f['pnl'], 1) for f in folds]
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base')
    ap.add_argument('configs')
    ap.add_argument('out')
    ap.add_argument('--url-file', required=True)
    ap.add_argument('--inflight', type=int, default=16)
    ap.add_argument('--src-dir', default=None)
    a = ap.parse_args()
    base_url = load_runner_url(a.url_file)
    base_src = Path(a.base).read_text()
    cfgs = json.loads(Path(a.configs).read_text())
    outp = Path(a.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if outp.exists():
        for line in outp.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get('status') == 'completed':
                    done.add(r['name'])
    lock = threading.Lock()

    def work(cfg):
        src = generate(Path(cfg['base']).read_text() if cfg.get('base') else base_src, cfg.get('params', {}))
        digest = hashlib.sha256(src.encode()).hexdigest()
        if a.src_dir:
            Path(a.src_dir).mkdir(parents=True, exist_ok=True)
            (Path(a.src_dir) / f"{cfg['name']}.py").write_text(src)
        hyp = cfg.get('hypothesis') or (f"{EXPERIMENT} {cfg['name']}: " + json.dumps(cfg.get('params', {}), sort_keys=True))
        try:
            job, res, wall = submit_and_wait(base_url, cfg['name'], src, hyp)
            row = {
                'name': cfg['name'],
                'params': cfg.get('params', {}),
                'base': cfg.get('base', a.base),
                'sha256': digest,
                'job': job,
                'wall_seconds': round(wall, 1),
                **compact(res),
            }
        except Exception as e:
            row = {
                'name': cfg['name'],
                'params': cfg.get('params', {}),
                'sha256': digest,
                'status': 'client-error',
                'error': repr(e),
            }
        with lock, outp.open('a') as f:
            f.write(json.dumps(row) + '\n')
        print(f"{cfg['name']:32s} {row.get('status')} pnl={row.get('total_pnl')} pen={row.get('total_penalty')} folds={row.get('fold_pnls')}", flush=True)

    todo = [c for c in cfgs if c['name'] not in done]
    print(f'Submitting {len(todo)} configs (skipping {len(done)} completed) with inflight={a.inflight}...', flush=True)
    with ThreadPoolExecutor(max_workers=a.inflight) as ex:
        list(ex.map(work, todo))


if __name__ == '__main__':
    main()
