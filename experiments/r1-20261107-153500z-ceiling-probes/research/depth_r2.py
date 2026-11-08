"""Does a nonlinear model of the same causal features beat the linear 1 s forecast? LOFO R2 on 5 folds.

    .venv/bin/python .../nonlin_r2.py logs/ghost/tape_full.npz
"""
import sys
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
z = np.load(sys.argv[1]); DP = np.load(sys.argv[2]).astype(float); d = z['data']; cols = list(z['columns'])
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
DP = DP[ok]
bqk = DP[:, 0:4]; aqk = DP[:, 4:8]; nbk = DP[:, 8:12]; nak = DP[:, 12:16]
for k in range(4):
    F[f'lsd{k+1}'] = np.log1p(bqk[:, k]) - np.log1p(aqk[:, k])
    F[f'nid{k+1}'] = (nbk[:, k] - nak[:, k]) / (nbk[:, k] + nak[:, k] + 1)
    F[f'lb{k+1}'] = np.log1p(bqk[:, k]); F[f'la{k+1}'] = np.log1p(aqk[:, k])
# peak center (argmax size over L1-L3 on each side) relative to mid, in ticks
pb = np.argmax(bqk[:, :3], axis=1); pa = np.argmax(aqk[:, :3], axis=1)
F['peakc'] = (pb - pa) * 0.5            # bid peak deeper -> centre lower; ask peak deeper -> centre higher
F['peakc_sp'] = F['peakc'] * (sp == 1)
off = np.arange(4) + 0.5
F['com'] = ((aqk * off).sum(1) - (bqk * off).sum(1)) / (bqk.sum(1) + aqk.sum(1) + 1)
F['com3'] = ((aqk[:, :3] * off[:3]).sum(1) - (bqk[:, :3] * off[:3]).sum(1)) / (bqk[:, :3].sum(1) + aqk[:, :3].sum(1) + 1)
F['l2gt1'] = (bqk[:, 1] > bqk[:, 0]) * 1.0 - (aqk[:, 1] > aqk[:, 0]) * 1.0
F['thin'] = np.log1p(bqk[:, 2] + bqk[:, 3]) - np.log1p(aqk[:, 2] + aqk[:, 3])
dep = [f'lsd{k}' for k in range(1, 5)] + [f'nid{k}' for k in range(1, 5)] + ['peakc', 'peakc_sp', 'com', 'com3', 'l2gt1', 'thin']
dep2 = dep + [f'lb{k}' for k in range(1, 5)] + [f'la{k}' for k in range(1, 5)]
b0 = np.searchsorted(ts, ts + 5000, side='right') - 1
e1 = np.searchsorted(ts, ts + 1_005_000, side='right') - 1
y = mid[e1] - mid[b0]
valid = ts + 1_005_000 <= ts[-1]
FOLD = 2_400_000_000; PURGE = 60_000_000
idx = np.arange(0, len(ts), 3); idx = idx[valid[idx]]
def r2(yt, p): return 1 - ((yt - yt.mean() - (p - p.mean())) ** 2).mean() / yt.var()
for name, fs in (('base', base), ('base+new', base + new), ('base+new+depth', base + new + dep),
                 ('base+new+depth+levels', base + new + dep2)):
    X = np.column_stack([np.ones(len(ts))] + [F[k] for k in fs])
    out = []
    for k in range(5):
        lo, hi = k * FOLD, (k + 1) * FOLD
        te = idx[(ts[idx] >= lo) & (ts[idx] < hi)]
        tr = idx[(ts[idx] < lo - PURGE) | (ts[idx] >= hi + PURGE)]
        beta = np.linalg.lstsq(X[tr], y[tr], rcond=None)[0]
        out.append(r2(y[te], X[te] @ beta))
    print(f'{name:<24}', np.round(out, 4), round(float(np.mean(out)), 4), flush=True)
    if name == 'base+new+depth':
        for f_, b_ in zip(fs, beta[1:]):
            if f_ in dep: print('   ', f_, round(float(b_), 4))
