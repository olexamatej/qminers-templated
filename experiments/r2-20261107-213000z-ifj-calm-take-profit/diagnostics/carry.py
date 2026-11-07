"""Inventory carry PnL sum(inv_i * dmid_i) bucketed by age since the last confirming signal (sign(pred)=sign(inv), |pred|>=CONF)."""
import pickle, sys
import numpy as np
data = pickle.load(open(sys.argv[1], 'rb'))
edges = [0, 1, 2, 5, 10, 20, 30, 60, 120, 1e9]
for CONF in (0.3, 0.6):
    tot = np.zeros(len(edges) - 1); tim = np.zeros(len(edges) - 1); totg = np.zeros(len(edges) - 1)
    per_fold = []
    for f in data:
        t, mid, sp, vol, g, inv, pr = f['cb'].T
        dmid = np.r_[np.diff(mid), 0]; dt = np.r_[np.diff(t), 0] / 1e6
        conf = (np.sign(pr) == np.sign(inv)) & (np.abs(pr) >= CONF) & (inv != 0)
        last = np.where(conf, t, -np.inf)
        last = np.maximum.accumulate(last)
        # age resets when inventory sign changes
        sgn = np.sign(inv); flip = np.r_[True, sgn[1:] != sgn[:-1]]
        lastflip = np.maximum.accumulate(np.where(flip, t, -np.inf))
        age = (t - np.maximum(last, lastflip)) / 1e6
        carry = inv * dmid
        b = np.digitize(age, edges) - 1
        fold = np.zeros(len(edges) - 1)
        for i in range(len(edges) - 1):
            m = b == i
            tot[i] += carry[m].sum(); tim[i] += dt[m].sum(); totg[i] += carry[m & (g == 1)].sum(); fold[i] = carry[m].sum()
        per_fold.append(fold)
    print(f'CONF={CONF}: age bucket [s] -> carry PnL total (gated part) / time share / per-fold')
    pf = np.array(per_fold)
    for i in range(len(edges) - 1):
        print(f'  [{edges[i]:>4},{edges[i+1]:>5}) carry {tot[i]:+9.0f} (gated {totg[i]:+8.0f}) time {tim[i]/tim.sum():.3f} folds {" ".join(f"{x:+7.0f}" for x in pf[:, i])}')
