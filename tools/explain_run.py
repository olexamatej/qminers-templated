"""Explain where a walk-forward run's PnL comes from by replaying it with a passive observer.

    python experiment.py explain <run>                      # one run
    python experiment.py explain <run> --baseline <run>     # what changed, and is it real?

The replay uses the run's captured strategy source, parameters, seed and per-fold fit on the
identical fold intervals, then checks that every fold reproduces the recorded PnL exactly
(a mismatch is reported loudly; then the simulator or code changed since the run).

Every order is tagged by its **send site**: the strategy method (and line, when a method
has several) that called `send_order`. No strategy cooperation is needed. Per tag:
orders, filled lots, maker/taker lots, spread captured against the market-only mid just
before the fill, and volume-weighted markouts at several horizons.

PnL is decomposed exactly per fold:

    PnL = spread capture + inventory carry + final mark adjustment − penalty
    spread capture   = Σ fills side·qty·(mid before fill − fill price)
    inventory carry  = ∫ inventory d(mid)        (split calm/volatile)
    final mark adj.  = inventory_end · (sweep mark price − mid_end)

With `--baseline`, the markout-h PnL of each run (Σ side·qty·(mid(t+h) − price)) is
differenced in 30 s blocks, giving a paired t-statistic that ignores how long inventory was
held afterwards — much less noisy than mark-to-market PnL, though it measures edge, not
total profit. Also reported: the first time the two order streams diverge.

Diagnostics only: train-only folds of an existing record, nothing is written to the record.
"""

import json
import math
import os
import random
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BLOCK_US = 30_000_000
FITTED = {'hb8-ols-v1': 'hb8', 'hb8-flow-ewma-v1': 'hb8', 'hb8-winsor-v1': 'hb8', 'yx-model-v1': 'yx_models',
          'yx-policy-v1': 'yx_policy', 'trade-history-v1': 'trade_prediction', 'ifj-ols-v1': 'ifj'}


class Observer:
    """Wraps the engine context and callbacks; records orders, fills, roles and market mids."""

    def __init__(self, strategy, strategy_file):
        self.strategy_file = os.path.realpath(strategy_file)
        self.orders = {}
        self.fills = []           # (time, order_id, sign, price, qty)
        self.roles = defaultdict(lambda: [0, 0])  # order_id -> [maker lots, taker lots]
        self.mid_t, self.mid = [], []
        self.actions = []         # (time, kind, payload) for divergence detection
        context = strategy._ctx
        submit, cancel = context.submit_order, context.cancel_order
        public, private = strategy.on_order_book_change, strategy.on_private_order_update
        now = context.now_us

        def site():
            frame = sys._getframe(2)
            while frame is not None:
                if os.path.realpath(frame.f_code.co_filename) == self.strategy_file and frame.f_code.co_name != 'send_order':
                    return frame.f_code.co_name, frame.f_lineno
                frame = frame.f_back
            return 'native', 0

        def on_submit(order):
            identifier = submit(order)
            function, line = site()
            sign = 1 if order.side.value == 'B' else -1
            self.orders[identifier] = (now(), sign, order.price, order.quantity, order.order_type.value, function, line)
            self.actions.append((now(), 's', sign, order.price, order.quantity, order.order_type.value))
            return identifier

        def on_cancel(identifier):
            result = cancel(identifier)
            order = self.orders.get(identifier)
            self.actions.append((now(), 'c', order[1] if order else 0, order[2] if order else 0))
            return result

        def on_private(event):
            if event.filled_quantity and event.order_id in self.orders:
                order = self.orders[event.order_id]
                self.fills.append((event.timestamp_us, event.order_id, order[1], event.fill_price, event.filled_quantity))
            return private(event)

        def on_public(snapshot, trades):
            for trade in trades:
                if trade.maker_owner == 'user':
                    self.roles[trade.maker_order_id][0] += trade.quantity
                if trade.taker_owner == 'user':
                    self.roles[trade.taker_order_id][1] += trade.quantity
            bid = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
            ask = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
            if bid is not None and ask is not None and ask > bid:
                self.mid_t.append(snapshot.timestamp_us)
                self.mid.append((bid + ask) * 0.5)
            return public(snapshot, trades)

        context.submit_order, context.cancel_order = on_submit, on_cancel
        strategy.on_order_book_change, strategy.on_private_order_update = on_public, on_private


def _apply_fit(strategy, fit_name, fitted):
    if fit_name in (None, 'fixed', 'auto') or fitted.get('mode') == 'fixed':
        return
    if fit_name in ('hb25-ols-v1', 'hb25-all-trades-ols-v1', 'hb25-r2r3-ols-v1'):
        strategy.COEF, strategy.INTERCEPT = tuple(fitted['coef']), fitted['intercept']
        return
    if fit_name == 'maker-value-v1':
        from experiment_tools.maker_value import apply
        apply(strategy, fitted)
        return
    if fit_name in FITTED:
        import importlib
        importlib.import_module('experiment_tools.' + FITTED[fit_name]).apply(strategy, fitted)
        return
    raise ValueError(f'explain cannot restore fit {fit_name!r}; replay would not match the record')


def _replay_fold(job):
    """Run in a forked worker: replay one fold and return raw observations as arrays."""
    from simulator.main import load_strategy_from_file
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    run_dir, request, fold = job['run_dir'], job['request'], job['fold']
    candidate = request['candidate']
    random.seed(candidate['seed'])
    np.random.seed(candidate['seed'] % 2**32)
    source = Path(run_dir) / 'source' / candidate['strategy']
    strategy = load_strategy_from_file(source, parameters=candidate['params'])
    fitted = json.loads((Path(run_dir) / 'folds' / str(fold['fold']) / 'fit.json').read_text())
    _apply_fit(strategy, request['evaluation']['fit'], fitted)
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    engine = ExchangeSimulator(strategy, config)
    observer = Observer(strategy, source)
    start, end = fold['validation']
    result = engine.run(Path(job['data']), start_us=start, end_us=end)
    raw = {'fold': fold['fold'], 'interval_us': [start, end], 'result': result.model_dump(mode='json'),
           'recorded_pnl': job['recorded_pnl'], 'orders': observer.orders, 'fills': observer.fills,
           'roles': dict(observer.roles), 'mid_t': observer.mid_t, 'mid': observer.mid, 'actions': observer.actions}
    return analyse(raw, job['horizons'], job.get('volatile_blocks'))


def replay(store, run, folds=None, horizons=(0.1, 1.0, 5.0, 30.0), regimes=None):
    """Replay a run's folds in parallel (in a child process with the run's hash seed)."""
    request = store.request(run)
    if request.get('final') or request['segment']['name'] == 'test':
        raise ValueError('explain never replays final/test runs')
    if not request.get('evaluation'):
        raise ValueError('explain needs a walk-forward run')
    outcome = json.loads((store.run_dir(run) / 'outcome.json').read_text())
    if outcome.get('status') != 'completed':
        raise ValueError(f'{run}: not completed')
    recorded = {f['fold']: f['metrics']['pnl'] for f in outcome['folds']}
    plan = [f for f in request['evaluation']['folds'] if not folds or f['fold'] in folds]
    data = store.root / 'data/snapshots' / f"{request['dataset']['id']}.csv"
    if not data.is_file():
        raise ValueError(f'Missing {data}; restore with experiment.py cache')
    jobs = [{'run_dir': str(store.run_dir(run)), 'request': request, 'fold': f, 'data': str(data),
             'recorded_pnl': recorded[f['fold']], 'horizons': list(horizons),
             'volatile_blocks': regimes['volatile'][request['evaluation']['folds'].index(f)] if regimes else None}
            for f in plan]
    with tempfile.TemporaryDirectory(prefix='explain-') as temporary:
        jobs_path, out_path = Path(temporary) / 'jobs.json', Path(temporary) / 'out.json'
        jobs_path.write_text(json.dumps(jobs))
        env = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'PYTHONHOME')}
        env.update(PYTHONHASHSEED=str(request['candidate']['seed'] % 2**32), OPENBLAS_NUM_THREADS='1',
                   OMP_NUM_THREADS='1')
        process = subprocess.run([sys.executable, '-m', 'tools.explain_run', '_worker', str(jobs_path), str(out_path)],
                                 cwd=store.root, env=env, capture_output=True, text=True)
        if process.returncode:
            raise RuntimeError(f'explain replay failed:\n{process.stderr[-4000:]}')
        analysed = json.loads(out_path.read_text())
        for fold in analysed:  # JSON turns integer block keys into strings
            fold['blocks'] = {int(k): v for k, v in fold['blocks'].items()}
        return analysed


def _worker(jobs_path, out_path):
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    jobs = json.loads(Path(jobs_path).read_text())
    from simulator.simulator import ExchangeSimulator  # select the backend before forking
    with ProcessPoolExecutor(min(len(jobs), os.cpu_count() or 1), mp_context=multiprocessing.get_context('fork')) as pool:
        results = list(pool.map(_replay_fold, jobs))
    Path(out_path).write_text(json.dumps(results))


def analyse(fold, horizons, volatile_blocks=None):
    """Per-fold decomposition and per-send-site statistics from raw replay observations."""
    mid_t, mid = np.asarray(fold['mid_t'], dtype=np.int64), np.asarray(fold['mid'], dtype=np.float64)
    result = fold['result']
    orders = fold['orders']
    lines_per_function = defaultdict(set)
    for order in orders.values():
        lines_per_function[order[5]].add(order[6])

    def tag(order):
        function, line = order[5], order[6]
        return function if len(lines_per_function[function]) == 1 else f'{function}:{line}'

    stats = defaultdict(lambda: defaultdict(float))
    for identifier, order in orders.items():
        s = stats[tag(order)]
        s['orders'] += 1
        s['requested_lots'] += order[3]
        s['ioc_orders' if order[4] == 'ioc' else 'limit_orders'] += 1
    for identifier, (maker, taker) in fold['roles'].items():
        if identifier in orders:
            s = stats[tag(orders[identifier])]
            s['maker_lots'] += maker
            s['taker_lots'] += taker
    fills = fold['fills']
    spread_total = 0.0
    markout_series = {h: [] for h in horizons}
    inventory_steps = []  # (reference mid index, signed lots)
    if fills and len(mid):
        times = np.array([f[0] for f in fills], dtype=np.int64)
        # Reference = last market mid strictly before the fill (index 0 if none); the same
        # reference starts the carry term, so the decomposition below is exact.
        before = np.maximum(np.searchsorted(mid_t, times, side='left') - 1, 0)
        for (t, identifier, sign, price, qty), index in zip(fills, before.tolist()):
            s = stats[tag(orders[identifier])]
            s['fills'] += 1
            s['filled_lots'] += qty
            capture = sign * qty * (mid[index] - price)
            s['spread_capture'] += capture
            s['spread_lots'] += qty
            spread_total += capture
            inventory_steps.append((index, sign * qty))
            for h in horizons:
                target = t + int(h * 1e6)
                if target > mid_t[-1]:
                    s[f'unmatured_{h:g}'] += qty
                    continue
                later = mid[np.searchsorted(mid_t, target, side='right') - 1]
                value = sign * qty * (later - price)
                s[f'markout_{h:g}'] += value
                s[f'markout_lots_{h:g}'] += qty
                markout_series[h].append((t, value))
    # Inventory carry ∫ inv dmid over market-mid updates, split by retrospective volatility.
    carry = {'total': 0.0, 'calm': 0.0, 'volatile': 0.0}
    blocks = defaultdict(lambda: defaultdict(float))
    start = fold['interval_us'][0]
    time_at = {'abs_ge_100': 0, 'abs_ge_50': 0, 'flat': 0}
    if len(mid) > 1:
        steps = np.zeros(len(mid))
        if inventory_steps:
            step_index = np.array([s[0] for s in inventory_steps], dtype=np.int64)
            step_q = np.array([s[1] for s in inventory_steps], dtype=np.float64)
            # inventory held from mid[k] to mid[k+1]: every fill whose reference index is <= k
            position = np.searchsorted(step_index, np.arange(len(mid)), side='right')
            cumulative = np.concatenate([[0.0], np.cumsum(step_q)])
            steps = cumulative[position]
        dmid = np.diff(mid)
        held = steps[:-1]
        contribution = held * dmid
        carry['total'] = float(contribution.sum())
        durations = np.diff(mid_t)
        absolute = np.abs(held)
        time_at = {'abs_ge_100': float(durations[absolute >= 100].sum() / 1e6),
                   'abs_ge_50': float(durations[absolute >= 50].sum() / 1e6),
                   'flat': float(durations[absolute == 0].sum() / 1e6),
                   'mean_abs_inventory': float((absolute * durations).sum() / max(1, durations.sum()))}
        if volatile_blocks:
            index = np.minimum((mid_t[1:] - start) // BLOCK_US, len(volatile_blocks) - 1)
            volatile = np.asarray(volatile_blocks, dtype=bool)[np.maximum(index, 0)]
            carry['volatile'] = float(contribution[volatile].sum())
            carry['calm'] = float(contribution[~volatile].sum())
        block_index = (mid_t[1:] - start) // BLOCK_US
        for index, value in zip(block_index.tolist(), contribution.tolist()):
            blocks[index]['carry'] += value
    for h, series in markout_series.items():
        for t, value in series:
            blocks[(t - start) // BLOCK_US][f'markout_{h:g}'] += value
    mid_end = float(mid[-1]) if len(mid) else float('nan')
    inventory_end = result['inventory']
    final_adjustment = inventory_end * (result['mark_price'] - mid_end) if inventory_end else 0.0
    explained = spread_total + carry['total'] + final_adjustment - result['breach_penalty']
    tags = {}
    for name, s in stats.items():
        row = {'orders': int(s['orders']), 'limit_orders': int(s['limit_orders']), 'ioc_orders': int(s['ioc_orders']),
               'requested_lots': int(s['requested_lots']), 'fills': int(s['fills']), 'filled_lots': int(s['filled_lots']),
               'maker_lots': int(s['maker_lots']), 'taker_lots': int(s['taker_lots']),
               'spread_capture': s['spread_capture'],
               'spread_ticks_per_lot': s['spread_capture'] / s['spread_lots'] if s['spread_lots'] else None}
        for h in horizons:
            lots = s[f'markout_lots_{h:g}']
            row[f'markout_{h:g}s'] = s[f'markout_{h:g}']
            row[f'markout_{h:g}s_ticks_per_lot'] = s[f'markout_{h:g}'] / lots if lots else None
        tags[name] = row
    return {'fold': fold['fold'], 'interval_us': fold['interval_us'], 'pnl': result['pnl'],
            'recorded_pnl': fold['recorded_pnl'], 'replay_matches': math.isclose(result['pnl'], fold['recorded_pnl'], abs_tol=0.01),
            'decomposition': {'spread_capture': spread_total, 'inventory_carry': carry['total'],
                              'carry_calm': carry['calm'], 'carry_volatile': carry['volatile'],
                              'final_mark_adjustment': final_adjustment, 'penalty': -result['breach_penalty'],
                              'unexplained': result['pnl'] - explained},
            'inventory': {**time_at, 'end': inventory_end, 'penalty_seconds': result['breach_penalty'] / 10000.},
            'tags': tags, 'blocks': {int(k): dict(v) for k, v in blocks.items()}, 'actions': fold['actions']}


def explain(store, run, folds=None, horizons=(0.1, 1.0, 5.0, 30.0)):
    request = store.request(run)
    from experiment_tools.paired import block_regimes
    regimes = block_regimes(store.root, request['dataset'], [f['validation'] for f in request['evaluation']['folds']])
    analysed = replay(store, run, folds, horizons, regimes)
    return {'run': run, 'candidate': request['candidate']['candidate'], 'horizons': list(horizons),
            'regimes': {k: v for k, v in regimes.items() if k != 'volatile'} if regimes else None, 'folds': analysed,
            'totals': _totals(analysed, horizons)}


def _totals(folds, horizons):
    decomposition = defaultdict(float)
    inventory = defaultdict(float)
    tags = defaultdict(lambda: defaultdict(float))
    for fold in folds:
        for key, value in fold['decomposition'].items():
            decomposition[key] += value
        for key in ('abs_ge_100', 'abs_ge_50', 'flat', 'penalty_seconds'):
            inventory[key] += fold['inventory'].get(key, 0.0)
        for name, row in fold['tags'].items():
            for key, value in row.items():
                if value is not None and not key.endswith('ticks_per_lot'):
                    tags[name][key] += value
    for name, row in tags.items():
        row['spread_ticks_per_lot'] = row['spread_capture'] / row['filled_lots'] if row['filled_lots'] else None
        for h in horizons:
            row[f'markout_{h:g}s_ticks_per_lot'] = row[f'markout_{h:g}s'] / row['filled_lots'] if row['filled_lots'] else None
    return {'pnl': sum(f['pnl'] for f in folds), 'recorded_pnl': sum(f['recorded_pnl'] for f in folds),
            'replay_matches': all(f['replay_matches'] for f in folds), 'decomposition': dict(decomposition),
            'inventory': dict(inventory), 'tags': {k: dict(v) for k, v in tags.items()}}


def _first_divergence(left, right):
    for fold_left, fold_right in zip(left['folds'], right['folds']):
        a, b = fold_left['actions'], fold_right['actions']
        for index, (x, y) in enumerate(zip(a, b)):
            if list(x) != list(y):
                return {'fold': fold_left['fold'], 'time_s': round(min(x[0], y[0]) / 1e6, 6), 'action_index': index,
                        'run': x, 'baseline': y}
        if len(a) != len(b):
            index = min(len(a), len(b))
            longer = a if len(a) > len(b) else b
            return {'fold': fold_left['fold'], 'time_s': round(longer[index][0] / 1e6, 6), 'action_index': index,
                    'note': 'one stream has extra actions'}
    return None


def _paired_markouts(left, right, horizons):
    """30 s block differences of markout-h PnL; SE from block variation."""
    result = {}
    for h in horizons:
        key = f'markout_{h:g}'
        deltas = []
        for fold_left, fold_right in zip(left['folds'], right['folds']):
            indices = set(fold_left['blocks']) | set(fold_right['blocks'])
            deltas += [fold_left['blocks'].get(i, {}).get(key, 0.0) - fold_right['blocks'].get(i, {}).get(key, 0.0)
                       for i in sorted(indices)]
        values = np.array(deltas)
        total = float(values.sum())
        se = float(values.std(ddof=1) * math.sqrt(len(values))) if len(values) > 2 else None
        result[f'{h:g}s'] = {'delta': total, 'se': se, 't': total / se if se else None, 'blocks': len(values)}
    return result


def diff(left, right):
    horizons = left['horizons']
    names = sorted(set(left['totals']['tags']) | set(right['totals']['tags']))
    tags = {}
    for name in names:
        a, b = left['totals']['tags'].get(name, {}), right['totals']['tags'].get(name, {})
        tags[name] = {key: a.get(key, 0.0) - b.get(key, 0.0)
                      for key in ('orders', 'fills', 'filled_lots', 'maker_lots', 'taker_lots', 'spread_capture',
                                  *(f'markout_{h:g}s' for h in horizons))}
    decomposition = {k: left['totals']['decomposition'].get(k, 0.0) - right['totals']['decomposition'].get(k, 0.0)
                     for k in left['totals']['decomposition']}
    return {'run': left['run'], 'baseline': right['run'], 'pnl_delta': left['totals']['pnl'] - right['totals']['pnl'],
            'decomposition': decomposition, 'tags': tags, 'markout_paired': _paired_markouts(left, right, horizons),
            'first_divergence': _first_divergence(left, right)}


def _f(value, digits=0):
    if value is None or (isinstance(value, float) and not math.isfinite(value)):
        return '—'
    return f'{value:+.{digits}f}' if digits == 0 else f'{value:+.{digits}f}'


def render(report, comparison=None):
    lines = []
    for item in [report] + ([comparison['baseline_report']] if comparison else []):
        totals = item['totals']
        horizons = item['horizons']
        lines += [f"## {item['run']} ({item['candidate']})", '']
        if not totals['replay_matches']:
            bad = [f"F{f['fold']} replay {f['pnl']:.2f} vs recorded {f['recorded_pnl']:.2f}" for f in item['folds'] if not f['replay_matches']]
            lines += ['**REPLAY MISMATCH** — diagnostics do not describe the recorded run: ' + '; '.join(bad), '']
        d = totals['decomposition']
        lines += [f"PnL {totals['pnl']:.0f} (recorded {totals['recorded_pnl']:.0f}) = spread capture {d['spread_capture']:+.0f} "
                  f"+ inventory carry {d['inventory_carry']:+.0f} (calm {d['carry_calm']:+.0f}, volatile {d['carry_volatile']:+.0f}) "
                  f"+ final mark adj. {d['final_mark_adjustment']:+.0f} + penalty {d['penalty']:+.0f}"
                  + (f" (unexplained {d['unexplained']:+.2f})" if abs(d['unexplained']) > 0.5 else ''), '']
        inv = totals['inventory']
        lines += [f"Inventory: {inv.get('abs_ge_100', 0):.0f} s at |inv| ≥ 100, {inv.get('abs_ge_50', 0):.0f} s ≥ 50, "
                  f"{inv.get('flat', 0):.0f} s flat, {inv.get('penalty_seconds', 0):.3f} s penalised (over all folds)", '']
        header = ['Send site', 'Orders', 'LIMIT/IOC', 'Filled lots', 'Maker/taker lots', 'Spread capture', 'ticks/lot',
                  *(f'Markout {h:g}s t/lot' for h in horizons)]
        lines += ['| ' + ' | '.join(header) + ' |', '| --- |' + ' ---: |' * (len(header) - 1)]
        per_fold = defaultdict(lambda: [0, 0])
        for fold in item['folds']:
            for name, row in fold['tags'].items():
                per_fold[name][0] += row['limit_orders']
                per_fold[name][1] += row['ioc_orders']
        for name, row in sorted(totals['tags'].items(), key=lambda kv: -abs(kv[1]['spread_capture'])):
            lines.append('| ' + ' | '.join([
                f'`{name}`', f"{row['orders']:.0f}", f"{per_fold[name][0]}/{per_fold[name][1]}", f"{row['filled_lots']:.0f}",
                f"{row['maker_lots']:.0f}/{row['taker_lots']:.0f}", f"{row['spread_capture']:+.0f}",
                _f(row['spread_ticks_per_lot'], 3),
                *(_f(row[f'markout_{h:g}s_ticks_per_lot'], 3) for h in horizons)]) + ' |')
        lines += ['', 'Per fold: ' + '; '.join(
            f"F{f['fold']} {f['pnl']:.0f} = spread {f['decomposition']['spread_capture']:+.0f}, carry {f['decomposition']['inventory_carry']:+.0f}"
            for f in item['folds']), '']
    if comparison:
        c = comparison['diff']
        horizons = report['horizons']
        lines += [f"## Difference: {c['run']} − {c['baseline']}", '',
                  f"Δ PnL {c['pnl_delta']:+.0f} = " + ', '.join(f"{k} {v:+.0f}" for k, v in c['decomposition'].items()
                                                             if k != 'unexplained'), '']
        lines += ['Markout-PnL differences (Σ side·qty·(mid(t+h) − price), 30 s blocks; ignores later holding):']
        for h, s in c['markout_paired'].items():
            lines.append(f"- {h}: Δ {s['delta']:+.0f}, t {_f(s['t'], 2)} ({s['blocks']} blocks)")
        lines += ['', '| Send site | Δ orders | Δ fills | Δ filled lots | Δ maker/taker lots | Δ spread capture | '
                  + ' | '.join(f'Δ markout {h:g}s' for h in horizons) + ' |',
                  '| --- |' + ' ---: |' * (5 + len(horizons))]
        for name, row in sorted(c['tags'].items(), key=lambda kv: -abs(kv[1][f'markout_{horizons[-1]:g}s'])):
            if not any(abs(v) > 1e-9 for v in row.values()):
                continue
            lines.append('| ' + ' | '.join([f'`{name}`', f"{row['orders']:+.0f}", f"{row['fills']:+.0f}",
                                            f"{row['filled_lots']:+.0f}", f"{row['maker_lots']:+.0f}/{row['taker_lots']:+.0f}",
                                            f"{row['spread_capture']:+.0f}",
                                            *(f"{row[f'markout_{h:g}s']:+.0f}" for h in horizons)]) + ' |')
        divergence = c['first_divergence']
        lines += ['', 'First divergence of order streams: ' + (
            f"fold {divergence['fold']} at {divergence['time_s']} s (action #{divergence['action_index']}); "
            'open the explorer on full logs around this time' if divergence else 'none — identical actions')]
    lines += ['', 'Markouts use the market-only mid (our orders excluded); horizons past the fold end are left out. '
              'Send sites come from the calling strategy method. Diagnostics only; not a validation result.']
    return '\n'.join(lines) + '\n'


def explain_command(store, args):
    horizons = tuple(args.horizons)
    report = explain(store, args.run, args.folds, horizons)
    comparison = None
    if args.baseline:
        baseline = explain(store, args.baseline, args.folds, horizons)
        comparison = {'baseline_report': baseline, 'diff': diff(report, baseline)}
    text = render(report, comparison)
    output = store.root / 'logs' / 'explain' / (args.run + (f'-vs-{args.baseline}' if args.baseline else '') + '.json')
    output.parent.mkdir(parents=True, exist_ok=True)
    strip = lambda r: {**r, 'folds': [{k: v for k, v in f.items() if k not in ('actions', 'blocks')} for f in r['folds']]}
    payload = {'report': strip(report)}
    if comparison:
        payload.update(baseline=strip(comparison['baseline_report']), diff=comparison['diff'])
    output.write_text(json.dumps(payload, indent=1, default=float))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text)
    print(json.dumps(payload, indent=1, default=float) if args.json else text)
    print(f'Full JSON: {output.relative_to(store.root)}', file=sys.stderr)
    return 0 if report['totals']['replay_matches'] and (not comparison or comparison['baseline_report']['totals']['replay_matches']) else 3


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '_worker':
        _worker(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit('Use: python experiment.py explain <run> [--baseline <run>]')
