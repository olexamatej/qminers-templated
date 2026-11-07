"""Offline: does a dedicated 'touch is about to move away' model rank events better than HB3's fair shift?

Labels (decided at t, measured from landing t+5ms): bid_drop = bid(t+5ms+H) < bid(t+5ms); ask_rise = ask(...) > ask(...).
Linear-probability fits on the v3 28 features, LOFO by 40-min fold; AUC on spread-1 events of the held-out fold,
compared with HB3's own step-back signal (tilt + 0.4 pred + 0.4 pred^3, sign-flipped per side).
Writes research/cv/trans_{bid,ask}_h{H}_f{k}.json and _all.json.
"""
import json, sys
import numpy as np
from sklearn.metrics import roc_auc_score
R = 'experiments/r1-20261107-135000z-hybrid-mm/research/'
src = open(R + 'cv_fit_v3.py').read().split("b0 = np.searchsorted")[0]
sys.argv = ['x', 'logs/hmm/tape_full.npz', '/tmp', '1000000', 'logs/hmm/tape_l2n.npy']
exec(src)
bid, ask = c['bid'], c['ask']
land = np.searchsorted(ts, ts + 5000, side='left') - 1
FOLD = 2_400_000_000; PURGE = 60_000_000
v3 = [json.load(open(R + f'cv/v3_coef_cv_f{k}.json')) for k in range(5)]
adj = np.where(sp == 1, 0.096 * qi + 0.296 * qi ** 3, 0.521 * qi - 0.222 * qi ** 3)
for H in (100_000, 250_000, 500_000):
    end = np.searchsorted(ts, ts + 5000 + H, side='right') - 1
    valid = ts + 5000 + H <= ts[-1]
    labs = {'bid': (bid[end] < bid[land]).astype(float), 'ask': (ask[end] > ask[land]).astype(float)}
    for side, y in labs.items():
        aucs, auc_old, base = [], [], []
        for k in range(5):
            lo, hi = k * FOLD, (k + 1) * FOLD
            tr = valid & ((ts + 5000 + H < lo - PURGE) | (ts >= hi + PURGE))
            te = valid & (ts >= lo) & (ts < hi) & (sp == 1)
            beta = np.linalg.lstsq(X[tr], y[tr], rcond=None)[0]
            p = X[te] @ beta
            aucs.append(roc_auc_score(y[te], p))
            pr = X[te] @ np.array([v3[k]['intercept']] + v3[k]['coef'])
            sig = adj[te] + 0.4 * pr + 0.4 * pr ** 3
            auc_old.append(roc_auc_score(y[te], -sig if side == 'bid' else sig))
            base.append(y[te].mean())
            json.dump({'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]], 'side': side, 'H': H,
                       'excluded_fold': k}, open(R + f'cv/trans_{side}_h{H//1000}_f{k}.json', 'w'))
        beta = np.linalg.lstsq(X[valid], y[valid], rcond=None)[0]
        json.dump({'intercept': float(beta[0]), 'coef': [float(b) for b in beta[1:]], 'side': side, 'H': H, 'fit': 'all'},
                  open(R + f'cv/trans_{side}_h{H//1000}_all.json', 'w'))
        print(f'H={H//1000}ms {side}: base rate {np.mean(base):.3f}  AUC dedicated {np.mean(aucs):.3f}  vs HB3 signal {np.mean(auc_old):.3f}')
