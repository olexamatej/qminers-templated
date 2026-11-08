"""Exact account-state action labels by forking a native replay; prefix only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiment_tools.attribution import resolve_attribution
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

DATA = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
PREFIX_END = 1_350_000_684
DATA_PATH = ROOT / 'data/snapshots' / (DATA + '.csv')
FIT_PATH = ROOT / 'experiments/runs/20261108T042902498562Z-45910d25c4bc/folds/1/fit.json'
CONFIG = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                          max_potential_position=1000, position_breach_penalty_per_second=10000.)
FEATURES = ['abs_inventory', 'signed_forecast', 'signed_fv', 'spread', 'log_exit_depth',
            'log_total_depth', 'signed_depth_imbalance', 'volatility', 'depth_change',
            'forecast_depth_change', 'fv_depth_change']


class BranchLabels:
    def __init__(self, strategy, end_us, *, actions=(0, 1), max_samples=None):
        self.strategy = strategy
        self.end_us = end_us
        self.actions = actions
        self.max_samples = max_samples
        self.rows = []
        self.child_fd = None
        self.branch_end = None
        self.last_sample = -10**18
        self.initial = None
        self.child_min_inventory = None
        self.engine = None
        strategy._av_decide = self.decide

    def events(self, path, *, end_us=None):
        for event in ExchangeSimulator.iter_backtest(path, end_us=end_us):
            if self.branch_end is not None and event.timestamp_us >= self.branch_end:
                return
            yield event

    def decide(self):
        s = self.strategy
        if self.child_fd is not None:
            self.child_min_inventory = min(self.child_min_inventory, abs(s.inv))
            return
        now = s.av_now
        if (now < 60_000_000 or now + 5_100_000 >= self.end_us
                or now - self.last_sample < 1_000_000
                or (self.max_samples is not None and len(self.rows) >= self.max_samples)):
            return
        x = s._av_inputs()
        if x is None:
            return
        self.last_sample = now
        initial = {'inventory': s.inv, 'cash': self.engine._cash,
                   'penalty': self.engine._breach_penalty,
                   'pending': len(self.engine._pending), 'orders': len(self.engine.book._orders)}
        children = []
        for action in self.actions:
            read_fd, write_fd = os.pipe()
            pid = os.fork()
            if pid == 0:
                for _, inherited_fd in children:
                    os.close(inherited_fd)
                os.close(read_fd)
                signal.alarm(30)
                self.child_fd = write_fd
                self.branch_end = now + 5_000_000
                self.initial = initial
                self.child_min_inventory = abs(s.inv)
                if action:
                    s.av_until = now + 1_000_000
                return
            os.close(write_fd)
            children.append((pid, read_fd))
        results = []
        errors = []
        for pid, fd in children:
            with os.fdopen(fd) as stream:
                payload = stream.read()
            _, status = os.waitpid(pid, 0)
            if status or not payload:
                errors.append(f'child {pid} status {status}: {payload}')
                continue
            row = json.loads(payload)
            if 'error' in row:
                errors.append(row['error'])
            else:
                assert row['initial'] == initial
                assert row['actual_end_us'] < self.end_us
                results.append(row)
        if errors:
            raise RuntimeError('; '.join(errors))
        value = (results[1]['pnl'] - results[0]['pnl']) / abs(s.inv)
        self.rows.append({'decision_us': now, 'features': x, 'value_per_lot': value,
                          'initial': initial, 'branches': results})
        if len(self.rows) % 100 == 0:
            print(f'labels: {len(self.rows)}, prefix clock {now / 1e6:.1f}s', flush=True)


def replay(end_us, *, actions=(0, 1), max_samples=None):
    strategy = load_strategy_from_file(HERE / 'strategy.py')
    fit = json.loads(FIT_PATH.read_text())
    assert fit['fold']['training'][-1][1] == PREFIX_END
    strategy.COEF, strategy.INTERCEPT = tuple(fit['coef']), fit['intercept']
    labels = BranchLabels(strategy, end_us, actions=actions, max_samples=max_samples)
    engine = ExchangeSimulator(strategy, CONFIG)
    labels.engine = engine
    engine.iter_backtest = labels.events
    try:
        result = engine.run(DATA_PATH, start_us=1095, end_us=end_us)
        if labels.child_fd is not None:
            payload = {'pnl': result.pnl, 'inventory': result.inventory,
                       'penalty': result.breach_penalty, 'actual_end_us': engine.current_ts_us,
                       'last_event_us': engine.last_event_us, 'initial': labels.initial,
                       'minimum_abs_inventory': labels.child_min_inventory}
            with os.fdopen(labels.child_fd, 'w') as stream:
                json.dump(payload, stream)
            os._exit(0)
        return labels.rows, result
    except BaseException as error:
        if labels.child_fd is not None:
            with os.fdopen(labels.child_fd, 'w') as stream:
                json.dump({'error': repr(error)}, stream)
            os._exit(1)
        raise


def self_check():
    rows, result = replay(90_000_000, actions=(0, 0), max_samples=3)
    assert len(rows) == 3
    assert all(r['value_per_lot'] == 0 and r['branches'][0] == r['branches'][1] for r in rows)
    strategy = load_strategy_from_file(HERE / 'baseline.py')
    fit = json.loads(FIT_PATH.read_text())
    strategy.COEF, strategy.INTERCEPT = tuple(fit['coef']), fit['intercept']
    reference = ExchangeSimulator(strategy, CONFIG).run(DATA_PATH, start_us=1095, end_us=90_000_000)
    assert result.model_dump() == reference.model_dump(), (result, reference)
    active_rows, active_result = replay(90_000_000, max_samples=3)
    assert active_result.model_dump() == reference.model_dump()
    assert all(r['branches'][1]['minimum_abs_inventory'] < abs(r['initial']['inventory'])
               for r in active_rows)
    print('PASS: identical continuation forks, parent parity, active flatten reduces inventory.', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-check', action='store_true')
    args = parser.parse_args()
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    if args.self_check:
        self_check()
        return
    assert not (HERE / 'dataset.npz').exists(), 'Preserve the original dataset; do not overwrite.'
    attribution = resolve_attribution(ROOT).model_dump()
    print('attribution:', attribution, flush=True)
    assert hashlib.sha256(DATA_PATH.read_bytes()).hexdigest() == DATA
    started = time.monotonic()
    rows, _ = replay(PREFIX_END)
    import numpy as np
    np.savez_compressed(HERE / 'dataset.npz',
        time_us=np.array([r['decision_us'] for r in rows], dtype=np.int64),
        information_end_us=np.array([max(b['actual_end_us'] for b in r['branches']) for r in rows], dtype=np.int64),
        x=np.array([r['features'] for r in rows]), y=np.array([r['value_per_lot'] for r in rows]))
    (HERE / 'branches.json').write_text(json.dumps(rows, indent=2) + '\n')
    metadata = {'dataset': DATA, 'scope': 'initial-train-prefix', 'end_exclusive_us': PREFIX_END,
        'feature_order': FEATURES, 'attribution': attribution, 'rows': len(rows),
        'runtime_seconds': time.monotonic() - started, 'backend': ExchangeSimulator.__module__,
        'config': CONFIG.model_dump(mode='json'), 'base_fit_sha256': hashlib.sha256(FIT_PATH.read_bytes()).hexdigest(),
        'source_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in [HERE/'dataset.py', HERE/'strategy.py', HERE/'PROTOCOL.md']},
        'artifact_sha256': hashlib.sha256((HERE/'dataset.npz').read_bytes()).hexdigest()}
    (HERE / 'dataset.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(metadata), flush=True)


if __name__ == '__main__':
    main()
