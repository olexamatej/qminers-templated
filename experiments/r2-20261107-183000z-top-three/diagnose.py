"""Observe the frozen full Round 2 policies; assert identical trading results."""
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np
from experiment_tools.attribution import resolve_attribution
from experiment_tools.runner import environment, git_state
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE = Path(__file__).resolve().parent
HASH = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'


def save(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def main():
    name = sys.argv[1]
    assert name in ('hb5', 'g')
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    original = HERE / 'runs' / f'full-20261107T184256Z-{name}'
    expected = json.loads((original / 'result.json').read_text())
    request = json.loads((original / 'request.json').read_text())
    data = ROOT / 'data/snapshots' / f'{HASH}.csv'
    assert hashlib.file_digest(data.open('rb'), 'sha256').hexdigest() == HASH
    assert hashlib.sha256((original / 'strategy.py').read_bytes()).hexdigest() == request['strategy_sha256']
    out = HERE / 'diagnostics' / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + name)
    out.mkdir(parents=True, exist_ok=False)
    shutil.copy2(original / 'strategy.py', out / 'strategy.py')
    shutil.copy2(__file__, out / 'diagnose.py')
    save(out / 'request.json', {'original_run': str(original.relative_to(ROOT)), 'dataset': HASH,
         'attribution': resolve_attribution(ROOT).model_dump(), 'environment': environment(),
         'git': git_state(ROOT), 'config': request['execution_config'],
         'command': [sys.executable, str(Path(__file__).relative_to(ROOT)), name],
         'policy_changes': None, 'sample_policy': 'first valid market snapshot at least 100ms after prior sample; midpoint as-of target timestamps'})
    strategy = load_strategy_from_file(out / 'strategy.py')
    strategy.diag = []
    public, private = strategy.on_order_book_change, strategy.on_private_order_update
    mids, samples, occupation = [], [], np.zeros((10, 5))
    state = {'time': 67, 'inv': 0, 'next': 0}

    def accrue(timestamp):
        t, inv = state['time'], state['inv']
        assert timestamp >= t
        while t < timestamp:
            block = min(t // 600_000_000, 9)
            end = min(timestamp, (block + 1) * 600_000_000) if block < 9 else timestamp
            dt = end - t
            occupation[block] += np.array((dt, dt * inv, dt * abs(inv), dt * (abs(inv) >= 100), dt * (inv > 0)))
            t = end
        state.update(time=timestamp, inv=strategy.inv)

    def on_private(event):
        private(event)
        accrue(event.timestamp_us)

    def on_public(snapshot, trades):
        public(snapshot, trades)
        b = next((o.price for o in snapshot.bids if o.owner == 'market'), 0)
        a = next((o.price for o in snapshot.asks if o.owner == 'market'), 0)
        if not b or a <= b:
            return
        t, mid = snapshot.timestamp_us, (a + b) * .5
        if not mids or mid != mids[-1][1]:
            mids.append((t, mid))
        if t >= state['next']:
            samples.append((t, mid, a - b, strategy.inv, strategy.pred, getattr(strategy, 'cal_r', 1.0)))
            state['next'] = t + 100_000

    strategy.on_order_book_change, strategy.on_private_order_update = on_public, on_private
    engine = ExchangeSimulator(strategy, SimulationConfig(**request['execution_config']))
    started = time.monotonic()
    result = engine.run(data)
    assert result.model_dump(mode='json') == expected, 'Observation changed trading results'
    assert engine.measured_events == 2193064 and engine.last_event_us == 5999996013
    assert result.inventory == strategy.inv
    accrue(engine.current_ts_us)
    assert abs(sum(row[1] * row[3] for row in strategy.diag) - result.inventory) < 1e-8
    assert abs(-sum(row[1] * row[2] * row[3] for row in strategy.diag) - result.cash) < 1e-8
    assert sum(row[3] for row in strategy.diag) == result.traded_volume
    mt, mv = np.array(mids).T
    s = np.array(samples)
    fills = np.array(strategy.diag)

    def mid_at(ts):
        indices = np.searchsorted(mt, ts, side='right') - 1
        return mv[np.maximum(indices, 0)]

    def forecast(mask):
        mask &= (s[:, 0] + 1_005_000 <= engine.last_event_us) & (s[:, 0] >= 60_000_000)
        p = s[mask, 4]
        y = mid_at(s[mask, 0] + 1_005_000) - mid_at(s[mask, 0] + 5000)
        return {'samples': len(p), 'correlation': float(np.corrcoef(p, y)[0, 1]) if len(p) > 1 and np.std(y) else None,
                'slope_through_origin': float(p @ y / (p @ p)) if p @ p else None,
                'mean_prediction': float(p.mean()) if len(p) else None,
                'mean_target': float(y.mean()) if len(y) else None,
                'mean_signed_move': float(np.mean(np.sign(p) * y)) if len(p) else None,
                'calibration_ratio_median': float(np.median(s[mask, 5])) if len(p) else None,
                'fraction_calibration_below_take_floor': float(np.mean(s[mask, 5] < .3)) if len(p) else None}

    def markouts(mask):
        rows = []
        for horizon in (100_000, 1_000_000, 5_000_000):
            selected = fills[mask & (fills[:, 0] + horizon <= engine.last_event_us)]
            q = selected[:, 3]
            mark = selected[:, 1] * (mid_at(selected[:, 0] + horizon) - selected[:, 2])
            rows.append({'horizon_us': horizon, 'fill_events': len(q), 'quantity': int(q.sum()),
                         'quantity_weighted_ticks': float(q @ mark / q.sum()) if q.sum() else None})
        return rows

    blocks = []
    for block in range(10):
        lo, hi = block * 600_000_000, (block + 1) * 600_000_000
        mask = (s[:, 0] >= lo) & (s[:, 0] < hi)
        fmask = (fills[:, 0] >= lo) & (fills[:, 0] < hi)
        duration, signed, absolute, saturated, long = occupation[block]
        blocks.append({'minutes': [block * 10, (block + 1) * 10],
             'mid_change': float(mid_at(hi - 1) - mid_at(lo)), 'mean_inventory': signed / duration,
             'mean_abs_inventory': absolute / duration, 'fraction_at_or_beyond_100': saturated / duration,
             'fraction_long': long / duration, 'forecast': forecast(mask),
             'tail_forecast': forecast(mask & (np.abs(s[:, 4]) > .6) & (s[:, 2] == 1)),
             'quote_markouts': markouts(fmask & (fills[:, 7] != 8)),
             'ioc_markouts': markouts(fmask & (fills[:, 7] == 8))})
    midpoint_pnl = result.cash + result.inventory * mids[-1][1] - result.breach_penalty
    summary = {'status': 'completed', 'name': name, 'original_result_exactly_matched': True,
         'measured_events': engine.measured_events, 'last_market_us': engine.last_event_us,
         'runtime_seconds': time.monotonic() - started, 'result': expected, 'strategy_stats': strategy.stats(),
         'midpoint_terminal_pnl': midpoint_pnl, 'terminal_sweep_cost_vs_midpoint': midpoint_pnl - result.pnl,
         'first_mid': mids[0][1], 'last_mid': mids[-1][1],
         'forecast': forecast(np.ones(len(s), dtype=bool)),
         'tail_forecast': forecast((np.abs(s[:, 4]) > .6) & (s[:, 2] == 1)),
         'quote_markouts': markouts(fills[:, 7] != 8), 'ioc_markouts': markouts(fills[:, 7] == 8),
         'blocks': blocks}
    bulk = ROOT / 'logs/r2-diagnostics' / out.name
    bulk.mkdir(parents=True, exist_ok=False)
    artifacts = {}
    for filename, header, rows in (
        ('mids.csv', ('timestamp_us', 'mid'), mids),
        ('samples.csv', ('timestamp_us', 'mid', 'spread', 'inventory', 'prediction', 'calibration_ratio'), samples),
        ('fills.csv', ('timestamp_us', 'sign', 'price', 'quantity', 'ahead', 'prediction', 'inventory_before', 'order_kind', 'bid', 'ask'), strategy.diag)):
        with (bulk / filename).open('x', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(header)
            writer.writerows(rows)
        artifacts[filename] = {'path': str((bulk / filename).relative_to(ROOT)),
                               'sha256': hashlib.sha256((bulk / filename).read_bytes()).hexdigest()}
    save(out / 'artifacts.json', artifacts)
    save(out / 'outcome.json', summary)
    print(json.dumps({'directory': str(out), **summary}), flush=True)


if __name__ == '__main__':
    main()
