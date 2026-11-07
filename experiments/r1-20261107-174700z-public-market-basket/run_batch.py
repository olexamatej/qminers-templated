from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib, json, os, platform, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path('/home/lufy/hackathons/qminers/qminers-templated')
WORK = Path('/home/lufy/hackathons/qminers/.worktrees/qminers-templated/public-basket')
EXP = WORK / 'experiments/r1-20261107-174700z-public-market-basket'
PYTHON = ROOT / '.venv/bin/python'
SIM = ROOT / '.venv/bin/exchange-simulator'
RUNS = EXP / 'runs'
DATA = ROOT / 'data'
STRATEGIES = {
    'hb5': WORK / 'strategies/hybrid_mm_hb5.py',
    'g': WORK / 'experiments/r1-20261107-151500z-take-replace/strategy.py',
    'g-calm': WORK / 'experiments/r1-20261107-164500z-take-replace-pareto/strategy_gcalm.py',
}

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def now():
    return datetime.now(timezone.utc).isoformat()

def run(job):
    name, data_path, data_hash, strategy_name, strategy_path = job
    run_id = strategy_name + '--' + name
    directory = RUNS / run_id
    directory.mkdir(parents=True, exist_ok=False)
    snap = directory / 'strategy.py'
    shutil.copyfile(strategy_path, snap)
    with tempfile.TemporaryDirectory(prefix='public-basket-') as tmp:
        log = Path(tmp) / 'log'
        command = [str(SIM), '--strategy', str(snap), '--backtest', str(data_path), '--log-dir', str(log), '--public-depth', '20', '--no-logs']
        request = {'run_id': run_id, 'source_path': str(strategy_path.relative_to(WORK)), 'strategy_sha256': sha(snap), 'dataset_path': str(data_path), 'dataset_sha256': data_hash, 'commit': '3faf84e', 'attribution': {'member': 'LufyCZ', 'model': 'gpt-6.1-terra', 'effort': 'high'}, 'command': command, 'python': sys.version, 'platform': platform.platform(), 'uv_lock_sha256': sha(ROOT / 'uv.lock'), 'settings': {'public_depth': 20, 'delay_ms': 5, 'max_position': 100, 'max_potential_position': 1000, 'penalty_per_second': 10000, 'fees': 0}, 'started_utc': now()}
        (directory / 'provenance.json').write_text(json.dumps(request, indent=2) + '\n')
        started = time.monotonic()
        try:
            p = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=1800)
            status, stdout, stderr = p.returncode, p.stdout, p.stderr
        except subprocess.TimeoutExpired as e:
            status, stdout, stderr = 124, str(e.stdout or ''), str(e.stderr or '') + '\nTimeout after 1800s'
        outcome = {'exit_code': status, 'seconds': round(time.monotonic() - started, 3), 'finished_utc': now(), 'stdout': stdout[-20000:], 'stderr': stderr[-20000:]}
        if (log / 'result.json').exists():
            shutil.copyfile(log / 'result.json', directory / 'result.json')
        if (log / 'metadata.json').exists():
            shutil.copyfile(log / 'metadata.json', directory / 'metadata.json')
        (directory / 'outcome.json').write_text(json.dumps(outcome, indent=2) + '\n')
    print(json.dumps({'run': run_id, 'exit': status, 'seconds': outcome['seconds']}), flush=True)
    return status

def main():
    assert subprocess.check_output([str(PYTHON), '-c', 'from simulator.simulator import ExchangeSimulator; print(ExchangeSimulator.__module__)'], cwd=ROOT, text=True).strip() == 'simulator._engine_native'
    RUNS.mkdir(exist_ok=False)
    prefix = Path('/tmp/qminers-public-basket-round1-train.csv')
    with (DATA / 'round1.csv').open('rb') as source, prefix.open('xb') as dest:
        dest.write(source.readline())
        for line in source:
            if float(line.split(b',', 1)[0]) >= 7200:
                break
            dest.write(line)
    datasets = [(p.stem, p) for p in sorted((DATA / 'backtest_suite').glob('*.csv'))]
    assert len(datasets) == 10
    datasets.extend([('old-sample', DATA / 'sample_v2.csv'), ('round1-train', prefix)])
    paths = [(name, p, sha(p)) for name, p in datasets]
    (EXP / 'datasets.json').write_text(json.dumps([{'id': n, 'path': str(p), 'sha256': h} for n,p,h in paths], indent=2) + '\n')
    jobs = [(n, p, h, s, sp) for n,p,h in paths for s,sp in STRATEGIES.items()]
    print('Starting ' + str(len(jobs)) + ' runs with 3 workers', flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        failures = sum(f.result() != 0 for f in as_completed([pool.submit(run, j) for j in jobs]))
    print('Completed all runs; failures=' + str(failures), flush=True)
    return 1 if failures else 0

if __name__ == '__main__':
    raise SystemExit(main())
