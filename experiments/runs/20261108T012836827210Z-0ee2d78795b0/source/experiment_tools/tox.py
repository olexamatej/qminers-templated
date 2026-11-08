"""D1 market-only, side-oriented one-second maker toxicity ridge."""
import numpy as np
from scipy.stats import spearmanr
from .hb25 import save

FEATURES = ('pv10', 'am10', 'sm10', 'ltc', 'fimb', 'spr', 'lq', 's2')


def build(market_rows, train_end_us):
    d = np.asarray(market_rows)
    d = d[d[:, 0] < train_end_us]
    ts = d[:, 0]
    mid = (d[:, 1] + d[:, 2]) * .5
    back10 = np.maximum(np.searchsorted(ts, ts - 10_000_000, side='right') - 1, 0)
    back1 = np.searchsorted(ts, ts - 1_000_000, side='right')
    path = np.r_[0., np.cumsum(np.abs(np.diff(mid)))]
    change = np.r_[True, np.diff(mid) != 0]
    last = np.maximum.accumulate(np.where(change, np.arange(len(ts)), 0))
    flow = np.vstack((np.zeros(2), np.cumsum(d[:, 9:11], axis=0)))
    flow = flow[1:] - flow[back1]
    delta = mid - mid[back10]
    eligible = np.flatnonzero((ts[1:] + 1_000_000 < train_end_us) &
                             (ts[:-1] - 10_000_000 >= 67)) + 1
    # Callback-major order; ask maker before bid maker when both traded.
    k = np.repeat(eligible, 2)
    side = np.tile(np.array([1, -1]), len(eligible))
    vol = d[k, np.where(side == 1, 9, 10)]
    keep = vol > 0
    k, side, vol = k[keep], side[keep], vol[keep]
    j = k - 1
    future = mid[np.searchsorted(ts, ts[k] + 1_000_000, side='right') - 1]
    quote = d[j, np.where(side == 1, 2, 1)]
    y = np.clip(side * (future - quote), -5, 5)
    x = np.column_stack((path[j] - path[back10[j]], np.abs(delta[j]), side * delta[j],
                         np.log1p((ts[j] - ts[last[j]]) / 1e6),
                         side * (flow[j, 0] - flow[j, 1]) / (flow[j].sum(axis=1) + 1),
                         np.minimum(d[j, 2] - d[j, 1], 5),
                         np.log1p(d[j, np.where(side == 1, 4, 3)]),
                         (d[j, 2] - d[j, 1] >= 2).astype(float)))
    return x, y, np.minimum(vol, 200).astype(float), ts[k]


def fit(fold, cache, target):
    if len(fold.training) != 1 or fold.training[0][0] not in (0, 67):
        raise ValueError('TOX v1 requires an expanding R2 prefix starting at 67 us')
    x, y, w, t = build(np.load(cache / 'market.npy', mmap_mode='r'), fold.training[0][1])
    if not len(y):
        raise ValueError('TOX training prefix has no eligible events')
    mu = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x - mu)**2, axis=0, weights=w))
    sd[sd == 0] = 1
    z = (x - mu) / sd
    intercept = float(np.average(y, weights=w))
    coef = np.linalg.solve(z.T @ (w[:, None] * z) + np.eye(len(FEATURES)), z.T @ (w * (y - intercept)))
    pred = intercept + z @ coef
    p_vol = float(np.average(x[:, 0] > 21, weights=w))
    order = np.argsort(pred, kind='stable')
    idx = min(np.searchsorted(np.cumsum(w[order]), (1 - p_vol) * w.sum()), len(y)-1)
    tau = float(pred[order[idx]])
    denom = np.sum(w * (y - intercept)**2)
    result = dict(coef=coef.tolist(), intercept=intercept, mu=mu.tolist(), sd=sd.tolist(), tau=tau,
                  p_vol=p_vol, n_events=len(y), standardized_coefs=coef.tolist(),
                  weighted_r2=float(1 - np.sum(w * (y-pred)**2) / denom) if denom else 0.,
                  rank_corr=float(spearmanr(y, pred).statistic), feature_order=list(FEATURES))
    save(target / 'tox_fit.json', result)
    return result


FEATURES_V2 = FEATURES + ('sqi', 'nqd', 'sqi_nqd', 'ljmp', 'ldep', 'dlq')


def build_v2(market_rows, train_end_us):
    x, y, w, events = build(market_rows, train_end_us)
    d = np.asarray(market_rows)
    d = d[d[:, 0] < train_end_us]
    ts = d[:, 0]
    mid = (d[:, 1] + d[:, 2]) * .5
    eligible = np.flatnonzero((ts[1:] + 1_000_000 < train_end_us) &
                             (ts[:-1] - 10_000_000 >= 67)) + 1
    k = np.repeat(eligible, 2)
    side = np.tile(np.array([1, -1]), len(eligible))
    keep = d[k, np.where(side == 1, 9, 10)] > 0
    j, side = k[keep] - 1, side[keep]
    qi = (d[:, 3] - d[:, 4]) / (d[:, 3] + d[:, 4])
    ni = (d[:, 7] - d[:, 8]) / (d[:, 7] + d[:, 8])
    sqi = side * qi[j]
    nqd = (ni[j] * qi[j] < 0).astype(float)
    jump = np.r_[False, np.abs(np.diff(mid)) >= 5]
    last = np.maximum.accumulate(np.where(jump, np.arange(len(ts)), -1))
    age = np.where(last >= 0, (ts - ts[np.maximum(last, 0)]) / 1e6, 60.)
    back = np.searchsorted(ts, ts - 1_000_000, side='right') - 1
    col = np.where(side == 1, 4, 3)
    dlq = np.where(back[j] >= 0,
                   np.log1p(d[j, col]) - np.log1p(d[np.maximum(back[j], 0), col]), 0.)
    extra = np.column_stack((sqi, nqd, sqi*nqd, np.log1p(np.minimum(age[j], 60)),
                             np.log1p(d[j, 3:7].sum(axis=1)), dlq))
    return np.column_stack((x, extra)), y, w, events


def fit_v2(fold, cache, target):
    if len(fold.training) != 1 or fold.training[0][0] not in (0, 67):
        raise ValueError('TOX v2 requires an expanding R2 prefix starting at 67 us')
    x, y, w, t = build_v2(np.load(cache / 'market.npy', mmap_mode='r'), fold.training[0][1])
    if not len(y):
        raise ValueError('TOX training prefix has no eligible events')
    mu = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x - mu)**2, axis=0, weights=w))
    sd[sd == 0] = 1
    z = (x - mu) / sd
    intercept = float(np.average(y, weights=w))
    coef = np.linalg.solve(z.T @ (w[:, None] * z) + np.eye(len(FEATURES_V2)), z.T @ (w * (y - intercept)))
    pred = intercept + z @ coef
    p_vol = float(np.average(x[:, 0] > 21, weights=w))
    order = np.argsort(pred, kind='stable')
    idx = min(np.searchsorted(np.cumsum(w[order]), (1 - p_vol) * w.sum()), len(y)-1)
    tau = float(pred[order[idx]])
    denom = np.sum(w * (y - intercept)**2)
    result = dict(version=2, coef=coef.tolist(), intercept=intercept, mu=mu.tolist(), sd=sd.tolist(), tau=tau,
                  p_vol=p_vol, n_events=len(y), standardized_coefs=coef.tolist(),
                  weighted_r2=float(1 - np.sum(w * (y-pred)**2) / denom) if denom else 0.,
                  rank_corr=float(spearmanr(y, pred).statistic), feature_order=list(FEATURES_V2))
    save(target / 'tox_fit.json', result)
    return result
