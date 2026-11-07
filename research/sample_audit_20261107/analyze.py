"""Local, deterministic L3 audit; no network, no submissions, no strategy edits."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib.metadata
import json
import math
import platform
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

COLUMNS = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']
SEED = 20261107


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stats(values):
    a = np.asarray(values, dtype=float)
    a = a[np.isfinite(a)]
    if not len(a):
        return {'n': 0}
    return {'n': len(a), 'mean': float(a.mean()), 'std': float(a.std()),
            **{k: float(v) for k, v in zip(['min', 'q01', 'q25', 'q50', 'q75', 'q99', 'max'],
                                            np.quantile(a, [0, .01, .25, .5, .75, .99, 1]))}}


def write_csv(path, rows):
    if not rows:
        return
    with Path(path).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def load(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f'Unexpected schema {reader.fieldnames}: {path}')
        rows = list(reader)
    for r in rows:
        r['t'] = int(round(float(r['Time']) * 1e6))
    return rows


class Replay:
    """Independent simple FIFO reference, deliberately not using engine OrderBook."""
    def __init__(self):
        self.book = {}
        self.seen = set()
        self.trades = []
        self.lifetimes = []
        self.checks = Counter(dict(unknown_cancel=0, reused_insert_id=0, cancel_payload_rows=0, crossing_G=0, filled_F=0, unfilled_F=0))
        self.inserted = self.executed = self.cancelled = self.discarded = 0
        self.sequence = 0

    def snapshot(self, depth=None):
        result = []
        for side in ['B', 'A']:
            orders = sorted((o for o in self.book.values() if o['side'] == side),
                            key=lambda o: ((-o['price'] if side == 'B' else o['price']), o['seq']))
            if orders and depth is not None:
                best = orders[0]['price']
                orders = [o for o in orders if abs(o['price'] - best) < depth]
            result.append([(o['id'], o['price'], o['q']) for o in orders])
        return result

    def apply(self, r):
        t, oid = r['t'], r['OrderId']
        if r['Operation'] == 'Cancel':
            self.checks['cancel_payload_rows'] += any(r[k] for k in ['Side', 'Price', 'Volume', 'Lifespan'])
            o = self.book.pop(oid, None)
            if o is None:
                self.checks['unknown_cancel'] += 1
            else:
                self.cancelled += o['q']
                self.lifetimes.append((t - o['t']) / 1e6)
            return 0
        if r['Operation'] != 'Insert':
            raise ValueError(f'Unknown operation: {r}')
        if oid in self.seen:
            self.checks['reused_insert_id'] += 1
        self.seen.add(oid)
        if oid in self.book:
            raise ValueError('Duplicate live ID')
        if r['Side'] not in ['B', 'A'] or r['Lifespan'] not in ['F', 'G']:
            raise ValueError(f'Unknown side/lifespan: {r}')
        q, price = int(r['Volume']), int(r['Price'])
        if min(q, price) <= 0 or t < 0:
            raise ValueError(f'Nonpositive insert: {r}')
        self.inserted += q
        self.sequence += 1
        o = dict(id=oid, side=r['Side'], price=price, q=q, seq=self.sequence, t=t)
        signed = 0
        opposite = self.snapshot()[1 if o['side'] == 'B' else 0]
        for maker_id, maker_price, _ in opposite:
            if not o['q'] or (price < maker_price if o['side'] == 'B' else price > maker_price):
                break
            maker = self.book[maker_id]
            amount = min(o['q'], maker['q'])
            maker['q'] -= amount
            o['q'] -= amount
            self.executed += amount
            sign = 1 if o['side'] == 'B' else -1
            signed += sign * amount
            self.trades.append(dict(t=t, price=maker_price, quantity=amount, sign=sign,
                                    taker=oid, maker=maker_id))
            if not maker['q']:
                del self.book[maker_id]
        if r['Lifespan'] == 'F':
            self.checks['filled_F' if o['q'] < q else 'unfilled_F'] += 1
        elif o['q'] < q:
            self.checks['crossing_G'] += 1
        if o['q'] and r['Lifespan'] == 'G':
            self.book[oid] = o
        else:
            self.discarded += o['q']
        return signed


def quote(snapshot):
    bids, asks = snapshot
    b = bids[0][1] if bids else math.nan
    a = asks[0][1] if asks else math.nan
    bq = sum(q for _, p, q in bids if p == b)
    aq = sum(q for _, p, q in asks if p == a)
    return b, a, bq, aq


def ofi(previous, current):
    b0, a0, B0, A0 = previous
    b, a, B, A = current
    if not np.isfinite([b0, a0, b, a]).all():
        return 0.0
    return float((b >= b0)*B - (b <= b0)*B0 - (a <= a0)*A + (a >= a0)*A0)


def asof_indices(times, targets):
    return np.searchsorted(times, targets, side='right') - 1


class Correspondence(BaseStrategy):
    def __init__(self, rows):
        super().__init__()
        self.rows = rows
        self.ref = Replay()
        self.i = 0
        self.trade_count = 0

    def on_order_book_change(self, snapshot, trades):
        old_count = len(self.ref.trades)
        self.ref.apply(self.rows[self.i])
        expected = self.ref.snapshot(20)
        actual = [[(o.order_id, o.price, o.quantity) for o in side]
                  for side in [snapshot.bids, snapshot.asks]]
        assert actual == expected, f'Book mismatch at row {self.i}'
        expected_trades = self.ref.trades[old_count:]
        assert len(expected_trades) == len(trades)
        for e, a in zip(expected_trades, trades):
            assert (e['t'], e['price'], e['quantity'], e['maker'], e['taker'], e['sign']) == (
                a.timestamp_us, a.price, a.quantity, a.maker_order_id, a.taker_order_id,
                1 if a.book_side == 'ask' else -1)
        self.trade_count += len(trades)
        self.i += 1


class PulseProbe(BaseStrategy):
    """Fixed one-lot trade-following probe. A probe, not a submission candidate."""
    def __init__(self, start, end, hold_s=5, direction=1):
        super().__init__()
        self.start, self.end, self.hold = start, end, hold_s * 1e6
        self.direction = direction
        self.ledger = []
        self.position = 0
        self.waiting = False
        self.opened = 0
        self.next_entry = start
        self.entries = self.exits = self.rejections = self.unfilled = 0

    def on_private_order_update(self, e):
        if e.status in [OrderStatus.FILLED, OrderStatus.PARTIALLY_FILLED]:
            self.ledger.append(dict(t=e.timestamp_us, sign=self.pending_sign, q=e.filled_quantity, price=e.fill_price))
            self.position += self.pending_sign * e.filled_quantity
            if self.position:
                self.opened = e.timestamp_us
                self.entries += 1
            else:
                self.exits += 1
                self.next_entry = e.timestamp_us + 10_000_000
        if e.status in [OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED]:
            self.waiting = False
            self.rejections += e.status == OrderStatus.REJECTED
            self.unfilled += e.status == OrderStatus.CANCELED

    def on_order_book_change(self, snapshot, trades):
        t = snapshot.timestamp_us
        if self.waiting or not snapshot.bids or not snapshot.asks:
            return
        if self.position:
            if t - self.opened < self.hold and t < self.end - 60_000_000:
                return
            sign = -self.position
        else:
            if not self.start <= t < self.end - 60_000_000 or t < self.next_entry:
                return
            signed = sum((1 if tr.book_side == 'ask' else -1)*tr.quantity for tr in trades
                         if tr.maker_owner == tr.taker_owner == 'market')
            if not signed:
                return
            sign = (1 if signed > 0 else -1) * self.direction
        self.pending_sign = sign
        self.waiting = True
        self.send_order(OrderRequest(side=Side.BUY if sign > 0 else Side.SELL,
            price=snapshot.asks[0].price if sign > 0 else snapshot.bids[0].price,
            quantity=1, order_type=OrderType.IOC))


def engine_config(latency=5):
    return SimulationConfig(order_accept_delay_ms=latency, public_depth=20,
        max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000)


def block_interval(times, values):
    # Resample contiguous 60s block totals, preserving overlapping-target dependence within blocks.
    # One synthetic hour: this is conditional descriptive uncertainty, not day-level inference.
    block_ids = (times // 60).astype(int)
    unique = np.unique(block_ids)
    sums = np.array([values[block_ids == b].sum() for b in unique])
    counts = np.array([(block_ids == b).sum() for b in unique])
    if len(unique) < 2:
        return None, None, len(unique)
    rng = np.random.default_rng(SEED)
    chosen = rng.integers(0, len(unique), size=(2000, len(unique)))
    means = sums[chosen].sum(axis=1)/counts[chosen].sum(axis=1)
    low, high = np.quantile(means, [.025, .975])
    return float(low), float(high), len(unique)


def signal_table(grid, mid, features, duration):
    results = []
    # No training on future data: feature signs fixed by their economic hypothesis.
    for h in [1, 5, 10]:
        y = np.full(len(mid), np.nan)
        y[:-h] = mid[h:] - mid[:-h]
        for name, x in features.items():
            for label, lo, hi in [('train', 0, .5), ('validation', .5, .75), ('test', .75, 1)]:
                mask = (grid >= lo*duration) & (grid + h < hi*duration) & np.isfinite(x) & np.isfinite(y)
                a, b = x[mask], y[mask]
                active = a != 0
                moving = active & (b != 0)
                corr = float(np.corrcoef(a, b)[0, 1]) if len(a) > 2 and np.std(a) > 0 and np.std(b) > 0 else None
                markout = np.sign(a[active])*b[active]
                ci_lo, ci_hi, n_blocks = block_interval(grid[mask][active], markout)
                results.append(dict(feature=name, horizon_s=h, split=label, n=len(a),
                    n_active=int(active.sum()), n_moving=int(moving.sum()), correlation=corr,
                    bootstrap_60s_ci_low=ci_lo, bootstrap_60s_ci_high=ci_hi, bootstrap_blocks=n_blocks,
                    signed_mid_change=float(markout.mean()) if len(markout) else None,
                    hit_rate_moving=float((np.sign(a[moving]) == np.sign(b[moving])).mean()) if moving.any() else None))
    return results


def analyze(path, out, plain, provenance):
    out.mkdir(parents=True, exist_ok=True)
    rows = load(path)
    if len(rows) < 2:
        raise ValueError('At least two rows required')
    times = np.array([r['t'] for r in rows], dtype=np.int64)
    if (np.diff(times) < 0).any():
        raise ValueError('Unsorted timestamps: not silently sorting')
    ref = Replay()
    records = []
    last = (math.nan, math.nan, 0, 0)
    cumulative_ofi = cumulative_flow = 0
    valid_ofi = 0
    for r in rows:
        signed = ref.apply(r)
        snapshot = ref.snapshot()
        b, a, bq, aq = current = quote(snapshot)
        valid = np.isfinite(b) and np.isfinite(a)
        valid_ofi += valid and np.isfinite(last[:2]).all()
        cumulative_ofi += ofi(last, current)
        cumulative_flow += signed
        records.append([b, a, bq, aq, sum(o['q'] for o in ref.book.values() if o['side'] == 'B'),
                        sum(o['q'] for o in ref.book.values() if o['side'] == 'A'),
                        len(snapshot[0]), len(snapshot[1]), cumulative_ofi, cumulative_flow])
        last = current
    arr = np.array(records, dtype=float)
    mid = (arr[:, 0] + arr[:, 1])/2
    spread = arr[:, 1] - arr[:, 0]
    valid = np.isfinite(mid)
    dt = np.r_[np.diff(times), 0] / 1e6
    duration = (times[-1] - times[0])/1e6
    residual = sum(o['q'] for o in ref.book.values())
    balance = ref.inserted - 2*ref.executed - ref.cancelled - ref.discarded - residual
    assert balance == 0
    assert not ((spread <= 0) & valid).any()
    # Half-second offset avoids arbitrarily favoring the starter's integer-time cancel bursts.
    grid = np.arange(times[0]/1e6 + .5, times[-1]/1e6, 1)
    idx = asof_indices(times, grid*1e6)
    g = arr[idx]
    gm = (g[:, 0] + g[:, 1])/2
    imbalance = (g[:, 2] - g[:, 3]) / np.where(g[:, 2] + g[:, 3] > 0, g[:, 2] + g[:, 3], np.nan)
    imbalance[~np.isfinite(gm)] = np.nan
    momentum = np.r_[np.nan, np.diff(gm)]
    flow5 = np.full(len(grid), np.nan)
    flow5[5:] = g[5:, 9] - g[:-5, 9]
    event_ofi = np.r_[np.nan, np.diff(g[:, 8])]
    sampled_ofi = np.r_[np.nan, [ofi(tuple(g[i-1,:4]),tuple(g[i,:4])) for i in range(1,len(g))]]
    features = {'sampled_ofi_1s': sampled_ofi, 'imbalance': imbalance, 'momentum_1s': momentum, 'signed_trade_volume_5s': flow5,
                'ofi_1s_partial': event_ofi}
    signals = signal_table(grid - times[0]/1e6, gm, features, duration)
    offset_sensitivity = []
    for offset in [0, .25, .5, .75]:
        sg = np.arange(times[0]/1e6+offset, times[-1]/1e6, 1)
        si = asof_indices(times,sg*1e6)
        sm = mid[si]
        offset_sensitivity.append(dict(offset_s=offset, n=len(sm), missing_mid=int((~np.isfinite(sm)).sum()),
            valid_fraction=float(np.isfinite(sm).mean()), price_change_std=stats(np.diff(sm)).get('std')))
    returns = np.diff(gm)
    log_returns = np.diff(np.log(gm))
    # Duration weighting keeps microsecond cancel/reinsert states in their proper scale.
    weights = dt[valid]
    weighted = lambda x: float(np.average(x[valid], weights=weights))
    trade_rows = ref.trades
    trade_t = np.array([t['t']/1e6 for t in trade_rows])
    event_study = []
    for lag in [-5, -1, 0, .005, .1, .5, 1, 2, 5, 10, 20]:
        eligible = (trade_t+lag >= times[0]/1e6) & (trade_t+lag <= times[-1]/1e6)
        ti=asof_indices(times,(trade_t[eligible]+lag)*1e6)
        tm=mid[ti]
        pre_idx=asof_indices(times,trade_t[eligible]*1e6-1)
        vals=np.array([tr['sign'] for tr,ok in zip(trade_rows,eligible) if ok])*(tm-mid[pre_idx])
        event_study.append(dict(lag_s=lag,**stats(vals)))
    markouts = []
    for h in [0.005, 1, 5, 10]:
        eligible = trade_t + h <= times[-1]/1e6
        ti = asof_indices(times, (trade_t[eligible] + h)*1e6)
        tm = mid[ti]
        vals = np.array([tr['sign'] for tr, ok in zip(trade_rows, eligible) if ok]) * (
            tm - np.array([tr['price'] for tr, ok in zip(trade_rows, eligible) if ok]))
        markouts.append(dict(horizon_s=h, **stats(vals)))
    # Fifteen-minute blocks are descriptive regimes, not market sessions.
    blocks = []
    for lo in np.arange(0, duration, 900):
        hi = min(lo+900, duration)
        mask = (grid-times[0]/1e6 >= lo) & (grid-times[0]/1e6 < hi)
        sample = gm[mask]
        rr = np.diff(sample)
        emask = (times-times[0] >= lo*1e6) & (times-times[0] < hi*1e6)
        blocks.append(dict(start_s=float(lo), end_s=float(hi), events=int(emask.sum()),
            trades=int(((trade_t-times[0]/1e6 >= lo) & (trade_t-times[0]/1e6 < hi)).sum()),
            mid_change=float(sample[-1]-sample[0]), return_std=float(np.nanstd(rr)),
            realized_variation=float(np.nansum(rr**2)), mean_spread=float(np.nanmean(g[mask, 1]-g[mask, 0]))))
    per_second = np.bincount(((times-times[0])//1_000_000).astype(int))
    counts = Counter((r['Operation'], r['Side'], r['Lifespan']) for r in rows)
    volumes = {f'{s}_{life}': stats([int(r['Volume']) for r in rows
                if r['Operation']=='Insert' and r['Side']==s and r['Lifespan']==life])
                for s in ['B', 'A'] for life in ['G', 'F']}
    lifetime = ref.lifetimes
    checker = Correspondence(rows)
    no_trade = ExchangeSimulator(checker, engine_config()).run(plain)
    assert checker.i == len(rows)
    assert no_trade.pnl == 0 and no_trade.inventory == 0
    probes = []
    for direction, latency in [(1, 5), (1, 20), (-1, 5)]:
        for name, lo, hi in [('train',0,.5), ('validation',.5,.75), ('test',.75,1)]:
            start = int(times[0] + lo*duration*1e6)
            end = int(times[0] + hi*duration*1e6)
            strategy = PulseProbe(start, end, direction=direction)
            sim = ExchangeSimulator(strategy, engine_config(latency))
            result = sim.run(plain)
            curve = sim.pnl_curve(result.pnl)
            write_csv(out/f'probe_{direction:+d}_{latency}ms_{name}_pnl.csv', [dict(t=t, pnl=p) for t,p in curve])
            ledger = strategy.ledger
            assert result.inventory == 0, 'Probe did not flatten'
            assert not ledger or (ledger[0]['t'] >= start and ledger[-1]['t'] < end), 'Probe crosses split'
            ledger_cash = sum(-e['sign']*e['q']*e['price'] for e in ledger)
            assert ledger_cash == result.cash == result.pnl
            roundtrips = [(-a['sign']*a['price']-b['sign']*b['price']) for a,b in zip(ledger[::2],ledger[1::2])]
            write_csv(out/f'probe_{direction:+d}_{latency}ms_{name}_fills.csv', ledger)
            probes.append(dict(split=name, direction=direction, latency_ms=latency, entries=strategy.entries,
                profitable_roundtrip_fraction=float(np.mean(np.array(roundtrips)>0)),
                average_roundtrip=float(np.mean(roundtrips)),
                min_roundtrip=int(min(roundtrips)), max_roundtrip=int(max(roundtrips)),
                first_fill_us=ledger[0]['t'], last_fill_us=ledger[-1]['t'],
                exits=strategy.exits, unfilled_ioc=strategy.unfilled, rejections=strategy.rejections,
                **result.model_dump(mode='json'),
                extra_fee_0_1_pnl=result.pnl-.1*result.traded_volume,
                extra_fee_0_5_pnl=result.pnl-.5*result.traded_volume))
    data = dict(file=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        provenance=provenance, sha256=digest(path), uncompressed_sha256=digest(plain),
        rows=len(rows), start_us=int(times[0]), end_us=int(times[-1]), duration_s=duration,
        counts={'|'.join(k):v for k,v in sorted(counts.items())},
        checks=dict(ref.checks, timestamp_decreases=int((np.diff(times)<0).sum()),
            same_timestamp=int((np.diff(times)==0).sum()), nonpositive_spread=int(((spread<=0)&valid).sum()),
            missing_side_event_count=int((~valid).sum()), missing_side_seconds=float(dt[~valid].sum()),
            conservation_residual=balance, engine_compared_snapshots=checker.i,
            engine_compared_trades=checker.trade_count, valid_ofi_transitions=int(valid_ofi),
            total_transitions=len(rows)-1),
        volume_ledger=dict(inserted=ref.inserted, matched_quantity=ref.executed,
            cancelled_remaining=ref.cancelled, ioc_discarded=ref.discarded, terminal_resting=residual),
        interarrival_us=stats(np.diff(times)),
        interarrival_exactly_1us=int((np.diff(times)==1).sum()),
        event_mid=stats(mid),
        events_per_second=stats(per_second),
        event_count_fano=float(np.var(per_second)/np.mean(per_second)),
        insert_volumes=volumes, cancel_lifetime_s=stats(lifetime),
        event_weighted=dict(spread=stats(spread), imbalance=stats(((arr[:,2]-arr[:,3])/np.maximum(arr[:,2]+arr[:,3],1))[valid])),
        time_weighted=dict(valid_fraction=float(weights.sum()/duration), spread=weighted(spread),
            bid_total_depth=weighted(arr[:,4]), ask_total_depth=weighted(arr[:,5]),
            bid_orders=weighted(arr[:,6]), ask_orders=weighted(arr[:,7])),
        offset_sensitivity=offset_sensitivity,
        event_study_signed_mid_change=event_study,
        one_second_grid=dict(n=len(grid), missing_mid=int((~np.isfinite(gm)).sum()),
            mid=stats(gm), spread=stats(g[:,1]-g[:,0]), imbalance=stats(imbalance),
            price_change=stats(returns), log_return=stats(log_returns),
            zero_return_fraction=float(np.mean(returns==0)), realized_variation=float(np.nansum(returns**2)),
            lag1_return_correlation=float(np.corrcoef(returns[:-1],returns[1:])[0,1]),
            return_autocorrelations={str(lag):float(np.corrcoef(returns[:-lag],returns[lag:])[0,1]) for lag in [1,2,5,10,20]}),
        trades=dict(n=len(trade_rows), quantity=stats([t['quantity'] for t in trade_rows]),
            price=stats([t['price'] for t in trade_rows]),
            sign_lag1_correlation=float(np.corrcoef([t['sign'] for t in trade_rows[:-1]],[t['sign'] for t in trade_rows[1:]])[0,1]),
            buy_volume=sum(t['quantity'] for t in trade_rows if t['sign']==1),
            sell_volume=sum(t['quantity'] for t in trade_rows if t['sign']==-1),
            interarrival_s=stats(np.diff(trade_t)), markouts=markouts),
        blocks=blocks, signals=signals, probes=probes)
    write_csv(out/'signals.csv', signals)
    write_csv(out/'event_study.csv', event_study)
    write_csv(out/'offset_sensitivity.csv', offset_sensitivity)
    write_csv(out/'trades.csv', trade_rows)
    write_csv(out/'regimes.csv', blocks)
    write_csv(out/'probes.csv', probes)
    write_csv(out/'grid_1s.csv', [dict(t_s=float(t), mid=float(m), bid=float(b), ask=float(a),
        bid_q=float(B), ask_q=float(A), imbalance=float(im), momentum_1s=float(mom),
        signed_volume_5s=float(fl), ofi_1s_partial=float(of))
        for t,m,(b,a,B,A,*_),im,mom,fl,of in zip(grid,gm,g,imbalance,momentum,flow5,event_ofi)])
    (out/'summary.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
    plot(out, times, arr, grid, gm, per_second, trade_rows, signals, probes, event_study)
    return data


def plot(out, times, arr, grid, mid, intensity, trades, signals, probes, event_study):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10, 'axes.spines.top':False, 'axes.spines.right':False,
                         'svg.hashsalt':'qminers-audit-20261107'})
    def save(fig, name):
        fig.savefig(out/f'{name}.png', dpi=160, bbox_inches='tight')
        fig.savefig(out/f'{name}.svg', bbox_inches='tight', metadata={'Date':None})
        svg_path = out/f'{name}.svg'
        svg_path.write_text('\n'.join(line.rstrip() for line in svg_path.read_text().splitlines())+'\n')
        plt.close(fig)
    fig, ax = plt.subplots(3,1, figsize=(10,9), layout='constrained')
    ax[0].plot(grid/60,mid,lw=1)
    ax[0].set(ylabel='Midpoint [ticks]', title='SYNTHETIC STARTER — one file, no competition evidence')
    ax[1].plot(np.arange(len(intensity))/60,intensity,lw=.6)
    ax[1].set(ylabel='Events / second')
    ts=np.array([tr['t']/1e6/60 for tr in trades]); signs=np.array([tr['sign'] for tr in trades])
    prices=np.array([tr['price'] for tr in trades])
    ax[2].scatter(ts,prices,c=np.where(signs>0,'#0072B2','#D55E00'),s=6)
    ax[2].set(xlabel='Elapsed time [minutes]',ylabel='Trade price [ticks]')
    for a in ax:
        for boundary in [30,45]: a.axvline(boundary,color='gray',ls='--',lw=.8)
    save(fig,'overview')
    fig, ax=plt.subplots(2,2,figsize=(10,7),layout='constrained')
    ax[0,0].hist(np.diff(times),bins=np.geomspace(1,max(np.diff(times))+1,40))
    ax[0,0].set(xscale='log',xlabel='Interarrival [microseconds]',ylabel='Event count')
    ax[0,1].hist(arr[:,1]-arr[:,0],bins=20)
    ax[0,1].set(xlabel='Spread [ticks], valid event states',ylabel='Count')
    im=(arr[:,2]-arr[:,3])/np.maximum(arr[:,2]+arr[:,3],1)
    mask=np.isfinite(arr[:,0]+arr[:,1])
    ax[1,0].hist(im[mask],bins=30)
    ax[1,0].set(xlabel='Best-queue imbalance, valid event states',ylabel='Count')
    r=np.diff(mid); ax[1,1].hist(r[np.isfinite(r)],bins=25)
    ax[1,1].set(xlabel='1-second midpoint change [ticks]',ylabel='Count')
    save(fig,'microstructure')
    fig,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    names=list(dict.fromkeys(s['feature'] for s in signals))
    for split,color in [('train','#777777'),('validation','#0072B2'),('test','#D55E00')]:
        vals=[next(s['signed_mid_change'] for s in signals if s['feature']==n and s['split']==split and s['horizon_s']==5) for n in names]
        ax[0].plot(range(len(names)),vals,'o-',label=split,color=color)
    ax[0].set_xticks(range(len(names)),['Sampled OFI\n1s','Queue\nimbalance','Momentum\n1s','Signed volume\n5s','Partial OFI\n1s'])
    ax[0].set(ylabel='sign(feature) × 5s midpoint change [ticks]',title='Forecast diagnostic, no execution costs')
    ax[0].axhline(0,color='gray',lw=.8);ax[0].legend()
    for lat,color in [(5,'#0072B2'),(20,'#D55E00')]:
        ps=[p for p in probes if p['latency_ms']==lat and p['direction']==1]
        ax[1].plot([p['split'] for p in ps],[p['pnl'] for p in ps],'o-',color=color,label=f'{lat}ms')
    ax[1].set(ylabel='Simulator PnL [tick × lot]',title='Fixed one-lot pulse probe; unequal split lengths')
    ax[1].axhline(0,color='gray',lw=.8);ax[1].legend()
    save(fig,'signals_execution')
    fig,ax=plt.subplots(figsize=(8,4),layout='constrained')
    ax.plot([e['lag_s'] for e in event_study],[e.get('mean',math.nan) for e in event_study],'o-',color='#0072B2')
    ax.axhline(0,color='gray',lw=.8);ax.axvline(0,color='gray',ls='--',lw=.8)
    ax.set(xlabel='Seconds relative to aggressive trade',ylabel='Signed midpoint change from pre-trade [ticks]',
           title='Synthetic event study: overlapping observations, no execution prices')
    save(fig,'event_study')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=ROOT/'data')
    parser.add_argument('--out',type=Path,default=Path(__file__).parent/'results')
    parser.add_argument('--provenance',default='unknown: confirm source before interpretation')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    files=sorted(p for p in args.data.rglob('*') if p.is_file()) if args.data.is_dir() else [args.data]
    datasets=[p for p in files if p.name.endswith(('.csv','.csv.gz'))]
    inventory=[dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
                    bytes=p.stat().st_size,sha256=digest(p)) for p in files]
    write_csv(args.out/'inventory.csv',inventory)
    manifest=dict(seed=SEED,python=platform.python_version(),
        packages={p:importlib.metadata.version(p) for p in ['numpy','matplotlib','pydantic']},
        source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        source_hashes={str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__),Path(__file__).with_name('test_analysis.py'),ROOT/'simulator/simulator.py',ROOT/'simulator/models.py',ROOT/'simulator/main.py',ROOT/'README.md']},
        command=sys.argv, inventory=inventory, dataset_count=len(datasets),
        experiment=dict(grid='asof event <= t; t=0.5s+k seconds', splits=[.5,.75],
            horizons_s=[1,5,10],purge='target strictly before split end',
            trading_probe='fixed trade-direction, 1 lot, hold 5s, cooldown 10s, entry stops 60s before split end',
            latencies_ms=[5,20],negative_control='opposite trade direction at 5ms', bootstrap='60s blocks, 2000 samples, conditional on synthetic file', fees_per_filled_lot=[0,.1,.5]))
    if not datasets:
        raise ValueError('No CSV datasets found')
    for i,path in enumerate(datasets):
        label='synthetic starter; README + initial commit d13139d; not round/playground data' if (
            path.resolve()==(ROOT/'data/sample.csv.gz').resolve() and
            subprocess.check_output(['git','show','d13139d:data/sample.csv.gz'],cwd=ROOT)==path.read_bytes()) else args.provenance
        target=args.out/f'{i:02d}_{path.name.replace(".csv", "").replace(".gz", "")}'
        with tempfile.TemporaryDirectory(prefix='qminers-audit-') as tmp:
            plain=Path(tmp)/'input.csv'
            if path.suffix=='.gz':
                with gzip.open(path,'rb') as src,plain.open('wb') as dst: shutil.copyfileobj(src,dst)
            else: shutil.copyfile(path,plain)
            result=analyze(path,target,plain,label)
            print(json.dumps(dict(dataset=str(path),rows=result['rows'],trades=result['trades']['n'],checks=result['checks'])))
    manifest['output_hashes']={str(p.relative_to(args.out)):digest(p) for p in sorted(args.out.rglob('*')) if p.is_file() and p.name!='manifest.json'}
    (args.out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')

if __name__=='__main__':
    main()
