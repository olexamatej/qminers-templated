"""Fit the 25-feature linear 1 s forecast on train [0, END_S) (target de-meaned); print strategy COEF.

    .venv/bin/python .../fit_v2.py END_S OUT.json [HORIZON_US]
"""
import json, sys
import numpy as np
END = float(sys.argv[1]) * 1e6
OUT = sys.argv[2]
H = int(sys.argv[3]) if len(sys.argv) > 3 else 1_000_000
src = open(__file__.replace('fit_v2.py', 'features2.py')).read().split("b0=np.searchsorted")[0]
exec(src)
b0 = np.searchsorted(ts, ts + 5000, side='right') - 1
y = mid[np.searchsorted(ts, ts + 5000 + H, side='right') - 1] - mid[b0]
feats = ['qi', 'qi3', 'qi_sp2', 'qi2', 'f100', 'f1s', 'f10s', 'dm1', 'dm10', 'dm60', 'half',
         'qid', 'ni', 'f300', 'f3s', 'v1s', 'tsl', 'lastdir', 'lastdir_tsl', 'qi_f1s', 'sp2',
         'lbq', 'laq', 'dm100', 'dm300']
allf = dict(base); allf.update(extra)
X = np.column_stack([np.ones(len(ts))] + [allf[k] for k in feats])
# purge: the label must end before END
tr = ts + 5000 + H < END
yd = y - y[tr].mean()
beta = np.linalg.lstsq(X[tr], yd[tr], rcond=None)[0]
p = X @ beta
res = {'feats': feats, 'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]], 'fit_end_us': END,
       'horizon_us': H, 'train_r2': float(1 - ((yd[tr] - p[tr]) ** 2).mean() / yd[tr].var()),
       'pred_std': float(p[tr].std())}
te = ts >= END + 60e6
if te.any():
    res['holdout_r2'] = float(1 - ((y[te] - y[te].mean() - p[te]) ** 2).mean() / y[te].var())
json.dump(res, open(OUT, 'w'), indent=1)
print({k: v for k, v in res.items() if k not in ('coef', 'feats')})
print('COEF = (' + ', '.join(f'{b:.4f}' for b in beta[1:]) + ')')
print(f'INTERCEPT = {beta[0]:.4f}')
