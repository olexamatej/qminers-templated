"""Shared research data for decision-targeted models (cached in logs/hdecision/dec_cache.npz).

load() returns a dict of aligned per-callback arrays (rows with both sides present):
ts, bid, ask, mid, sp, fold (0..4), X (28 v3 features, order BASE), pred (LOFO v3 forecast from
the parent's per-fold coefficients), y1 (1 s mid label), F (extra candidate features from
hybrid-ladder's feat_search.build), and the counterfactual fill delays of cf_label.py.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

MAIN = Path(os.environ.get('QMINERS_MAIN', '/Users/Matyas.Krejza/Documents/hackathons/qminers-templated'))
sys.path.insert(0, str(MAIN / 'experiments' / 'r1-20261107-153700z-hybrid-ladder' / 'research'))
from feat_search import BASE, build  # noqa: E402

LOGS = MAIN / 'logs' / 'hdecision'
PARENT_CV = MAIN / 'experiments' / 'r1-20261107-135000z-hybrid-mm' / 'research' / 'cv'
FOLD = 2_400_000_000
PURGE = 60_000_000
EXTRA = ('dep', 'lnb', 'ni3c', 'ageimb', 'frontimb', 'maximb', 'q3imb', 'n100', 'n1s', 'lage', 'dep_b', 'dep_a',
         'lage_b', 'lage_a')


def load():
    cache = LOGS / 'dec_cache.npz'
    if cache.exists():
        z = np.load(cache)
        d = {k: z[k] for k in z.files if not k.startswith('F_')}
        d['F'] = {k[2:]: z[k] for k in z.files if k.startswith('F_')}
        return d
    rich = np.load(MAIN / 'logs' / 'hladder' / 'tape_rich.npz')
    cols = list(rich['columns'])
    raw = rich['data']
    ok = (raw[:, cols.index('bid')] > 0) & (raw[:, cols.index('ask')] > 0)
    ts, y1, valid, F = build(MAIN / 'logs' / 'hladder' / 'tape_rich.npz')
    cf = np.load(LOGS / 'cf.npz')
    assert (cf['ts'][ok] == ts).all()
    X = np.column_stack([F[k] for k in BASE])
    fold = np.minimum(ts // FOLD, 4)
    pred = np.zeros(len(ts))
    for k in range(5):
        fit = json.loads((PARENT_CV / f'v3_coef_cv_f{k}.json').read_text())
        m = fold == k
        pred[m] = fit['intercept'] + X[m] @ np.array(fit['coef'])
    bid, ask = cf['bid'][ok].astype(float), cf['ask'][ok].astype(float)
    d = dict(ts=ts, bid=bid, ask=ask, mid=(bid + ask) / 2, sp=ask - bid, fold=fold, X=X, pred=pred, y1=y1,
             valid=valid, **{k: cf[k][ok] for k in cf.files if k.startswith('delay_')})
    np.savez(cache, **d, **{f'F_{k}': F[k] for k in EXTRA})
    d['F'] = {k: F[k] for k in EXTRA}
    return d


def lofo_masks(ts, horizon_us):
    """(train, test) boolean masks per fold with the parent's purge rule."""
    for k in range(5):
        lo, hi = k * FOLD, (k + 1) * FOLD
        yield k, (ts + 5000 + horizon_us < lo - PURGE) | (ts >= hi + PURGE), (ts >= lo) & (ts < hi)
