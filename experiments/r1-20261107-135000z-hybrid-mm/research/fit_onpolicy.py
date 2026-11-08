"""LOFO refit of the 1 s forecast on on-policy features (recorded by record_onpolicy.py).

Labels: 'land' = mid(t+5ms+1s) - mid(t+5ms); 'now' = mid(t+5ms+1s) - mid(t) (adds the latency move).
'Landing' mid = last mid strictly before t+5ms (our activation precedes market rows at that time).
"""
import json, sys
import numpy as np
R = 'experiments/r1-20261107-135000z-hybrid-mm/research/'
D = [np.load(f'logs/hmm/onpol_f{k}.npz') for k in range(5)]
H = 1_000_000

def labels(d):
    ts, mid, idx = d['ts'], d['mid'], d['idx']
    t = ts[idx]
    land = np.searchsorted(ts, t + 5000, side='left') - 1
    end = np.searchsorted(ts, t + 5000 + H, side='right') - 1
    ok = (t + 5000 + H) <= ts[-1]
    return {'land': mid[end] - mid[land], 'now': mid[end] - mid[idx]}, ok

L = [labels(d) for d in D]
X = [np.column_stack([np.ones(len(d['idx'])), d['x']]) for d in D]
nt = [json.load(open(R + f'cv/coef_cv_f{k}.json')) for k in range(5)]
for lab in ('land', 'now'):
    r2_new, r2_old = [], []
    for k in range(5):
        tr = [j for j in range(5) if j != k]
        Xt = np.vstack([X[j][L[j][1]] for j in tr]); yt = np.concatenate([L[j][0][lab][L[j][1]] for j in tr])
        beta = np.linalg.lstsq(Xt, yt - yt.mean(), rcond=None)[0]
        Xe = X[k][L[k][1]]; ye = L[k][0][lab][L[k][1]]
        pe = Xe @ beta
        r2_new.append(1 - ((ye - ye.mean() - pe) ** 2).mean() / ye.var())
        bo = np.array([nt[k]['intercept']] + nt[k]['coef'])
        po = Xe @ bo
        r2_old.append(1 - ((ye - ye.mean() - po) ** 2).mean() / ye.var())
        json.dump({'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]], 'label': lab, 'excluded_fold': k,
                   'pred_std': float((Xt @ beta).std())}, open(R + f'cv/onpol_{lab}_f{k}.json', 'w'))
    Xa = np.vstack([X[j][L[j][1]] for j in range(5)]); ya = np.concatenate([L[j][0][lab][L[j][1]] for j in range(5)])
    beta = np.linalg.lstsq(Xa, ya - ya.mean(), rcond=None)[0]
    json.dump({'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]], 'label': lab, 'fit': 'all on-policy',
               'pred_std': float((Xa @ beta).std())}, open(R + f'cv/onpol_{lab}_all.json', 'w'))
    print(lab, 'on-policy OOS R2 new fit', np.round(r2_new, 4), '| no-trade fit on same data', np.round(r2_old, 4),
          '| pred std', round(float((Xa @ beta).std()), 3))
    print('   coef', np.round(beta[1:], 3))
