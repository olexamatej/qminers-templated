"""Reproducible HB5 CV. Run development first, then explicit --holdout after selection.

From repo root: .venv/bin/python experiments/r1-20261107-165500z-hb5-cross-validation/run.py --data /path/round1.csv
"""
from __future__ import annotations
import argparse
from array import array
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np
from experiment_tools.attribution import resolve_attribution
from experiment_tools.runner import environment, git_state
from experiment_tools.time_splits import Fold, folds, LOOKBACK, LABEL_END, DEVELOPMENT_END
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
from simulator.models import OrderStatus

HERE = Path(__file__).resolve().parent
HASH = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
SOURCE = ROOT / 'strategies/hybrid_mm_hb5.py'


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def config():
    return SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                            position_breach_penalty_per_second=10000., order_accept_delay_ms=5)


class Observer(BaseStrategy):
    """Parent observe.py's market-only L1/L2/flow recorder; packed rows bound RAM."""
    def __init__(self):
        super().__init__()
        self.rows = array('q')

    def on_order_book_change(self, s, trades):
        b = s.bids[0].price if s.bids else 0
        a = s.asks[0].price if s.asks else 0
        bq = aq = bq2 = aq2 = nb = na = 0
        for o in s.bids:
            if o.price == b:
                bq += o.quantity
                nb += 1
            elif o.price == b - 1:
                bq2 += o.quantity
            else:
                break
        for o in s.asks:
            if o.price == a:
                aq += o.quantity
                na += 1
            elif o.price == a + 1:
                aq2 += o.quantity
            else:
                break
        bv = sum(t.quantity for t in trades if t.book_side == 'ask')
        sv = sum(t.quantity for t in trades if t.book_side == 'bid')
        if b and a and a > b:
            self.rows.extend((s.timestamp_us, b, a, bq, aq, bq2, aq2, nb, na, bv, sv))

    def on_private_order_update(self, event):
        pass


def prepare(data, cache):
    """Parent cv_fit.py / fit_v2.py features and demeaned 1.005 s target.

    Only [0,9600) is replayed. Every row's actual feature dependency start is
    tracked, including a stale last-mid-change anchor older than 60 seconds.
    """
    cache.mkdir(parents=True, exist_ok=True)
    obs = Observer()
    sim = ExchangeSimulator(obs, config())
    sim.run(data, start_us=0, end_us=DEVELOPMENT_END)
    d = np.frombuffer(obs.rows, dtype=np.int64).reshape(-1, 11)
    np.save(cache / 'market.npy', d)
    del sim, obs, d
    d = np.load(cache / 'market.npy', mmap_mode='r')
    ts = d[:, 0]
    mid = (d[:, 1] + d[:, 2]) * .5
    spread = d[:, 2] - d[:, 1]
    bq, aq, bq2, aq2 = (d[:, k] for k in (3, 4, 5, 6))
    qi = (bq - aq) / (bq + aq)
    cf = np.cumsum(d[:, 9] - d[:, 10])
    cv = np.cumsum(d[:, 9] + d[:, 10])
    def back(w):
        return np.maximum(np.searchsorted(ts, ts - w, side='right') - 1, 0)
    def win(cs, w):
        return cs - cs[back(w)]
    change = np.r_[True, np.diff(mid) != 0]
    last = np.maximum.accumulate(np.where(change, np.arange(len(ts)), 0))
    tsl = np.log1p((ts - ts[last]) / 1000.)
    direction = np.sign(np.r_[0., np.diff(mid)])[last]
    f1 = np.tanh(win(cf, 1_000_000) / 1000.)
    x = np.lib.format.open_memmap(cache / 'features.npy', mode='w+', dtype='float64', shape=(len(ts), 26))
    x[:, 0] = 1
    # Exact parent feature order. Assign one at a time to bound memory.
    x[:, 1] = qi
    x[:, 2] = qi ** 3
    x[:, 3] = qi * (spread > 1)
    x[:, 4] = (bq2 - aq2) / (bq2 + aq2 + 1)
    x[:, 5] = np.tanh(win(cf, 100_000) / 300.)
    x[:, 6] = f1
    x[:, 7] = np.tanh(win(cf, 10_000_000) / 3000.)
    for col, lag in ((8, 1_000_000), (9, 10_000_000), (10, 60_000_000), (24, 100_000), (25, 300_000)):
        x[:, col] = mid - mid[back(lag)]
    x[:, 11] = (spread % 2 == 1) * np.sign(qi)
    x[:, 12] = (bq + bq2 - aq - aq2) / (bq + bq2 + aq + aq2)
    x[:, 13] = (d[:, 7] - d[:, 8]) / (d[:, 7] + d[:, 8])
    x[:, 14] = np.tanh(win(cf, 300_000) / 500.)
    x[:, 15] = np.tanh(win(cf, 3_000_000) / 2000.)
    x[:, 16] = np.log1p(win(cv, 1_000_000))
    x[:, 17] = tsl
    x[:, 18] = direction
    x[:, 19] = direction / (1 + tsl)
    x[:, 20] = qi * f1
    x[:, 21] = spread > 1
    x[:, 22] = np.log1p(bq)
    x[:, 23] = np.log1p(aq)
    x.flush()
    label_end = ts + LABEL_END
    y = mid[np.searchsorted(ts, label_end, side='right') - 1] - mid[np.searchsorted(ts, ts + 5000, side='right') - 1]
    # The 60 s lag uses the last mid change at/before its cutoff; its
    # timestamp can be older than the nominal lookback. Include lastdir/tsl.
    info_start = np.minimum(ts - LOOKBACK, ts[last[back(LOOKBACK)]])
    np.savez(cache / 'labels.npz', ts=ts, y=y, information_start=info_start,
             information_end=label_end, label_available=label_end <= ts[-1])
    save(HERE / 'extraction.json', {'rows': len(ts), 'first_us': int(ts[0]), 'last_us': int(ts[-1]),
         'end_exclusive_us': DEVELOPMENT_END, 'feature_order': list(load_strategy_from_file(SOURCE).FEATS),
         'source': 'market-only parent observe.py + cv_fit.py, no holdout replay'})


def fit(fold, cache, directory):
    z = np.load(cache / 'labels.npz')
    mask = fold.training_mask(z['information_start'], z['information_end']) & z['label_available']
    assert mask.sum() > 26
    lo, hi = fold.validation
    assert not np.any(mask & (z['information_end'] >= lo) & (z['information_start'] < hi))
    x = np.load(cache / 'features.npy', mmap_mode='r')
    y = z['y'][mask]
    # Parent fit_v2 convention: demean training target, include intercept,
    # fit ordinary least squares with no scaling or hyperparameter search.
    beta, _, rank, singular = np.linalg.lstsq(x[mask], y - y.mean(), rcond=None)
    result = {'intercept': float(beta[0]), 'coef': beta[1:].tolist(), 'training_rows': int(mask.sum()),
              'target_mean_removed': float(y.mean()), 'rank': int(rank),
              'mask_sha256': hashlib.sha256(np.packbits(mask).tobytes()).hexdigest(),
              'first_training_us': int(z['ts'][mask][0]), 'last_training_us': int(z['ts'][mask][-1]),
              'fold': fold.to_dict(), 'lookback_us': LOOKBACK, 'label_end_us': LABEL_END,
              'information_intervals_contained': True}
    save(directory / 'fit.json', result)
    return result


def run_fold(fold, data, cache, batch):
    directory = batch / f'{fold.method}-{fold.fold}'
    directory.mkdir()  # attempts are append-only; a rerun needs a new batch
    started = time.time()
    fit_result = fit(fold, cache, directory)
    shutil.copy2(SOURCE, directory / 'strategy.py')
    strategy = load_strategy_from_file(directory / 'strategy.py')
    strategy.COEF = tuple(fit_result['coef'])
    strategy.INTERCEPT = fit_result['intercept']
    strategy.diag = []  # existing diagnostic hook, no behavioral changes
    start, end = fold.validation
    request = {'fold': fold.to_dict(), 'attribution': resolve_attribution(ROOT).model_dump(),
               'git': git_state(ROOT), 'environment': environment(), 'data_sha256': HASH,
               'strategy_sha256': digest(SOURCE), 'fit_sha256': digest(directory / 'fit.json'),
               'config': config().model_dump(mode='json'), 'started_utc': datetime.now(timezone.utc).isoformat(),
               'engine': ExchangeSimulator.__module__, 'account_mode': 'flat-cold-start-market-history-eof-drain-v1'}
    save(directory / 'request.json', request)
    (directory / 'command.txt').write_text(' '.join(sys.argv) + '\n')
    # Instrument only callbacks; delegate unchanged policy, then observe inventory.
    public, private = strategy.on_order_book_change, strategy.on_private_order_update
    state = {'last': start, 'inv': 0, 'area': 0, 'max': 0, 'next': start}
    inventory_curve = [(start, 0)]
    def inventory_at(t):
        state['area'] += abs(state['inv']) * (t - state['last'])
        state['last'] = t
        state['inv'] = strategy.inv
        state['max'] = max(state['max'], abs(strategy.inv))
    def on_public(s, trades):
        public(s, trades)
        if s.timestamp_us >= state['next']:
            inventory_curve.append((s.timestamp_us, strategy.inv))
            state['next'] = s.timestamp_us + 1_000_000
    def on_private(e):
        private(e)
        inventory_at(e.timestamp_us)
    strategy.on_order_book_change = on_public
    strategy.on_private_order_update = on_private
    sim = ExchangeSimulator(strategy, config())
    result = sim.run(data, start_us=start, end_us=end)
    inventory_at(sim.current_ts_us)
    inventory_curve.append((sim.current_ts_us, strategy.inv))
    curve = [(start, 0.)] + sim.pnl_curve(result.pnl)
    running = 0.
    dd = 0.
    for _, pnl in curve:
        running = max(running, pnl)
        dd = max(dd, running - pnl)
    actual_duration = (sim.current_ts_us - start) / 1e6
    sent = strategy.n_sent + strategy.n_take + strategy.n_unwind
    metrics = {**result.model_dump(mode='json'), 'method': fold.method, 'fold': fold.fold,
               'start_s': start / 1e6, 'end_s': end / 1e6, 'validation_seconds': (end-start)/1e6,
               'pnl_per_second': result.pnl / ((end-start)/1e6),
               'local_objective_score': result.pnl, 'official_competition_score': None,
               'max_drawdown_1s': dd, 'max_abs_inventory': state['max'],
               'mean_abs_inventory': state['area'] / max(1, sim.current_ts_us - start),
               'fill_rate_distinct_orders': result.fills / sent if sent else 0.,
               'sent_orders': sent, 'fill_events': len(strategy.diag),
               'maker_revenue': None, 'post_fill_markouts': None,
               'effective_duration_seconds': actual_duration, 'last_market_us': sim.last_event_us,
               'terminal_us': sim.current_ts_us, 'measured_events': sim.measured_events,
               'training_rows': fit_result['training_rows'], 'runtime_s': time.time() - started,
               'stats': strategy.stats()}
    save(directory / 'result.json', result.model_dump(mode='json'))
    save(directory / 'metadata.json', {'config': request['config'], 'last_market_us': sim.last_event_us,
                                      'terminal_us': sim.current_ts_us, 'measured_events': sim.measured_events})
    save(directory / 'outcome.json', {'status': 'completed', 'exit_code': 0, 'metrics': metrics})
    for name, header, rows in (('pnl.csv', ('timestamp_us', 'pnl'), curve),
                                ('inventory.csv', ('timestamp_us', 'inventory'), inventory_curve)):
        with (directory / name).open('w') as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
    print(f'{fold.method}-{fold.fold}: PnL {result.pnl:.2f}, {metrics["pnl_per_second"]:.3f}/s', flush=True)
    return metrics


def aggregate(rows, batch):
    save(batch / 'folds.json', rows)
    columns = [k for k, v in rows[0].items() if not isinstance(v, dict)]
    with (batch / 'folds.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    summary = {}
    for method in ('purged_kfold', 'expanding', 'rolling'):
        group = [r for r in rows if r['method'] == method]
        summary[method] = {}
        for key in ('pnl', 'pnl_per_second', 'max_drawdown_1s', 'local_objective_score',
                    'mean_abs_inventory', 'max_abs_inventory', 'fills', 'fill_rate_distinct_orders', 'traded_volume'):
            a = np.array([r[key] for r in group])
            summary[method][key] = {'mean': float(a.mean()), 'median': float(np.median(a)),
                                    'std': float(a.std(ddof=1)), 'min': float(a.min()), 'max': float(a.max())}
        summary[method]['stability_cv_pnl_per_second'] = summary[method]['pnl_per_second']['std'] / abs(summary[method]['pnl_per_second']['mean'])
    save(batch / 'aggregate.json', summary)
    with (batch / 'aggregate.csv').open('w') as f:
        w = csv.writer(f)
        w.writerow(('method', 'metric', 'mean', 'median', 'std', 'min', 'max'))
        for m, stats in summary.items():
            for key, values in stats.items():
                if isinstance(values, dict):
                    w.writerow((m, key, *[values[k] for k in ('mean', 'median', 'std', 'min', 'max')]))
    selected = max(('expanding', 'rolling'), key=lambda m: summary[m]['pnl_per_second']['mean'])
    save(batch / 'selection.json', {'method': selected, 'rule': 'mean PnL/s; expanding wins exact ties',
         'training': [[0 if selected == 'expanding' else 6_000_000_000, DEVELOPMENT_END]],
         'validation': [DEVELOPMENT_END, 12_000_000_000], 'holdout_used_for_selection': False})
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    fig = make_subplots(rows=2, cols=1, subplot_titles=('Penalty-adjusted PnL (1s samples)', 'Inventory (1s samples)'))
    for r in rows:
        key = f'{r["method"]}-{r["fold"]}'
        for row, name, col in ((1, 'pnl.csv', 'pnl'), (2, 'inventory.csv', 'inventory')):
            data = np.genfromtxt(batch / key / name, delimiter=',', names=True)
            fig.add_trace(go.Scatter(x=(data['timestamp_us']-r['start_s']*1e6)/1e6, y=data[col], name=key,
                                    legendgroup=key, showlegend=row == 1), row=row, col=1)
    fig.update_xaxes(title_text='Seconds since independent run start')
    fig.write_html(batch / 'curves.html', include_plotlyjs='cdn')
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data', type=Path, required=True)
    ap.add_argument('--cache', type=Path, default=ROOT / 'logs/hb5-cv-features')
    ap.add_argument('--holdout', type=Path, help='Completed development batch with selection.json')
    args = ap.parse_args()
    assert ExchangeSimulator.__module__ == 'simulator._engine_native', 'Build native before research'
    assert digest(args.data) == HASH, 'Unexpected dataset'
    if args.holdout:
        selection = json.loads((args.holdout / 'selection.json').read_text())
        assert len(json.loads((args.holdout / 'folds.json').read_text())) == 15
        batch = args.holdout / 'final'
        batch.mkdir()  # one opening per batch
        shutil.copy2(args.holdout / 'selection.json', batch / 'selection.json')
        f = Fold('holdout', 1, tuple(tuple(i) for i in selection['training']), tuple(selection['validation']))
        run_fold(f, args.data, args.cache, batch)
    else:
        batch = HERE / 'runs' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        batch.mkdir(parents=True)
        save(batch / 'protocol.json', {'folds': [f.to_dict() for f in folds()], 'argv': sys.argv,
             'attribution': resolve_attribution(ROOT).model_dump(), 'data_sha256': HASH, 'git': git_state(ROOT)})
        # Always regenerate training features to avoid accepting stale caches.
        prepare(args.data, args.cache)
        rows = []
        for fold in folds():
            try:
                rows.append(run_fold(fold, args.data, args.cache, batch))
            except Exception as exc:
                save(batch / f'{fold.method}-{fold.fold}' / 'failure.json', {'error': repr(exc), 'exit_code': 1})
                raise
        aggregate(rows, batch)
        print(f'Completed 15 development runs: {batch}', flush=True)

if __name__ == '__main__':
    main()
