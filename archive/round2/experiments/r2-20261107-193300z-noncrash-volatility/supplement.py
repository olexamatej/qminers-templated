"""Registered continuation/reversal diagnostics and unfiltered causal-volatility contrast."""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import HERE, ROOT, bad_periods, clear_intervals, market_grid, stats, weighted_markouts

result = {'serial_diagnostics': {}, 'causal_volatility_all_fills': {}}
for round_number in (1, 2):
    frame, manifest = market_grid(round_number)
    mid = frame.mid.to_numpy()
    spread = frame.spread.to_numpy()
    bad = bad_periods(mid, 1, 5)
    rows = []
    for lookback in (1, 5, 30):
        for horizon in (1, 5):
            at = np.arange(lookback, len(mid) - horizon)
            valid = clear_intervals(bad, at - lookback, at + horizon)
            at = at[valid]
            past = mid[at] - mid[at - lookback]
            future = mid[at + horizon] - mid[at]
            active = past != 0
            edge = np.sign(past[active]) * future[active]
            rows.append({'lookback_s': lookback, 'horizon_s': horizon, 'n': len(edge),
                         'correlation': float(np.corrcoef(past, future)[0, 1]),
                         'momentum_gross_ticks': float(edge.mean()),
                         'reversal_gross_ticks': float(-edge.mean()),
                         'mean_half_spread_ticks': float(np.mean(spread[at[active]]) / 2)})
    result['serial_diagnostics'][f'round{round_number}'] = rows

for name in ('hb5', 'g'):
    arrays = np.load(ROOT / 'logs/noncrash-vol' / f'{name}.npz')
    samples, fills = arrays['samples'], arrays['fills']
    times = np.arange(100_000, 6_000_000_000, 100_000)

    def asof(query):
        index = np.searchsorted(samples[:, 0], query, side='right') - 1
        safe = np.maximum(index, 0)
        valid = ((index >= 0) & (query <= 5999996013) &
                 (query - samples[safe, 0] <= 200_000) &
                 (samples[safe, 1] > 0) & (samples[safe, 2] > samples[safe, 1]))
        return np.where(valid, (samples[safe, 1] + samples[safe, 2]) / 2, np.nan)

    mid = asof(times)
    lag = np.r_[np.full(10, np.nan), mid[:-10]]
    vol = pd.Series((mid - lag) ** 2).rolling(300, min_periods=300).mean().pow(.5).to_numpy()
    fi = np.searchsorted(times, fills[:, 0], side='left') - 1
    fv = vol[np.maximum(fi, 0)]
    future = fills[:, 0] + 5e6
    left = np.maximum(np.searchsorted(times, fills[:, 0], side='right') - 1, 0)
    right = np.searchsorted(times, future, side='right') - 1
    valid = (future <= times[-1]) & (fi >= 0) & clear_intervals(~np.isfinite(mid), left, right)
    returns = fills[:, 1] * (asof(future) - fills[:, 2])
    quote = (fills[:, 7] != 8) & (fills[:, 7] != 9)
    take = fills[:, 7] == 8
    rows = []
    for lo, hi in zip((0, 1.5, 2.5, 3.5, 5, 8), (1.5, 2.5, 3.5, 5, 8, np.inf)):
        mask = valid & (fv >= lo) & (fv < hi)
        rows.append({'lower': lo, 'upper': hi if np.isfinite(hi) else None,
                     'quote_5s': weighted_markouts(fills, returns, mask & quote),
                     'take_5s': weighted_markouts(fills, returns, mask & take)})
    result['causal_volatility_all_fills'][name] = rows

with (HERE / 'results/supplement.json').open('x') as stream:
    json.dump(result, stream, indent=2, allow_nan=False)
    stream.write('\n')
print(json.dumps(result, indent=2))
