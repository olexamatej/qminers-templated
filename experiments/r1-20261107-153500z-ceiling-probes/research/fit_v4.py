"""v4 forecast fit: v3 (28 features) + 18 size-split signed-flow features; leave-one-fold-out + all-data coefficients.

    .venv/bin/python .../nonlin_r2.py logs/ghost/tape_full.npz
"""
import sys
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
z = np.load(sys.argv[1]); DP = np.load(sys.argv[2]); d = z['data']; cols = list(z['columns'])
c = {k: d[:, i].astype(float) for i, k in enumerate(cols)}
ok = (c['bid'] > 0) & (c['ask'] > 0)
for k in c: c[k] = c[k][ok]
ts = c['ts']; mid = (c['bid'] + c['ask']) / 2; sp = c['ask'] - c['bid']
bq, aq, nb, na = c['bq'], c['aq'], c['nb'], c['na']
qi = (bq - aq) / (bq + aq)
qi2 = (c['bq2'] - c['aq2']) / (c['bq2'] + c['aq2'] + 1)
qid = (bq + c['bq2'] - aq - c['aq2']) / (bq + c['bq2'] + aq + c['aq2'])
ni = (nb - na) / (nb + na)
cf = np.cumsum(c['bv'] - c['sv']); cv = np.cumsum(c['bv'] + c['sv'])
cb = np.cumsum(c['bv']); cs = np.cumsum(c['sv'])
def back(W):
    j = np.searchsorted(ts, ts - W, side='right') - 1; return np.maximum(j, 0)
def win(cs_, W): return cs_ - cs_[back(W)]
def lagmid(W): return mid - mid[back(W)]
chg = np.r_[True, np.diff(mid) != 0]
last = np.maximum.accumulate(np.where(chg, np.arange(len(ts)), 0))
tsl = np.log1p((ts - ts[last]) / 1000.0)
dmv = np.r_[0, np.diff(mid)]; lastdir = np.sign(dmv[last])
f1s = np.tanh(win(cf, 1_000_000) / 1000)
F = dict(qi=qi, qi3=qi ** 3, qi_sp2=qi * (sp > 1), qi2=qi2, f100=np.tanh(win(cf, 100_000) / 300), f1s=f1s,
         f10s=np.tanh(win(cf, 10_000_000) / 3000), dm1=lagmid(1_000_000), dm10=lagmid(10_000_000),
         dm60=lagmid(60_000_000), half=(sp % 2 == 1) * np.sign(qi), qid=qid, ni=ni,
         f300=np.tanh(win(cf, 300_000) / 500), f3s=np.tanh(win(cf, 3_000_000) / 2000),
         v1s=np.log1p(win(cv, 1_000_000)), tsl=tsl, lastdir=lastdir, lastdir_tsl=lastdir / (1 + tsl),
         qi_f1s=qi * f1s, sp2=(sp > 1) * 1.0, lbq=np.log1p(bq), laq=np.log1p(aq),
         dm100=lagmid(100_000), dm300=lagmid(300_000))
base = list(F)
# candidate new causal features: depletion pressure = queue size relative to recent one-sided flow
bf1 = win(cb, 1_000_000); sf1 = win(cs, 1_000_000)
F['dep_a'] = np.log1p(aq) - np.log1p(bf1); F['dep_b'] = np.log1p(bq) - np.log1p(sf1)
F['dep'] = F['dep_b'] - F['dep_a']
F['ea'] = np.exp(-aq / 150.0) - np.exp(-bq / 150.0)
F['avgsz'] = np.log1p(bq / nb) - np.log1p(aq / na)
F['ni_qi'] = ni * qi
F['ni3'] = ni ** 3
new = ['dep_a', 'dep_b', 'dep', 'ea', 'avgsz', 'ni_qi', 'ni3']
b0 = np.searchsorted(ts, ts + 5000, side='right') - 1
e1 = np.searchsorted(ts, ts + 1_005_000, side='right') - 1
y = mid[e1] - mid[b0]
DP = DP[ok].astype(float)
nb2, nb3, na2, na3 = DP[:, 9], DP[:, 10], DP[:, 13], DP[:, 14]
F['ni2'] = (nb2 - na2) / (nb2 + na2 + 1); F['ni3'] = (nb3 - na3) / (nb3 + na3 + 1)
F['ni12'] = (nb + nb2 - na - na2) / (nb + nb2 + na + na2 + 1)
bvr, svr = c['bv'], c['sv']
sz = []
for nm, lo, hi in (('s', 0, 60), ('m', 60, 300), ('l', 300, 1e12)):
    sb = np.where((bvr >= lo) & (bvr < hi), bvr, 0); ss = np.where((svr >= lo) & (svr < hi), svr, 0)
    cs_ = np.cumsum(sb - ss)
    cnt = np.cumsum(((bvr >= lo) & (bvr < hi) & (bvr > 0)) * 1.0 - ((svr >= lo) & (svr < hi) & (svr > 0)) * 1.0)
    for W, sc in ((100_000, 300), (1_000_000, 1000), (10_000_000, 3000)):
        F[f'f{nm}{W // 1000}'] = np.tanh(win(cs_, W) / sc); sz.append(f'f{nm}{W // 1000}')
        F[f'n{nm}{W // 1000}'] = win(cnt, W); sz.append(f'n{nm}{W // 1000}')
feats = base + ['ni2', 'ni3', 'ni12'] + sz
OUT = sys.argv[3]
H = 1_000_000
X = np.column_stack([np.ones(len(ts))] + [F[k] for k in feats])
b0 = np.searchsorted(ts, ts + 5000, side='right') - 1
end_idx = np.searchsorted(ts, ts + 5000 + H, side='right') - 1
y = mid[end_idx] - mid[b0]
valid = ts + 5000 + H <= ts[-1]
FOLD = 2_400_000_000; PURGE = 60_000_000
import json
def fit(mask):
    yd = y - y[mask].mean()
    Xm = X[mask]
    return np.linalg.solve(Xm.T @ Xm, Xm.T @ yd[mask])
summary = {}
for k in range(5):
    lo, hi = k * FOLD, (k + 1) * FOLD
    tr = valid & ((ts + 5000 + H < lo - PURGE) | (ts >= hi + PURGE))
    te = valid & (ts >= lo) & (ts < hi)
    beta = fit(tr); p = X @ beta
    r2 = 1 - ((y[te] - y[te].mean() - p[te]) ** 2).mean() / y[te].var()
    summary[k] = round(float(r2), 4)
    json.dump({'feats': feats, 'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]], 'excluded_fold': k,
               'purge_us': PURGE, 'horizon_us': H, 'oos_r2': float(r2), 'pred_std': float(p[tr].std())},
              open(f'{OUT}/v4_coef_cv_f{k}.json', 'w'), indent=1)
beta = fit(valid); p = X @ beta
json.dump({'feats': feats, 'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]], 'fit': 'all public events',
           'horizon_us': H, 'pred_std': float(p[valid].std())}, open(f'{OUT}/v4_coef_all.json', 'w'), indent=1)
print('v4 LOFO OOS R2 per fold', summary, 'mean', round(float(np.mean(list(summary.values()))), 4))
v3 = [json.load(open(f'experiments/r1-20261107-135000z-hybrid-mm/research/cv/v3_coef_cv_f{k}.json'))['oos_r2'] for k in range(5)]
print('v3 LOFO OOS R2 per fold', [round(v, 4) for v in v3], 'mean', round(float(np.mean(v3)), 4))
