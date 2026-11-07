"""Fill-conditional markout models from the full public tape (research only).

For every aggressive SELL event (it hits the bid) the label is the markout of a passive
bid fill: mid(t+5ms+H) - worst trade price. For BUY events: price - mid(t+5ms+H).
Features = the 25-feature vector at the event BEFORE the trade (state a resting quote sees).
LOFO by 40-min fold; prints OOS R2 and how well the existing 1 s forecast ranks the same labels.
"""
import json, sys
import numpy as np
src = open(__file__.replace('fill_model.py', 'cv_fit.py')).read()
src = src.split("b0 = np.searchsorted")[0].replace("TAPE, OUT = sys.argv[1], sys.argv[2]", "TAPE, OUT = 'logs/hmm/tape_full.npz', sys.argv[1]").replace("H = int(sys.argv[3]) if len(sys.argv) > 3 else 1_000_000", "H = int(sys.argv[2]) if len(sys.argv) > 2 else 1_000_000")
exec(src)
fut = mid[np.searchsorted(ts, ts + 5000 + H, side='right') - 1]
pre = np.r_[0, np.arange(len(ts) - 1)]           # index of the previous event
valid = (ts + 5000 + H <= ts[-1]) & (np.arange(len(ts)) > 0)
sell = valid & (c['sv'] > 0) & (c['spx'] > 0)
buy = valid & (c['bv'] > 0) & (c['bpx'] > 0)
FOLD = 2_400_000_000; PURGE = 60_000_000
hb1 = json.load(open('experiments/r1-20261107-135000z-hybrid-mm/research/coef_v2_fit0-4740s.json'))
bh = np.array([hb1['intercept']] + hb1['coef'])
for side, m, lab in (('bid', sell, fut - c['spx']), ('ask', buy, c['bpx'] - fut)):
    idx = np.nonzero(m)[0]
    Xs = X[pre[idx]]; y = lab[idx]; t = ts[idx]
    w = (c['sv'] if side == 'bid' else c['bv'])[idx]
    print(side, 'events', len(idx), 'mean markout (per event) %.3f' % y.mean())
    r2s = []
    for k in range(5):
        lo, hi = k * FOLD, (k + 1) * FOLD
        tr = (t + 5000 + H < lo - PURGE) | (t >= hi + PURGE)
        te = (t >= lo) & (t < hi)
        beta = np.linalg.lstsq(Xs[tr], y[tr], rcond=None)[0]
        p = Xs[te] @ beta
        r2s.append(1 - ((y[te] - p) ** 2).mean() / y[te].var())
        json.dump({'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]], 'side': side,
                   'excluded_fold': k, 'horizon_us': H}, open(f'{OUT}/fill_{side}_f{k}.json', 'w'))
    beta = np.linalg.lstsq(Xs, y, rcond=None)[0]
    json.dump({'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]], 'side': side, 'fit': 'all',
               'horizon_us': H}, open(f'{OUT}/fill_{side}_all.json', 'w'))
    pf = Xs @ beta
    pm = (Xs @ bh) * (1 if side == 'bid' else -1)
    print('  LOFO OOS R2', np.round(r2s, 4), ' corr(fill model, 1s forecast signed) %.3f' % np.corrcoef(pf, pm)[0, 1])
    for q in [0.1, 0.25, 0.5]:
        lo_f = pf < np.quantile(pf, q); lo_m = pm < np.quantile(pm, q)
        print(f'  worst {q:.0%} by fill model: mean markout {y[lo_f].mean():+.3f}; by 1s forecast: {y[lo_m].mean():+.3f}')
