import pickle, sys
import numpy as np
data = pickle.load(open(sys.argv[1], 'rb'))
H = (0.5, 2, 5, 15, 30, 60)
bins = ((0.3, 0.6), (0.6, 0.9), (0.9, 1.2), (1.2, 1.6), (1.6, 99))
acc = {b: {h: [] for h in H} for b in bins}
accg = {b: {h: [] for h in H} for b in bins}
for f in data:
    cb = f['cb']; t, mid, sp, vol, g, inv, pr = cb.T
    # thin to 50 ms grid to limit autocorrelation weight
    keep = np.r_[True, np.diff((t // 50_000)) > 0]
    t, mid, g, pr = t[keep], mid[keep], g[keep], pr[keep]
    for h in H:
        k = np.minimum(np.searchsorted(t, t + h * 1e6, side='left'), len(t) - 1)
        ok = t + h * 1e6 <= t[-1]
        d = np.sign(pr) * (mid[k] - mid)
        for b in bins:
            m = ok & (np.abs(pr) >= b[0]) & (np.abs(pr) < b[1])
            acc[b][h].append(d[m & (g == 0)]); accg[b][h].append(d[m & (g == 1)])
for name, A in (('ungated', acc), ('gated', accg)):
    print(name, ' |pred| bin -> E[sign*dmid] at', H)
    for b in bins:
        vals = [np.concatenate(A[b][h]) for h in H]
        print(f'  {b}: n={len(vals[0]):6d} ' + ' '.join(f'{v.mean():+.2f}' for v in vals))
