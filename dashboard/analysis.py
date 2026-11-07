"""Time-block attribution: what the market did in each block and what each run earned there.

Descriptive only. Blocks are aligned to whole multiples of the block length on the tape
clock. Market state columns are 1 s samples (state after the last event <= t); counters
(trades, volume, signed flow, OFI) cover (t-1 s, t]. Run PnL per block uses the last saved
sample <= each boundary, without interpolation; before a run's first sample PnL is 0.
"""
from bisect import bisect_right
import math

BLOCKS = (60, 300, 900)


def asof(times, values, t, default=None):
    index = bisect_right(times, t) - 1
    return values[index] if index >= 0 else default


def mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def std(values):
    values = [v for v in values if v is not None]
    if len(values) < 2:
        return None
    m = sum(values) / len(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


def correlation(xs, ys):
    pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pairs) < 3:
        return None, None
    mx = sum(x for x, _ in pairs) / len(pairs)
    my = sum(y for _, y in pairs) / len(pairs)
    sxx = sum((x - mx) ** 2 for x, _ in pairs)
    syy = sum((y - my) ** 2 for _, y in pairs)
    sxy = sum((x - mx) * (y - my) for x, y in pairs)
    if sxx == 0 or syy == 0:
        return None, None
    return sxy / math.sqrt(sxx * syy), sxy / sxx


def edges(t0, t1, seconds):
    step = seconds * 1_000_000
    result = [t0]
    boundary = (t0 // step + 1) * step
    while boundary < t1:
        result.append(boundary)
        boundary += step
    return result + [t1]


def market_blocks(points, t0, t1, seconds):
    times = [p['timestamp_us'] for p in points]
    # Open/close use the last *quoted* mid <= boundary, so consecutive blocks chain exactly.
    quoted = [p for p in points if p['mid'] is not None]
    quote_times, quote_mids = [p['timestamp_us'] for p in quoted], [p['mid'] for p in quoted]
    result = []
    bounds = edges(t0, t1, seconds)
    for a, b in zip(bounds, bounds[1:]):
        lo, hi = bisect_right(times, a), bisect_right(times, b)
        inside = points[lo:hi]  # timestamps in (a, b]
        block_mids = [p['mid'] for p in inside if p['mid'] is not None]
        start = asof(quote_times, quote_mids, a)
        if start is None and block_mids:
            start = block_mids[0]
        end = asof(quote_times, quote_mids, b, start)
        changes = [y - x for x, y in zip(block_mids, block_mids[1:])]
        result.append({
            'start_us': a, 'end_us': b, 'samples': len(inside),
            'mid_open': start, 'mid_close': end,
            'ret': end - start if start is not None and end is not None else None,
            'high': max(block_mids) if block_mids else None, 'low': min(block_mids) if block_mids else None,
            'vol': std(changes),
            'spread': mean(p['spread'] for p in inside), 'imbalance': mean(p['imbalance'] for p in inside),
            'depth': mean((p['bid_visible'] or 0) + (p['ask_visible'] or 0) for p in inside if p['bid_visible'] is not None),
            'flow': sum(p['signed_volume'] or 0 for p in inside), 'volume': sum(p['volume'] or 0 for p in inside),
            'trades': sum(p['trades'] or 0 for p in inside), 'ofi': sum(p['ofi'] or 0 for p in inside),
        })
    previous = None
    for block in result:
        block['momentum'] = previous  # return of the preceding block, known at this block's start
        previous = block['ret']
    scale = std([b['ret'] for b in result])
    for block in result:
        block['z'] = block['ret'] / scale if scale and block['ret'] is not None else None
        block['stress'] = ('down' if block['z'] <= -2 else 'up' if block['z'] >= 2 else None) if block['z'] is not None else None
    return result


def run_blocks(logs, bounds):
    pnl_times = [p['timestamp_us'] for p in logs['pnl']]
    pnl = [p['pnl'] for p in logs['pnl']]
    fill_times = [f['timestamp_us'] for f in logs['fills']]
    inventory = [f['inventory'] for f in logs['fills']]
    result = []
    for a, b in zip(bounds, bounds[1:]):
        lo, hi = bisect_right(fill_times, a - 1), bisect_right(fill_times, b - 1)  # fills in [a, b)
        fills = logs['fills'][lo:hi]
        bought = sum(f['quantity'] for f in fills if f['side'] == 'B')
        sold = sum(f['quantity'] for f in fills if f['side'] == 'A')
        result.append({'pnl': asof(pnl_times, pnl, b, 0.0) - asof(pnl_times, pnl, a, 0.0),
                       'fills': len(fills), 'net': bought - sold,
                       'inventory': asof(fill_times, inventory, b - 1, 0.0)})
    return result


def attribution(market, runs, t0, t1, seconds):
    """Market blocks plus per-run block PnL, correlation and beta to block mid change."""
    if seconds not in BLOCKS:
        raise ValueError(f'Blok musí být jeden z {BLOCKS} s')
    bounds = edges(t0, t1, seconds)
    blocks = market_blocks(market, t0, t1, seconds) if market else [
        {'start_us': a, 'end_us': b} for a, b in zip(bounds, bounds[1:])]
    summary = {}
    for run_id, logs in runs.items():
        rows = run_blocks(logs, bounds)
        for block, row in zip(blocks, rows):
            block.setdefault('runs', {})[run_id] = row
        values = [r['pnl'] for r in rows]
        corr, beta = correlation([b.get('ret') for b in blocks], values)
        stress = [r['pnl'] for b, r in zip(blocks, rows) if b.get('stress')]
        worst = min(range(len(rows)), key=lambda i: values[i]) if rows else None
        summary[run_id] = {'corr_ret': corr, 'beta_ret': beta,
                           'corr_flow': correlation([b.get('flow') for b in blocks], values)[0],
                           'positive_blocks': sum(v > 0 for v in values), 'negative_blocks': sum(v < 0 for v in values),
                           'stress_pnl': sum(stress) if stress else None,
                           'worst_block': blocks[worst]['start_us'] if worst is not None else None,
                           'worst_pnl': values[worst] if worst is not None else None}
    return blocks, summary
