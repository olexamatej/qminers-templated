"""Time-block summary of the market: what the book did in each block.

Descriptive only. Blocks are aligned to whole multiples of the block length on the tape
clock. Market state columns are 1 s samples (state after the last event <= t); counters
(trades, volume, signed flow, OFI) cover (t-1 s, t].
"""

import math
from bisect import bisect_right

BLOCKS = (60, 300, 900)


def asof(times: list[int], values: list[float], t: int) -> float | None:
    index = bisect_right(times, t) - 1
    return values[index] if index >= 0 else None


def mean(values) -> float | None:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def std(values) -> float | None:
    values = [v for v in values if v is not None]
    if len(values) < 2:
        return None
    m = sum(values) / len(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


def edges(t0: int, t1: int, seconds: int) -> list[int]:
    step = seconds * 1_000_000
    result = [t0]
    boundary = (t0 // step + 1) * step
    while boundary < t1:
        result.append(boundary)
        boundary += step
    return result + [t1]


def market_blocks(points: list[dict], t0: int, t1: int, seconds: int) -> list[dict]:
    if seconds not in BLOCKS:
        raise ValueError(f'Block must be one of {BLOCKS} s')
    times = [p['timestamp_us'] for p in points]
    # Open/close use the last *quoted* mid <= boundary, so consecutive blocks chain exactly.
    quoted = [p for p in points if p['mid'] is not None]
    quote_times, quote_mids = [p['timestamp_us'] for p in quoted], [p['mid'] for p in quoted]
    result = []
    bounds = edges(t0, t1, seconds)
    for a, b in zip(bounds, bounds[1:]):
        inside = points[bisect_right(times, a):bisect_right(times, b)]  # timestamps in (a, b]
        block_mids = [p['mid'] for p in inside if p['mid'] is not None]
        start = asof(quote_times, quote_mids, a)
        if start is None and block_mids:
            start = block_mids[0]
        end = asof(quote_times, quote_mids, b)
        end = start if end is None else end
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
        z = block['ret'] / scale if scale and block['ret'] is not None else None
        block['z'] = z
        block['stress'] = None if z is None else 'down' if z <= -2 else 'up' if z >= 2 else None
    return result
