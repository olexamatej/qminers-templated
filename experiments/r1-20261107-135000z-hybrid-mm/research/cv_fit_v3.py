"""v3 (28 features incl. next-level order counts; argv[4] = observe_l2n.py output). Leave-one-fold-out fits of the 25-feature 1 s forecast on the full public tape (5 x 40 min folds).

    .venv/bin/python .../cv_fit.py logs/hmm/tape_full.npz OUT_DIR [HORIZON_US]
Writes OUT_DIR/coef_cv_f{k}.json (fit excluding fold k +- 60 s purge) and coef_all.json.
"""
import json, sys
import numpy as np

TAPE, OUT = sys.argv[1], sys.argv[2]
H = int(sys.argv[3]) if len(sys.argv) > 3 else 1_000_000
z = np.load(TAPE); d = z['data']; cols = list(z['columns'])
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
def back(W):
    j = np.searchsorted(ts, ts - W, side='right') - 1; return np.maximum(j, 0)
def win(cs, W): return cs - cs[back(W)]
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
feats = ['qi', 'qi3', 'qi_sp2', 'qi2', 'f100', 'f1s', 'f10s', 'dm1', 'dm10', 'dm60', 'half',
         'qid', 'ni', 'f300', 'f3s', 'v1s', 'tsl', 'lastdir', 'lastdir_tsl', 'qi_f1s', 'sp2',
         'lbq', 'laq', 'dm100', 'dm300']
L2N = np.load(sys.argv[4])[ok].astype(float)
nb2, nb3, na2, na3 = L2N.T
F['ni2'] = (nb2 - na2) / (nb2 + na2 + 1); F['ni3'] = (nb3 - na3) / (nb3 + na3 + 1)
F['ni12'] = (nb + nb2 - na - na2) / (nb + nb2 + na + na2 + 1)
feats = feats + ['ni2', 'ni3', 'ni12']
X = np.column_stack([np.ones(len(ts))] + [F[k] for k in feats])
b0 = np.searchsorted(ts, ts + 5000, side='right') - 1
end_idx = np.searchsorted(ts, ts + 5000 + H, side='right') - 1
y = mid[end_idx] - mid[b0]
valid = ts + 5000 + H <= ts[-1]
FOLD = 2_400_000_000; PURGE = 60_000_000

def fit(mask):
    yd = y - y[mask].mean()
    beta = np.linalg.lstsq(X[mask], yd[mask], rcond=None)[0]
    return beta

summary = {}
for k in range(5):
    lo, hi = k * FOLD, (k + 1) * FOLD
    tr = valid & ((ts + 5000 + H < lo - PURGE) | (ts >= hi + PURGE))
    te = valid & (ts >= lo) & (ts < hi)
    beta = fit(tr)
    p = X @ beta
    r2 = 1 - ((y[te] - y[te].mean() - p[te]) ** 2).mean() / y[te].var()
    summary[k] = round(float(r2), 4)
    json.dump({'feats': feats, 'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]],
               'excluded_fold': k, 'purge_us': PURGE, 'horizon_us': H, 'oos_r2': float(r2),
               'pred_std': float(p[tr].std())}, open(f'{OUT}/v3_coef_cv_f{k}.json', 'w'), indent=1)
beta = fit(valid)
p = X @ beta
json.dump({'feats': feats, 'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]],
           'fit': 'all public events', 'horizon_us': H, 'pred_std': float(p[valid].std())},
          open(f'{OUT}/v3_coef_all.json', 'w'), indent=1)
# HB1's fixed coefficients scored per fold, for comparison
hb1 = json.load(open('experiments/r1-20261107-135000z-hybrid-mm/research/coef_v2_fit0-4740s.json'))
bh = np.array([hb1['intercept']] + hb1['coef'] + [0.0, 0.0, 0.0])
ph = X @ bh
hb = {}
for k in range(5):
    te = valid & (ts >= k * FOLD) & (ts < (k + 1) * FOLD)
    hb[k] = round(float(1 - ((y[te] - y[te].mean() - ph[te]) ** 2).mean() / y[te].var()), 4)
print('LOFO OOS R2 per fold', summary)
print('HB1 fixed-coef R2 per fold', hb, '(folds 0-1 partly in its fit window)')
print('all-data coef', np.round(beta[1:], 4))
