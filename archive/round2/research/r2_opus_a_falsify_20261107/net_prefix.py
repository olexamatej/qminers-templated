"""Causal prefix [67,1350000041) time-weighted quantiles of |net 10 s mid move| and per-fold duty of trend/chop flags."""
import json, sys
import numpy as np
z = np.load(sys.argv[1]); t = z['t']; m = (z['b1'] + z['a1']) / 2
cum = np.r_[0, np.cumsum(np.abs(np.diff(m)))]; j = np.maximum(np.searchsorted(t, t - 10_000_000, side='right') - 1, 0)
vol = cum - cum[j]; net = np.abs(m - m[j]); dt = np.diff(np.r_[t, 3600000000])
s = (t >= 67) & (t < 1350000041); w = dt[s] / dt[s].sum(); o = np.argsort(net[s]); cw = np.cumsum(w[o])
q = {p: float(net[s][o][np.searchsorted(cw, p)]) for p in (0.5, 0.67, 0.8, 0.9)}
# threshold with prefix duty equal to vol flag prefix duty
vduty = float(w[vol[s] > 21 + 1e-9].sum()); X = float(net[s][o][np.searchsorted(cw, 1 - vduty)])
F = [(1350000041, 1800000032), (1800000032, 2250000024), (2250000024, 2700000016), (2700000016, 3150000008), (3150000008, 3600000000)]
duty = {}
for k, (lo, hi) in enumerate(F, 1):
    f = (t >= lo) & (t < hi); ww = dt[f] / dt[f].sum()
    duty[k] = dict(vol=float(ww[vol[f] > 21 + 1e-9].sum()), trend=float(ww[net[f] > X + 1e-9].sum()),
                   chop=float(ww[(vol[f] > 21 + 1e-9) & (net[f] <= X + 1e-9)].sum()), overlap=float(ww[(vol[f] > 21 + 1e-9) & (net[f] > X + 1e-9)].sum()))
print(json.dumps(dict(prefix_abs_net_quantiles=q, prefix_vol_duty=vduty, X_prefix_duty_matched=X, fold_duty=duty), indent=1))
