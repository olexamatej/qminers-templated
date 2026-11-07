"""Frozen comparison on locked Round 1 train; pass the shared engine checkout."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(sys.argv[1]).resolve()
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from experiment_tools.runner import environment, git_state
from experiment_tools.store import digest, new_id, utc_now
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator._native_manifest import SOURCES

DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
TAPE = ROOT / 'data' / 'snapshots' / f'{DATASET}.csv'
START, END = 8661, 7200000000


def write(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert digest(TAPE) == DATASET
    worktree = HERE.parents[1]
    source_names = set(SOURCES) | {'simulator/strategy.py', 'simulator/main.py', 'pyproject.toml', 'uv.lock'}
    source_hashes = {name: digest(ROOT / name) for name in sorted(source_names)}
    assert all(digest(worktree / name) == value for name, value in source_hashes.items())
    native_module = sys.modules[ExchangeSimulator.__module__]
    native = {'module': ExchangeSimulator.__module__, 'binary_sha256': digest(native_module.__file__),
              'source_sha256': source_hashes}
    for label in ('original', 'current'):
        directory = HERE / 'runs' / f'{new_id()}-{label}'
        directory.mkdir(parents=True, exist_ok=False)
        shutil.copyfile(HERE / f'{label}.py', directory / 'strategy.py')
        config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                                  max_potential_position=1000, position_breach_penalty_per_second=10000)
        write(directory / 'provenance.json', {
            'created_utc': utc_now(), 'label': label, 'dataset': DATASET, 'data_file': str(TAPE),
            'start_us': START, 'end_us': END, 'strategy_sha256': digest(directory / 'strategy.py'),
            'script_sha256': digest(Path(__file__)), 'engine': native, 'environment': environment(),
            'engine_git': git_state(ROOT), 'experiment_git': git_state(worktree),
            'config': config.model_dump(mode='json'),
            'command': [sys.executable, str(Path(__file__).resolve()), str(ROOT)],
            'account_mode': 'flat-cold-start-market-history-eof-drain-v1',
        })
        started = time.monotonic()
        try:
            strategy = load_strategy_from_file(directory / 'strategy.py')
            peak_inventory = [0]
            private = strategy.on_private_order_update
            def on_private(event):
                private(event)
                peak_inventory[0] = max(peak_inventory[0], abs(strategy.inventory))
            strategy.on_private_order_update = on_private
            engine = ExchangeSimulator(strategy, config)
            result = engine.run(TAPE, start_us=START, end_us=END)
            points = engine.pnl_curve(result.pnl)
            write(directory / 'result.json', result.model_dump(mode='json'))
            write(directory / 'metadata.json', {
                'last_market_event_us': engine.last_event_us, 'actual_end_us': engine.current_ts_us,
                'measured_events': engine.measured_events, 'engine': ExchangeSimulator.__module__,
            })
            with (directory / 'pnl.csv').open('x', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(['timestamp_us', 'pnl'])
                writer.writerows(points)
            peak = drawdown = 0
            for _, pnl in points:
                peak = max(peak, pnl)
                drawdown = max(drawdown, peak - pnl)
            assert engine.measured_events == 2646627 and engine.last_event_us < END
            assert result.breach_penalty == 0 and peak_inventory[0] <= 100
            assert digest(TAPE) == DATASET
            outcome = {'status': 'completed', 'exit_code': 0, 'metrics': result.model_dump(mode='json'),
                       'drawdown_sampled': drawdown, 'max_abs_inventory': peak_inventory[0]}
        except Exception as error:
            outcome = {'status': 'failed', 'exit_code': 1, 'error': repr(error)}
            raise
        finally:
            outcome.update(runtime_seconds=time.monotonic() - started, finished_utc=utc_now())
            write(directory / 'outcome.json', outcome)
            print(json.dumps({'run': directory.name, **outcome}), flush=True)
