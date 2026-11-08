"""Run the fixed crypto stress comparison and retain manual run receipts."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib, json, platform, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path('/home/lufy/hackathons/qminers/qminers-templated')
WORK = Path('/home/lufy/hackathons/qminers/.worktrees/qminers-templated/crypto-scale')
EXP = WORK / 'experiments/r1-20261107-crypto-native-scale'
SIM = ROOT / '.venv/bin/exchange-simulator'
STRATEGIES = {'hb5': WORK / 'strategies/hybrid_mm_hb5.py',
              'g': WORK / 'experiments/r1-20261107-151500z-take-replace/strategy.py',
              'g-calm': WORK / 'experiments/r1-20261107-164500z-take-replace-pareto/strategy_gcalm.py'}
DATA = ROOT / 'data/crypto_exchange_scale'

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def run(job):
    symbol, name = job
    folder = EXP / 'runs' / (name + '--' + symbol)
    folder.mkdir(parents=True, exist_ok=False)
    snapshot = folder / 'strategy.py'
    shutil.copyfile(STRATEGIES[name], snapshot)
    tape = DATA / (symbol + '.csv')
    with tempfile.TemporaryDirectory(prefix='crypto-backtest-') as temp:
        log = Path(temp) / 'log'
        command = [str(SIM), '--strategy', str(snapshot), '--backtest', str(tape), '--log-dir', str(log), '--public-depth', '20', '--no-logs']
        provenance = {'attribution': 'LufyCZ / gpt-6.1-terra / high', 'code_commit': 'a3400ae',
                      'strategy_source': str(STRATEGIES[name].relative_to(WORK)), 'strategy_sha256': digest(snapshot),
                      'data': str(tape), 'data_sha256': digest(tape), 'command': command,
                      'started_utc': datetime.now(timezone.utc).isoformat(), 'python': sys.version,
                      'platform': platform.platform(), 'uv_lock_sha256': digest(ROOT / 'uv.lock'),
                      'settings': {'latency_ms': 5, 'public_depth_ticks': 20, 'max_position': 100,
                                   'max_potential_position': 1000, 'penalty_per_second': 10000, 'fees': 0}}
        (folder / 'provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
        (folder / 'provenance.md').write_text('Exact source, hashes, settings, environment and command: [provenance.json](provenance.json). Runtime and status: [outcome.json](outcome.json).\n')
        import shlex
        (folder / 'command.txt').write_text(shlex.join(command) + '\n')
        started = time.monotonic()
        try:
            p = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=1800)
            status, out, err = p.returncode, p.stdout, p.stderr
        except subprocess.TimeoutExpired as e:
            status, out, err = 124, str(e.stdout or ''), str(e.stderr or '') + '\nTimeout after 1800 seconds'
        if (log / 'result.json').exists():
            shutil.copyfile(log / 'result.json', folder / 'result.json')
        if (log / 'metadata.json').exists():
            shutil.copyfile(log / 'metadata.json', folder / 'metadata.json')
        outcome = {'exit_code': status, 'seconds': round(time.monotonic() - started, 3),
                   'finished_utc': datetime.now(timezone.utc).isoformat(), 'stdout': out[-20000:], 'stderr': err[-20000:]}
        (folder / 'outcome.json').write_text(json.dumps(outcome, indent=2) + '\n')
    print(name, symbol, json.dumps(outcome), flush=True)
    return status

def main():
    module = subprocess.check_output([str(ROOT / '.venv/bin/python'), '-c', 'from simulator.simulator import ExchangeSimulator; print(ExchangeSimulator.__module__)'], cwd=ROOT, text=True).strip()
    if module != 'simulator._engine_native':
        raise RuntimeError('Native simulator required')
    (EXP / 'runs').mkdir(exist_ok=False)
    with ThreadPoolExecutor(max_workers=3) as pool:
        statuses = list(pool.map(run, [(s, n) for s in ('btcusd', 'ethusd') for n in STRATEGIES]))
    return int(any(statuses))

if __name__ == '__main__':
    raise SystemExit(main())
