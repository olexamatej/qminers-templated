"""Detect sweeps on the exploration window [67us, 1350s) and measure causal future mid moves.

Runs the recording strategy through the native engine (no orders), post-processes sweep events
with configurable thresholds, and reports mean future 0.5/1/2/5 s mid change in the sweep
direction vs the entry cost (new touch). usage: analyze_sweeps.py [end_s] [out.npz]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

DATA = Path('/Users/Matyas.Krejza/Documents/hackathons/qminers-templated/data/round2.csv')
HERE = Path(__file__.replace('analyze_sweeps.py', '')) if '__file__' in dir() else Path(__file__).parent

end_s = float(sys.argv[1]) if len(sys.argv) > 1 else 1350.0
strategy = load_strategy_from_file(str(Path(__file__).parent / 'recorder_strategy.py'))
config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                          max_potential_position=1000, position_breach_penalty_per_second=10000.)
engine = ExchangeSimulator(strategy, config)
result = engine.run(DATA, start_us=67, end_us=int(end_s * 1_000_000))
print('callbacks', len(strategy.ts), 'market-only run pnl', result.pnl, flush=True)

ts = np.asarray(strategy.ts, dtype=np.int64)
df = pd.DataFrame({
    'ts': ts, 'b1': strategy.b1, 'a1': strategy.a1, 'bq': strategy.bq, 'aq': strategy.aq,
    'bvol': strategy.bvol, 'blvl': strategy.blvl, 'bmin': strategy.bmin, 'bmax': strategy.bmax,
    'svol': strategy.svol, 'slvl': strategy.slvl, 'smin': strategy.smin, 'smax': strategy.smax,
})
valid = (df.b1 > 0) & (df.a1 > 0) & (df.a1 > df.b1)
mid = np.where(valid, (df.b1 + df.a1) * 0.5, np.nan)
df['mid'] = mid

ok_ts = ts[valid.values]
ok_mid = mid[valid.values]

def future(h_us):
    j = np.searchsorted(ok_ts, ts + h_us)
    j = np.minimum(j, len(ok_ts) - 1)
    out = ok_mid[j].astype(float)
    out[ts + h_us > ok_ts[-1]] = np.nan
    return out

fwd = {h: future(int(h * 1_000_000)) for h in (0.5, 1, 2, 5)}

# rolling-window trade aggregates (pandas rolling on ts-indexed windows)
g = df.set_index('ts')
win_cache = {}
def windowed(win_ms):
    if win_ms in win_cache:
        return win_cache[win_ms]
    w = f'{win_ms}ms'
    r = g.rolling(w, closed='both')
    bv = r['bvol'].sum().to_numpy()
    sv = r['svol'].sum().to_numpy()
    bp = g['bmax'].where(g.bvol > 0)
    bp2 = g['bmin'].where(g.bvol > 0)
    sp = g['smax'].where(g.svol > 0)
    sp2 = g['smin'].where(g.svol > 0)
    bmaxw = g['bmax'].where(g.bvol > 0).rolling(w, closed='both').max().to_numpy()
    bminw = g['bmin'].where(g.bvol > 0).rolling(w, closed='both').min().to_numpy()
    smaxw = g['smax'].where(g.svol > 0).rolling(w, closed='both').max().to_numpy()
    sminw = g['smin'].where(g.svol > 0).rolling(w, closed='both').min().to_numpy()
    span_b = np.where(np.isnan(bmaxw), 0, bmaxw - np.nan_to_num(bminw, nan=0))
    span_s = np.where(np.isnan(smaxw), 0, smaxw - np.nan_to_num(sminw, nan=0))
    # levels touched in window ~ span+1 (upper bound; equal-price noise possible)
    lv_b = np.where(bv > 0, np.maximum(span_b + 1, np.nan_to_num(g['blvl'].rolling(w, closed='both').max().to_numpy())), 0)
    lv_s = np.where(sv > 0, np.maximum(span_s + 1, np.nan_to_num(g['slvl'].rolling(w, closed='both').max().to_numpy())), 0)
    win_cache[win_ms] = (bv, sv, lv_b, lv_s)
    return win_cache[win_ms]

last_report = {}
def report(mask_b, mask_s, name, cool_us=1000_000):
    for sign, m in (('buy', mask_b), ('sell', mask_s)):
        k = np.where(m & valid.values)[0]
        # one-shot per episode
        keep = []
        last = -10**18
        for i in k:
            if ts[i] - last >= cool_us:
                keep.append(i)
                last = ts[i]
        k = np.asarray(keep, dtype=int)
        if len(k) == 0:
            print(f'{name} {sign}: 0 events')
            continue
        entry = df.a1.to_numpy()[k] if sign == 'buy' else df.b1.to_numpy()[k]
        m0 = mid[k]
        cost = entry - m0
        line = f'{name} {sign}: n={len(k)} cost={cost.mean():.2f}'
        for h in (0.5, 1, 2, 5):
            d = fwd[h][k] - m0
            if sign == 'sell':
                d = -d
            prof = fwd[h][k] - entry if sign == 'buy' else entry - fwd[h][k]
            line += f' | {h}s mid{np.nanmean(d):+.2f}±{np.nanstd(d)/np.sqrt(len(k)):.2f} ent{np.nanmean(prof):+.2f}'
        for h in (1, 2):
            d = fwd[h][k] - m0
            if sign == 'sell':
                d = -d
            line += f' | win@{h}s {np.nanmean(d > cost):.0%}'
        print(line, flush=True)

print('--- per-callback (single callback) ---')
for lvls, lots, label in [(2, 0, 'cb-lv2'), (2, 50, 'cb-lv2+50L'), (3, 0, 'cb-lv3'),
                          (1, 100, 'cb-100L'), (1, 200, 'cb-200L'), (1, 400, 'cb-400L')]:
    report((df.blvl >= lvls) & (df.bvol >= max(lots, 1)), (df.slvl >= lvls) & (df.svol >= max(lots, 1)), label)

print('--- windowed ---')
for (lvls, lots, wms, label) in [(2, 50, 50, 'w50-lv2-50L'), (2, 150, 50, 'w50-lv2-150L'),
                                  (2, 50, 100, 'w100-lv2-50L'), (2, 150, 100, 'w100-lv2-150L'),
                                  (3, 0, 100, 'w100-lv3'), (2, 300, 100, 'w100-lv2-300L'),
                                  (1, 300, 200, 'w200-300L'), (2, 100, 200, 'w200-lv2-100L')]:
    bv, sv, lvb, lvs = windowed(wms)
    report((lvb >= lvls) & (bv >= lots), (lvs >= lvls) & (sv >= lots), label)

if len(sys.argv) > 2:
    np.savez(sys.argv[2], ts=ts, b1=df.b1.to_numpy(), a1=df.a1.to_numpy(), mid=mid.astype(float),
             bvol=df.bvol.to_numpy(), blvl=df.blvl.to_numpy(), svol=df.svol.to_numpy(), slvl=df.slvl.to_numpy())
    print('saved npz')
