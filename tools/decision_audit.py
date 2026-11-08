#!/usr/bin/env python3
"""One native replay for the Round 3 decision scorecard; see DECISION_AUDIT.md."""
import argparse
import array
import json
from pathlib import Path
import sys

import numpy as np

# Deliberately use the caller's checkout, including its native build and data.
sys.path.insert(0, str(Path.cwd()))

STATUS = {'accepted': 0, 'partially_filled': 1, 'filled': 2,
          'modified': 3, 'canceled': 4, 'rejected': 5}
ROLES = {0: 'passive quote', 8: 'TAKE ioc', 9: 'unwind',
         10: 'MOM passive', 11: 'MOM ioc'}


def replay(strategy, data, start_us, end_us):
    from simulator.main import (load_strategy_from_file, MAX_POSITION,
                                MAX_POTENTIAL_POSITION,
                                POSITION_BREACH_PENALTY_PER_SECOND,
                                ORDER_ACCEPT_DELAY_MS)
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    from simulator.models import OrderType, Side

    assert ExchangeSimulator.__module__ == 'simulator._engine_native', (
        'Native engine required; build it in the caller checkout first')
    base = type(load_strategy_from_file(str(strategy)))
    times, bids, asks = (array.array('q') for _ in range(3))
    sends, events, derived = [], [], []
    orders = {}
    unknown_ids = {}
    inventory = 0

    class AuditStrategy(base):
        def send_order(self, order):
            oid = super().send_order(order)
            record = (len(sends), self.now_us(),
                      1 if order.side == Side.BUY else -1, order.price,
                      order.quantity, int(order.order_type == OrderType.IOC))
            orders[oid] = record
            sends.append(record)
            return oid

        def on_private_order_update(self, event):
            nonlocal inventory
            order = orders.get(event.order_id)
            if order is None:
                # Invalid cancels/modifies can emit events without a send.
                oid = unknown_ids.setdefault(event.order_id, -len(unknown_ids) - 1)
            else:
                oid = order[0]
            status = STATUS[event.status.value]
            events.append((oid, event.timestamp_us, status,
                           event.filled_quantity, event.fill_price or 0))
            if status in (1, 2):
                if order is None:
                    raise ValueError(f'Fill has no matching send: {event.order_id}')
                derived.append((event.timestamp_us, order[2], event.fill_price,
                                event.filled_quantity, np.nan, np.nan, inventory,
                                8 if order[5] else 0, np.nan, np.nan))
                inventory += order[2] * event.filled_quantity
            super().on_private_order_update(event)

        def on_order_book_change(self, snapshot, trades):
            super().on_order_book_change(snapshot, trades)
            if snapshot.bids and snapshot.asks:
                times.append(snapshot.timestamp_us)
                bids.append(snapshot.bids[0].price)
                asks.append(snapshot.asks[0].price)

    strategy = AuditStrategy()
    has_diag = hasattr(strategy, 'diag')
    if has_diag:
        strategy.diag = []
    config = SimulationConfig(
        public_depth=20, max_position=MAX_POSITION,
        max_potential_position=MAX_POTENTIAL_POSITION,
        position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
        order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS, show_progress=False)
    simulator = ExchangeSimulator(strategy=strategy, config=config)
    result = simulator.run(data, start_us=start_us or None, end_us=end_us)
    raw = dict(diag=np.asarray(strategy.diag if has_diag else derived,
                               dtype=float).reshape(-1, 10),
               t=np.asarray(times), bid=np.asarray(bids), ask=np.asarray(asks),
               sends=np.asarray(sends, dtype=np.int64).reshape(-1, 6),
               events=np.asarray(events, dtype=np.int64).reshape(-1, 5))
    return raw, result.model_dump(mode='json'), simulator.pnl_curve(result.pnl), has_diag


def ratio(numerator, denominator):
    return float(numerator / denominator) if denominator else None


def analyze(raw, curve, pnl, duration_s, has_diag):
    d, times = raw['diag'], raw['t']
    mids = (raw['bid'] + raw['ask']) / 2.0

    def mid_at(x):
        if not len(times):
            return np.full(np.shape(x), np.nan)
        return mids[np.clip(np.searchsorted(times, x, side='right') - 1,
                            0, len(mids) - 1)]

    t, side, price, qty, ahead, pred, inv, role = d[:, :8].T
    m0 = mid_at(t)
    markouts = {h: side * (mid_at(t + h * 1e6) - price)
                for h in (0, 0.5, 1, 5, 30)}
    pre = side * (m0 - mid_at(t - 250_000))
    tables = {}

    def row(table, label, selection):
        if not np.any(selection):
            return
        q = qty[selection]
        sums = {str(h): float(np.sum(q * mk[selection]))
                for h, mk in markouts.items()}
        tables.setdefault(table, []).append(dict(
            label=label, n=int(np.sum(selection)), lots=float(q.sum()),
            per_lot={h: ratio(value, q.sum()) for h, value in sums.items()},
            sums=sums))

    for r, name in ROLES.items():
        row('By role', name if has_diag or r != 8 else 'IOC (role inferred)', role == r)
    for r in np.unique(role):
        if r not in ROLES:
            row('By role', f'role {r:g}', role == r)
    aggressive = np.isin(role, [8, 11, 9])
    passive, take = role == 0, np.isin(role, [8, 11])
    for lo, hi, label in [(-1e9, -.01, 'against us (contrarian)'),
                          (-.01, .01, 'no pre-move'),
                          (.01, 2.01, 'with us 0.5-2 ticks'),
                          (2.01, 5.01, 'with us 2.5-5 ticks (late?)'),
                          (5.01, 1e9, 'with us >5 ticks (very late?)')]:
        row('Aggressive fills by pre-move over last 250 ms (late)', label,
            aggressive & (pre > lo) & (pre <= hi))
    gap = np.full(len(t), np.inf)
    last = {1.0: -np.inf, -1.0: -np.inf}
    for i in np.where(aggressive)[0]:
        gap[i] = (t[i] - last[-side[i]]) / 1e6
        last[side[i]] = t[i]
    for lo, hi, label in [(0, .5, '<0.5 s after opposite'), (.5, 2, '0.5-2 s'),
                          (2, 10, '2-10 s'), (10, np.inf, '>10 s')]:
        row('Aggressive fills by time since opposite fill (churn)', label,
            aggressive & (gap >= lo) & (gap < hi))
    ap = np.abs(pred)
    if np.any(aggressive) and has_diag:
        qs = np.quantile(ap[aggressive], [0, .25, .5, .75, 1])
        for k in range(4):
            row('Aggressive fills by |pred|',
                f'|pred| q{k+1} [{qs[k]:.2f},{qs[k+1]:.2f}]',
                aggressive & (ap >= qs[k])
                & (ap <= qs[k+1] + (1e-9 if k == 3 else 0))
                & ~((ap == qs[k+1]) & (k < 3)))
    for lo, hi, label in [(-1e9, -2.01, 'price moved >2 ticks through us'),
                          (-2.01, -.01, 'moved 0.5-2 against'),
                          (-.01, 1e9, 'flat or with us')]:
        row('Passive quote fills by pre-move (stale/picked-off)', label,
            passive & (pre > lo) & (pre <= hi))
    rv = np.abs(m0 - mid_at(t - 2e6)) + np.abs(mid_at(t - 2e6) - mid_at(t - 4e6))
    for mask, title in [(passive, 'Passive fills'), (take, 'Takes')]:
        for lo, hi in [(0, 1), (1, 3), (3, 8), (8, 1e9)]:
            row(title + ' by recent vol', f'vol {lo}-{hi}',
                mask & (rv >= lo) & (rv < hi))
        row(title + ' by inventory direction', 'reduces |inv|', mask & (side * inv < 0))
        row(title + ' by inventory direction', 'adds / from flat', mask & (side * inv >= 0))
    if has_diag:
        for lo, hi in [(-1, .5), (.5, 100), (100, 400), (400, 1e9)]:
            row('Passive fills by queue ahead', f'ahead {lo}-{hi}',
                passive & (ahead > lo) & (ahead <= hi))
    for lo, hi in [(0, 20), (20, 60), (60, 120), (120, 1e9)]:
        row('Takes by fill size', f'size {lo}-{hi}', take & (qty > lo) & (qty <= hi))

    filled = {}
    for oid, _, status, q, _ in raw['events']:
        if status in (1, 2):
            filled[oid] = filled.get(oid, 0) + q
    execution = {}
    for kind, flag in [('IOC', 1), ('LIMIT', 0)]:
        sends = raw['sends'][raw['sends'][:, 5] == flag]
        fq = np.array([filled.get(oid, 0) for oid in sends[:, 0]])
        sent = sends[:, 4]
        execution[kind] = dict(n=len(sends), lots_sent=int(sent.sum()),
                               lots_filled=int(fq.sum()), fill_ratio=ratio(fq.sum(), sent.sum()))
        if not flag:
            execution[kind].update(cancels=int(np.sum(raw['events'][:, 2] == 4)),
                                   sends_per_minute=ratio(len(sends) * 60, duration_s),
                                   reference_sends_per_minute_60min=len(sends) / 60)
            continue
        miss = fq == 0
        execution[kind].update(fully_missed=ratio(np.sum(miss), len(sends)),
                               partial=ratio(np.sum((fq > 0) & (fq < sent)), len(sends)))
        unfilled = sent - fq
        horizons = {}
        for h in (.5, 1, 5):
            mk = sends[:, 2] * (mid_at(sends[:, 1] + h * 1e6) - sends[:, 3])
            horizons[str(h)] = dict(unfilled_per_lot=ratio(np.sum(unfilled * mk), unfilled.sum()),
                                    lost_opportunity_sum=float(np.sum(unfilled * mk)),
                                    filled_per_lot=float(np.sum(fq * mk) / max(fq.sum(), 1)))
        activation_gap = sends[:, 2] * (mid_at(sends[:, 1] + 5000) - sends[:, 3])
        execution[kind].update(horizons=horizons,
            activation_missed_beyond_limit=ratio(np.sum(activation_gap[miss] > 0), np.sum(miss)),
            activation_filled_beyond_limit=ratio(np.sum(activation_gap[~miss] > 0), np.sum(~miss)),
            activation_missed_median_gap=float(np.median(activation_gap[miss])) if np.any(miss) else None)
    return dict(pnl=pnl, fills=len(d), lots=float(qty.sum()),
                total_markout_sums={str(h): float(np.sum(qty * markouts[h])) for h in (1, 5)},
                tables=tables, execution=execution,
                jumps=analyze_jumps(times, mids, d, curve), curve=curve)


def analyze_jumps(times, mids, diag, curve, threshold=20):
    rows = []
    c = {t // 1_000_000: v for t, v in curve}
    if len(times) and c:
        grid = np.arange(times[0] // 100000 * 100000, times[-1], 100000)
        m = mids[np.clip(np.searchsorted(times, grid, side='right') - 1, 0, None)]
        move = m[20:] - m[:-20]
        initial_inv = diag[0, 6] if len(diag) else 0
        inv_after = np.cumsum(diag[:, 1] * diag[:, 3]) + initial_inv

        def pnl_at(x):
            second = int(x // 1e6)
            return c.get(second, c[min(c, key=lambda k: abs(k - second))])

        last = -1e18
        for i in np.where(np.abs(move) >= threshold)[0]:
            if grid[i] - last < 10e6:
                continue
            j = i + np.argmax(np.abs(m[i:i+21] - m[i]) >= threshold)
            t0 = grid[j]
            k = np.searchsorted(diag[:, 0], t0 - 500000, side='right') - 1
            inv = inv_after[k] if k >= 0 else initial_inv
            rows.append([float(t0 / 1e6), float(move[i]), float(inv * np.sign(move[i])),
                         pnl_at(t0 + 30e6) - pnl_at(t0 - 5e6)])
            last = grid[i]
    values = np.asarray(rows).reshape(-1, 4)
    groups = {}
    for label, sel in [('right', values[:, 2] > 0), ('wrong', values[:, 2] < 0),
                       ('flat', values[:, 2] == 0)]:
        p = values[sel, 3]
        groups[label] = dict(n=len(p), window_pnl_sum=float(p.sum()),
                             mean=float(p.mean()) if len(p) else None,
                             worst=float(p.min()) if len(p) else None)
    return dict(threshold_ticks=threshold, horizon_s=2, n=len(rows), rows=rows,
                window_pnl_sum=float(values[:, 3].sum()),
                curve_pnl_change=list(c.values())[-1] - list(c.values())[0] if c else 0,
                groups=groups)


def fmt(value, spec='+.2f'):
    return format(value, spec) if value is not None else 'n/a'


def render(audit):
    print(f"PnL {audit['pnl']:.2f}  fills {audit['fills']}  lots {audit['lots']:.0f}  "
          f"total markout×lots 1s {fmt(audit['total_markout_sums']['1'], '.0f')}  "
          f"5s {fmt(audit['total_markout_sums']['5'], '.0f')}")
    print('Fill source:', audit['fill_source'])
    if audit['fill_source'] != 'strategy diag':
        print('Roles inferred: IOC vs LIMIT only; signal, queue ahead and MOM/unwind roles unavailable.')
    for title, rows in audit['tables'].items():
        print(title + ':')
        for r in rows:
            marks = '  '.join(f"{h}s {fmt(r['per_lot'][h])}" for h in ('0.5', '1', '5', '30'))
            print(f"  {r['label']:38s} n={r['n']:5d} lots={r['lots']:7.0f} | /lot: "
                  f"at fill {fmt(r['per_lot']['0'])}  {marks} | "
                  f"Σ1s {fmt(r['sums']['1'], '+8.0f')} Σ5s {fmt(r['sums']['5'], '+8.0f')}")
    e = audit['execution']['IOC']
    print(f"IOC sends {e['n']}  lots sent {e['lots_sent']}  lots filled {e['lots_filled']} "
          f"({fmt(e['fill_ratio'], '.0%')})  fully missed {fmt(e['fully_missed'], '.0%')} "
          f" partial {fmt(e['partial'], '.0%')}")
    for h, r in e['horizons'].items():
        print(f"  missed/unfilled IOC lots at +{h}s vs limit: per lot {fmt(r['unfilled_per_lot'])} "
              f"lost opportunity Σ {fmt(r['lost_opportunity_sum'], '+.0f')} "
              f"| filled per lot {fmt(r['filled_per_lot'])}")
    print('  at activation (+5 ms) mid beyond IOC limit: missed '
          f"{fmt(e['activation_missed_beyond_limit'], '.0%')}, filled "
          f"{fmt(e['activation_filled_beyond_limit'], '.0%')}; missed median gap "
          f"{fmt(e['activation_missed_median_gap'], '+.1f')}")
    e = audit['execution']['LIMIT']
    print(f"LIMIT sends {e['n']} lots {e['lots_sent']} filled {e['lots_filled']} "
          f"({fmt(e['fill_ratio'], '.0%')}); cancels {e['cancels']}; "
          f"quote sends/min {fmt(e['reference_sends_per_minute_60min'], '.0f')}")
    j = audit['jumps']
    print(f"{j['n']} moves >= {j['threshold_ticks']} ticks in 2 s | "
          f"PnL in [t0-5,t0+30] windows: {j['window_pnl_sum']:.0f} "
          f"of total {j['curve_pnl_change']:.0f}")
    for label, r in j['groups'].items():
        print(f"  inventory on {label.upper():5s} side n={r['n']:3d} "
              f"window PnL Σ {r['window_pnl_sum']:+8.0f} "
              f"mean {fmt(r['mean'], '+.0f')} worst {fmt(r['worst'], '+.0f')}")
    print(f"PnL curve: {len(audit['curve'])} samples (1 s plus final event), saved in audit.json")


def json_safe(value):
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strategy', required=True, type=Path)
    parser.add_argument('--start', required=True, type=float)
    parser.add_argument('--end', required=True, type=float)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--data', type=Path, default=Path('data/round3.csv'))
    args = parser.parse_args()
    if not (np.isfinite(args.start) and np.isfinite(args.end) and 0 <= args.start < args.end):
        parser.error('require finite 0 <= start < end')
    start_us, end_us = int(args.start * 1e6), int(args.end * 1e6)
    if start_us >= end_us:
        parser.error('window must span at least one microsecond')
    raw, result, curve, has_diag = replay(args.strategy, args.data, start_us, end_us)
    audit = analyze(raw, curve, result['pnl'], (end_us - start_us) / 1e6, has_diag)
    audit.update(schema_version=1, strategy=str(args.strategy.resolve()),
                 data=str(args.data.resolve()), start_s=start_us / 1e6, end_s=end_us / 1e6,
                 engine='simulator._engine_native', result=result,
                 fill_source='strategy diag' if has_diag else 'private events + send log',
                 raw_file='replay.npz', sends=len(raw['sends']), events=len(raw['events']))
    args.out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(args.out / 'replay.npz', **raw, pnl=result['pnl'])
    audit = json_safe(audit)
    (args.out / 'audit.json').write_text(json.dumps(audit, indent=2, allow_nan=False) + '\n')
    render(audit)
    print('Output:', args.out / 'audit.json')


if __name__ == '__main__':
    main()
