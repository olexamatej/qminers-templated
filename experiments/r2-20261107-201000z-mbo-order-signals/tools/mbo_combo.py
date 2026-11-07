"""Offline multivariate check: incremental value of MBO features over the HB5 forecast (exploration window only).

usage: uv run python tools/mbo_combo.py
"""
import numpy as np
from mbo_analyze import NAMES

d = np.load('experiments/r2-20261107-201000z-mbo-order-signals/sweep/mbo_features.npz')
a = d['rows']
ts, mid, pred = a[:, 0], a[:, 1], a[:, 2]
n = len(a)
j = 0
fwd = np.full(n, np.nan)
for i in range(n):
    if j < i:
        j = i
    while j < n and ts[j] < ts[i] + 1_000_000:
        j += 1
    if j < n:
        fwd[i] = mid[j] - mid[i]
ok = ~np.isnan(fwd)
f = fwd[ok]
p = pred[ok]

# Use only the last 900 s of the window (first 450 s = warmup for the 60 s terms in pred)
sel = np.zeros(n, bool)
sel[ok & (ts >= 450_000_000)] = True
f = fwd[sel]
p = pred[sel]
slope = float(np.polyfit(p, f, 1)[0])
resid = f - slope * p
print(f'n={sel.sum()} corr(pred,fwd)={np.corrcoef(p, f)[0, 1]:.4f} slope={slope:.3f}')

# Candidate feature combos, demeaned + standardized online-style (offline: window mean)
def col(name):
    k = NAMES.index(name)
    x = a[sel, k]
    return x

def z(x, demean=True):
    x = x - x.mean() if demean else x
    s = x.std()
    return x / (s if s > 0 else 1)

def tanhz(x, k):
    x = np.tanh(x - np.median(x)) if False else np.tanh((x - x.mean()) / k)
    return x / x.std()

combos = {
    'ageBmS': -z(col('ageBmS')),
    'ageS': z(col('ageS')),
    'tS1': z(col('tS1') - col('tS1').mean() - (col('tB1') - col('tB1').mean()) * 0),
    'tBmS1': -z(col('tBmS1')),
    'aS5': z(col('aS5')),
    'aBmS5': -z(col('aBmS5')),
    'cBmS5': -z(col('cBmS5')),
    'lgShS': z(col('lgShS')),
    'na': z(col('na')),
    'nbmna': z(col('nb') - col('na')),
    'dqBmS': -z(col('dqBmS')),
    'dqBmS25': z(col('dqBmS25')),
    'tanh_tBmS1_200': np.tanh((col('tBmS1') - col('tBmS1').mean()) / 200) / np.tanh((col('tBmS1') - col('tBmS1').mean()) / 200).std(),
    'tanh_ageBmS_.1': np.tanh((col('ageBmS')) / 0.1) / np.tanh(col('ageBmS') / 0.1).std(),
    'sign_tBmS1': np.sign(col('tBmS1')) / np.sign(col('tBmS1')).std(),
    'sum_tS1_na': z(col('tS1')) + z(col('na')),
}
print(f'{"combo":18s} {"corr_resid":>10s}')
for k, x in combos.items():
    print(f'{k:18s} {np.corrcoef(x, resid)[0, 1]:10.4f}')

# joint ridge on standardized set
feats = {}
feats['ageBmS'] = -z(col('ageBmS'))
feats['tS1'] = z(col('tS1'))
feats['aS5'] = z(col('aS5'))
feats['lgShS'] = z(col('lgShS'))
feats['na'] = z(col('na'))
feats['dqBmS25'] = z(col('dqBmS25'))
feats['cBmS5'] = -z(col('cBmS5'))
feats['ageB'] = z(col('ageB'))
feats['tB1'] = z(col('tB1'))
X = np.column_stack([np.ones(sel.sum()), p] + [feats[k] for k in feats])
beta, *_ = np.linalg.lstsq(X, f, rcond=None)
r2 = 1 - ((f - X @ beta) ** 2).sum() / ((f - f.mean()) ** 2).sum()
X1 = np.column_stack([np.ones(sel.sum()), p])
beta1, *_ = np.linalg.lstsq(X1, f, rcond=None)
r2_1 = 1 - ((f - X1 @ beta1) ** 2).sum() / ((f - f.mean()) ** 2).sum()
print(f'R2 pred only={r2_1:.5f}  R2 with MBO={r2:.5f}  gain={1000 * (r2 - r2_1):.3f} per-mille')
for name, b in zip(['const', 'pred'] + list(feats), beta):
    print(f'  {name:10s} {b: .4f}')
combos.update(feats)

# time-split stability of the best singles: corr in 3 equal chunks
print('stability (3 chunks of ~300s):')
chunk = sel.sum() // 3
for name in ['ageBmS', 'tS1', 'aS5', 'lgShS', 'na', 'tBmS1']:
    x = combos.get(name) if name in combos else z(col(name))
    cs = [np.corrcoef(x[i * chunk:(i + 1) * chunk], resid[i * chunk:(i + 1) * chunk])[0, 1]
          for i in range(3)]
    print(f'  {name:8s}', ' '.join(f'{c: .3f}' for c in cs))
