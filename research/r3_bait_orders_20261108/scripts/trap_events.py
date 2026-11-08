"""R3 TRAIN ONLY. Tape-level 'stale-level trap': a market LIMIT insert that rests in the tape at a price which, within the
last W ms, was still at/through the opposite market touch. Any quote of ours left on that vacated level is filled by it.
Reports rate, vacate->trap delay, how the level was vacated, a 'first warning' time, and the markout a joiner left on the
vacated level would take."""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1] if len(sys.argv) > 1 else '/tmp/r3bait/inserts.npz'))
W = 0.050
Rt, bb, ba, op, rec, pbb, pba = d['R_t'], d['R_bb'], d['R_ba'], d['R_op'], d['R_rec'], d['R_pbb'], d['R_pba']
It, Iside, Ipx, Ivol, Iioc, Itaken, Irow = d['I_t'], d['I_side'], d['I_px'], d['I_vol'], d['I_ioc'], d['I_taken'], d['I_row']
okm = (bb > 0) & (ba > 0); Mt = Rt[okm]; Mm = ((bb + ba) / 2.0)[okm]
def mid_at(ts):
    j = np.searchsorted(Mt, ts, side='right') - 1; return Mm[np.clip(j, 0, len(Mm) - 1)]
cand = np.nonzero((~Iioc) & (Itaken == 0))[0]
ev = []
for k in cand:
    r = Irow[k]; t = It[k]; p = Ipx[k]; buy = Iside[k]
    opp_prev = pba[r] if buy else pbb[r]           # opposite best just before the insert
    if opp_prev <= 0: continue
    lo = np.searchsorted(Rt, t - W, side='left')
    seg = (pba if buy else pbb)[lo:r + 1]           # opposite best before each row in window (incl. this row)
    hit = (seg > 0) & ((seg <= p) if buy else (seg >= p))
    if not hit.any(): continue
    j = lo + np.nonzero(hit)[0][-1]                  # last row (before-state) where opposite touch was at/through p
    level = seg[j - lo]                              # the vacated level a joiner sat on
    # the row j changed the opposite touch from <=p to >p: what was it?
    how = 'cancel' if op[j] == 1 else ('IOC/take' if Iioc[rec[j]] or Itaken[rec[j]] > 0 else 'other')
    # first warning: earliest row in (t-W, j] that was a cancel on the opposite side at a price at/through p
    first = Rt[j]
    for i in range(j, lo - 1, -1):
        if op[i] == 1 and rec[i] >= 0 and Iside[rec[i]] != buy and ((Ipx[rec[i]] <= p) if buy else (Ipx[rec[i]] >= p)):
            first = Rt[i]
        elif op[i] == 0 and Iside[rec[i]] != buy and ((Ipx[rec[i]] <= p) if buy else (Ipx[rec[i]] >= p)):
            break                                     # a fresh opposite order at the level resets the run
    s = 1 if buy else -1
    ev.append(dict(t=t, buy=buy, p=p, level=level, vol=Ivol[k], gap_ms=(t - Rt[j]) * 1e3, warn_ms=(t - first) * 1e3, how=how,
                   **{f'm{h}': -s * (mid_at(t + h) - level) for h in (0.005, 0.25, 1.0, 5.0, 30.0)}))
e = pd.DataFrame(ev)
pd.set_option('display.width', 220)
print(f'trap inserts (vacated <= {W*1e3:.0f} ms): {len(e)}  ({len(e)/60:.1f}/min), lots {e.vol.sum()}, buy share {e.buy.mean():.3f}')
print('how the level was vacated:', e.how.value_counts().to_dict())
print('\nmarkout for a joiner left on the vacated level (ticks/lot, lot-weighted):')
for h in (0.005, 0.25, 1.0, 5.0, 30.0):
    print(f'  {h:>6}s  {np.average(e[f"m{h}"], weights=e.vol):7.2f}   median {e[f"m{h}"].median():6.2f}')
b = [-0.001, 1, 5, 10, 20, 50]
print('\nvacate -> trap delay (ms):'); print(e.groupby(pd.cut(e.gap_ms, b), observed=True).agg(n=('vol', 'size'), lots=('vol', 'sum'), m1=('m1.0', 'mean')).to_string())
print('\nfirst warning (first opposite cancel at the level in the run) -> trap (ms):')
print(e.groupby(pd.cut(e.warn_ms, b), observed=True).agg(n=('vol', 'size'), lots=('vol', 'sum'), m1=('m1.0', 'mean')).to_string())
print('\nshare with warning >= 5 ms: %.2f  (gap >= 5 ms: %.2f)' % ((e.warn_ms >= 5).mean(), (e.gap_ms >= 5).mean()))
e.to_pickle('/tmp/r3bait/trap_events.pkl')
