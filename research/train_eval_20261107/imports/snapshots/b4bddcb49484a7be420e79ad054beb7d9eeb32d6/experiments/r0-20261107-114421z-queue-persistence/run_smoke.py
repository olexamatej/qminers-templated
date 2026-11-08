"""Reproduce synthetic integration evidence; refuses to overwrite any run.

Not an economic validation runner. Uses the official CLI, then an instrumented
API replay of the identical source/tape and asserts equality of all result fields.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else 'smoke-01'
    source = (HERE / 'strategy.py').read_text()
    signal = 'self.signal_enabled = True' in source
    variants = [('blind', None), ('deep', None), ('gemini', None)] if signal else [('requote', False), ('keep', True)]
    fixture = HERE / 'fixtures' / 'fifo.csv'
    fixture.parent.mkdir(exist_ok=True)
    tape = '''Time,Operation,OrderId,Side,Volume,Price,Lifespan
0,Insert,a,B,3,100,G
0.001,Insert,b,B,5,100,G
0.002,Insert,ask,A,20,140,G
0.008,Insert,c,B,7,100,G
0.009,Cancel,a,,,,
0.010,Insert,sell1,A,2,100,F
0.011,Insert,higher,B,2,101,G
0.017,Cancel,higher,,,,
0.018,Insert,sell2,A,3,100,F
0.019,Insert,better,B,1,130,G
0.020,Cancel,better,,,,
0.021,Insert,sell3,A,3,100,F
0.040,Insert,buy,A,1,140,F
'''
    if fixture.exists():
        assert fixture.read_text() == tape
    else:
        fixture.write_text(tape)
    spec = importlib.util.spec_from_file_location('queue_diagnostics', HERE / 'diagnostics.py')
    diag_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(diag_module)
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    for variant, persistence in variants:
        run_id = f'{prefix}-{variant}'
        run = HERE / 'runs' / run_id
        run.mkdir(parents=True, exist_ok=False)
        snapshot = source
        if signal:
            snapshot = snapshot.replace("self.queue_policy = 'blind'", f"self.queue_policy = '{variant}'")
        else:
            snapshot = snapshot.replace('self.persistence = True', f'self.persistence = {persistence}')
        (run / 'strategy.py').write_text(snapshot)
        log = ROOT / 'logs' / HERE.name / run_id
        if log.exists():
            raise FileExistsError(log)
        command = [sys.executable, '-m', 'simulator.main', '--strategy', str(run / 'strategy.py'),
                   '--backtest', str(fixture), '--log-dir', str(log), '--public-depth', '20']
        (run / 'command.txt').write_text(shlex.join(command) + '\n')
        started = datetime.now(timezone.utc).isoformat()
        provenance = {
            'started_utc': started, 'commit': commit, 'strategy_sha256': sha(run / 'strategy.py'),
            'input_sha256': sha(fixture), 'input': str(fixture), 'origin': 'authored synthetic FIFO fixture; playground only',
            'window_us': [0, 40000], 'warmup': 'book reconstructed from beginning; no splits/tuning',
            'baseline_run': f'{prefix}-' + ('blind' if signal else 'requote'),
            'variant': variant, 'parameters': 'all constants frozen in strategy.py snapshot; quote_size=1 H=90',
            'settings': {'latency_ms': 5, 'public_depth': 20, 'position_limit': 100,
                         'max_potential_position': 1000, 'penalty_per_second': 10000},
            'lockfile_sha256': sha(ROOT / 'uv.lock'), 'python': sys.version,
            'engine_sha256': sha(ROOT / 'simulator/simulator.py'),
            'diagnostics_sha256': sha(HERE / 'diagnostics.py'),
        }
        (run / 'provenance.md').write_text('```json\n' + json.dumps(provenance, indent=2) + '\n```\n')
        began = time.monotonic()
        process = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                                 env={**os.environ, 'PYTHONPATH': str(ROOT)})
        (run / 'stdout.txt').write_text(process.stdout)
        (run / 'stderr.txt').write_text(process.stderr)
        (run / 'exit-code.txt').write_text(str(process.returncode) + '\n')
        with (run / 'provenance.md').open('a') as stream:
            stream.write(f'\nCLI elapsed seconds: {time.monotonic() - began:.6f}; exit: {process.returncode}\n')
        if process.returncode:
            raise RuntimeError(process.stderr)
        for filename in ('result.json', 'metadata.json', 'pnl.csv'):
            shutil.copyfile(log / filename, run / filename)
        strategy = load_strategy_from_file(run / 'strategy.py')
        diag = diag_module.Diagnostics(strategy)
        config = SimulationConfig(order_accept_delay_ms=5, public_depth=20,
            max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000)
        engine = ExchangeSimulator(strategy, config)
        result = engine.run(fixture)
        assert result.model_dump(mode='json') == json.loads((run / 'result.json').read_text())
        assert (strategy.inventory, strategy.cash) == (result.inventory, result.cash)
        summary = diag.finish(engine.current_ts_us, result)
        summary['maker_taker_quantity'] = diag_module.trade_quantities(log / 'trades.csv')
        summary['cli_result_parity'] = True
        (run / 'diagnostics.json').write_text(json.dumps(summary, indent=2) + '\n')
        print(run_id, 'CLI/API parity', result.model_dump(mode='json'))


if __name__ == '__main__':
    main()
