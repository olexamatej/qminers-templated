"""Validate the D1 market-only toxicity proxy label against OUR actual passive fills (F4-F5, refit policies).

Inputs (read-only): logs/toxval/market.npy (proxy_market.py, train [0,3600 s)), lead refit fold logs
/home/dev/.t3/r2-refit-logs-20261107/{tsl0,vol21}-f{4,5}/fills.csv, and this worktree's identical replays
logs/toxval/<p>-f<k>/{fills.npy,cb.npy,trades.csv} (order ids, maker role, online market-only touch, online vsum).
Output: proxy_label_validation.json next to this file. Markouts are not realized PnL.
"""
import csv, json, sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
WT = HERE.parents[1]
LOG = WT / 'logs/toxval'
REFIT = Path('/home/dev/.t3/r2-refit-logs-20261107')
FIT_END = 2700000016          # fold 4 start: proxy fit prefix ends here
TRAIN_END = 3_600_000_000
FOLDS = {4: (2700000016, 3150000008), 5: (3150000008, 3600000000)}
H = 1_000_000
NAMES8 = ('pv10', 'am10', 'sm10', 'ltc', 'fimb', 'spr', 'lq', 's2')

# ------------------------------------------------------------------ market-only state (pure replay)
M = np.load(LOG / 'market.npy')
assert M[-1, 0] < TRAIN_END
ts = M[:, 0]; b = M[:, 1].astype(float); a = M[:, 2].astype(float)
bq = M[:, 3].astype(float); aq = M[:, 4].astype(float); bv = M[:, 9].astype(float); sv = M[:, 10].astype(float)
mid = (a + b) / 2


def series(t, bb, aa, bqq, aqq, flow_t, flow_b, flow_s):
    """Market state arrays for feature evaluation; flows given as (time, buy qty, sell qty) event lists."""
    m = (aa + bb) / 2
    cum = np.r_[0., np.cumsum(np.abs(np.diff(m)))]
    chg = np.r_[True, np.diff(m) != 0]
    last = np.maximum.accumulate(np.where(chg, np.arange(len(t)), 0))
    return dict(t=t, b=bb, a=aa, bq=bqq, aq=aqq, mid=m, cum=cum, last=last,
                ft=flow_t, cb=np.r_[0., np.cumsum(flow_b)], cs=np.r_[0., np.cumsum(flow_s)])


PURE = series(ts, b, a, bq, aq, ts, bv, sv)


def feats(S, j, s):
    """D1 features at state row j (after callback j) for maker side s (+1 ask/sell maker, -1 bid/buy maker)."""
    t = S['t']; tj = t[j]
    j10 = np.maximum(np.searchsorted(t, tj - 10_000_000, side='right') - 1, 0)
    pv10 = S['cum'][j] - S['cum'][j10]
    d10 = S['mid'][j] - S['mid'][j10]
    ltc = np.log1p((tj - t[S['last'][j]]) / 1e6)
    hi = np.searchsorted(S['ft'], tj, side='right'); lo = np.searchsorted(S['ft'], tj - 1_000_000, side='right')
    B = S['cb'][hi] - S['cb'][lo]; Sv = S['cs'][hi] - S['cs'][lo]
    spread = S['a'][j] - S['b'][j]
    lq = np.log1p(np.where(s > 0, S['aq'][j], S['bq'][j]))
    return np.column_stack([pv10, np.abs(d10), s * d10, ltc, s * (B - Sv) / (B + Sv + 1),
                            np.minimum(spread, 5), lq, (spread >= 2).astype(float)])


def mid_at(S, t):
    return S['mid'][np.searchsorted(S['t'], t, side='right') - 1]


# ------------------------------------------------------------------ proxy label events
k = np.arange(1, len(ts))
ka, kb = k[bv[k] > 0], k[sv[k] > 0]
ev_k = np.r_[ka, kb]; ev_s = np.r_[np.ones(len(ka)), -np.ones(len(kb))]
ev_j = ev_k - 1
ev_w = np.minimum(np.where(ev_s > 0, bv[ev_k], sv[ev_k]), 200)
touch_prev = np.where(ev_s > 0, a[ev_j], b[ev_j])
lab_ok = ts[ev_k] + H < TRAIN_END
ev_y_raw = np.full(len(ev_k), np.nan)
ev_y_raw[lab_ok] = ev_s[lab_ok] * (mid_at(PURE, ts[ev_k[lab_ok]] + H) - touch_prev[lab_ok])
ev_y = np.clip(ev_y_raw, -5, 5)
o = np.argsort(ts[ev_k], kind='stable')
ev_k, ev_s, ev_j, ev_w, ev_y, ev_y_raw, touch_prev, lab_ok = (x[o] for x in (ev_k, ev_s, ev_j, ev_w, ev_y, ev_y_raw, touch_prev, lab_ok))
EVX = feats(PURE, ev_j, ev_s)
EVX5 = feats(PURE, np.maximum(np.searchsorted(ts, ts[ev_k] - 5000, side='right') - 1, 0), ev_s)  # actionable state


def fit_mask(end):
    return lab_ok & (ts[ev_k] + H < end) & (ts[ev_j] - 10_000_000 >= 67)


def ridge(X, y, w, alpha=1.0):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    P = alpha * np.eye(Z.shape[1]); P[0, 0] = 0
    beta = np.linalg.solve(Z.T @ (Z * w[:, None]) + P, Z.T @ (w * y))
    return dict(mu=mu, sd=sd, beta=beta)


def predict(m, X):
    return m['beta'][0] + ((X - m['mu']) / m['sd']) @ m['beta'][1:]


def spear(x, y):
    return float(pd.Series(x).rank().corr(pd.Series(y).rank())) if len(x) > 2 else None


def wmean(v, w):
    return float(np.sum(v * w) / np.sum(w)) if np.sum(w) else None


MODELS = {'full8': list(range(8)), 'full7': list(range(7)), 'pv10': [0]}
fm = fit_mask(FIT_END)
fits = {name: ridge(EVX[fm][:, cols], ev_y[fm], ev_w[fm]) for name, cols in MODELS.items()}
out = {'fit_end_us': FIT_END, 'prefix_events': int(fm.sum()), 'prefix_weight_sum': float(ev_w[fm].sum())}
f8 = fits['full8']
out['std_coef_full8'] = dict(zip(NAMES8, f8['beta'][1:].round(4).tolist()))
out['std_coef_full7'] = dict(zip(NAMES8[:7], fits['full7']['beta'][1:].round(4).tolist()))
# ridge alpha=1 vs OLS: does alpha matter at all with raw volume weights?
ols = ridge(EVX[fm], ev_y[fm], ev_w[fm], alpha=0.0)
out['alpha1_vs_ols_max_abs_coef_diff'] = float(np.max(np.abs(ols['beta'] - f8['beta'])))
# coefficient stability across expanding prefixes (fold starts)
out['std_coef_by_prefix_end'] = {str(e): dict(zip(NAMES8, ridge(EVX[fit_mask(e)], ev_y[fit_mask(e)], ev_w[fit_mask(e)])['beta'][1:].round(4).tolist()))
                                 for e in (1350000041, 1800000032, 2250000024, FIT_END)}
# matched-activation tau
pv_prefix = EVX[fm][:, 0]
p_vol = float(np.mean(pv_prefix > 21))
pred_prefix = predict(f8, EVX[fm])
tau = float(np.quantile(pred_prefix, 1 - p_vol))
out['tau'] = {'p_vol_prefix_events': p_vol, 'tau': tau,
              'prefix_pred_quantiles': np.quantile(pred_prefix, [.01, .1, .5, .9, .99]).round(4).tolist(),
              'tox_activation_prefix_events': float(np.mean(pred_prefix > tau))}

# ------------------------------------------------------------------ proxy OOS on F4-F5 market events
oos = lab_ok & (ts[ev_j] >= FIT_END) & (ts[ev_k] + H < TRAIN_END)
gap = ts[ev_k] - ts[ev_j]
po = {}
for name, cols in MODELS.items():
    p = predict(fits[name], EVX[oos][:, cols]); p5 = predict(fits[name], EVX5[oos][:, cols])
    g = gap[oos] >= 5000
    po[name] = {'spearman_pred_vs_proxy': spear(p, ev_y[oos]), 'spearman_actionable5ms': spear(p5, ev_y[oos]),
                'spearman_gap_lt5ms': spear(p[~g], ev_y[oos][~g]), 'spearman_gap_ge5ms': spear(p[g], ev_y[oos][g])}
out['proxy_oos_f45'] = dict(events=int(oos.sum()), weighted_mean_y=wmean(ev_y[oos], ev_w[oos]), models=po)
po_pred = predict(f8, EVX[oos])
out['tau']['tox_activation_f45_events'] = float(np.mean(po_pred > tau))
out['tau']['vol21_activation_f45_events'] = float(np.mean(EVX[oos][:, 0] > 21))

# ------------------------------------------------------------------ label alignment diagnostics (prefix+F4-F5, all < 3600 s)
alg = {}
for side, kk, px_min, px_max, tp in (('ask_hit', ka, M[:, 12], M[:, 11], a), ('bid_hit', kb, M[:, 13], M[:, 14], b)):
    # for bid hits the 'first' trade is at the highest price (col 13 = max sell px), deepest at lowest (col 14)
    first, deep = px_min[kk], px_max[kk]
    prev = tp[kk - 1]
    vol = np.where(side == 'ask_hit', bv[kk], sv[kk])
    alg[side] = {'events': int(len(kk)),
                 'first_trade_at_prev_touch': float(np.mean(first == prev)),
                 'first_trade_not_at_prev_touch': float(np.mean(first != prev)),
                 'sweeps_beyond_prev_touch': float(np.mean(deep != prev)),
                 'volume_share_events_sweeping': float(vol[deep != prev].sum() / vol.sum())}
gk = ts[k] - ts[k - 1]
evg = gap[lab_ok]
alg['gap_label_events'] = {'share_eq0us': float(np.mean(evg == 0)), 'share_lt5ms': float(np.mean(evg < 5000)),
                           'weight_share_lt5ms': float(ev_w[lab_ok][evg < 5000].sum() / ev_w[lab_ok].sum()),
                           'median_us': float(np.median(evg))}
alg['both_sides_same_callback'] = int(np.sum((bv > 0) & (sv > 0)))
alg['label_clip_share'] = float(np.mean(np.abs(ev_y_raw[lab_ok]) > 5))
out['alignment_market'] = alg


# ------------------------------------------------------------------ actual fills
def read_trades(p):
    maker = Counter(); taker = Counter()
    with open(p) as f:
        for r in csv.DictReader(f):
            key = (int(r['timestamp_us']), int(r['price']), int(r['quantity']))
            if r['maker_owner'] == 'user':
                maker[(int(r['maker_order_id'].lstrip('u')),) + key] += 1
            if r['taker_owner'] == 'user':
                taker[(int(r['taker_order_id'].lstrip('u')),) + key] += 1
    return maker, taker


def online_series(p, lo):
    cb = np.load(LOG / p / 'cb.npy')
    ok = (cb[:, 1] > 0) & (cb[:, 2] > cb[:, 1])
    cb = cb[ok]
    tr = pd.read_csv(LOG / p / 'trades.csv')
    tr = tr[tr.taker_owner == 'market']
    ft = tr.timestamp_us.to_numpy()
    fb = np.where(tr.taker_side.to_numpy() == 'B', tr.quantity, 0).astype(float)
    fs = np.where(tr.taker_side.to_numpy() == 'A', tr.quantity, 0).astype(float)
    return series(cb[:, 0].astype(np.int64), cb[:, 1], cb[:, 2], cb[:, 3], cb[:, 4], ft, fb, fs), cb


def fill_table(p, fold):
    lo, hi = FOLDS[fold]
    ref = pd.read_csv(REFIT / p / 'fills.csv')
    mine = np.load(LOG / p / 'fills.npy')
    assert np.array_equal(ref[['t_us', 'sign', 'price', 'qty', 'kind', 'inv_before']].to_numpy(), mine[:, 1:7])
    maker, taker = read_trades(LOG / p / 'trades.csv')
    role = []
    for r in mine:
        key = (int(r[0]), int(r[1]), int(r[3]), int(r[4]))
        if maker[key] > 0:
            maker[key] -= 1; role.append('maker')
        elif taker[key] > 0:
            taker[key] -= 1; role.append('taker')
        else:
            role.append('none')
    ON, cb = online_series(p, lo)
    t = mine[:, 1].astype(np.int64); sig = mine[:, 2]; px = mine[:, 3]; q = mine[:, 4]; kind = mine[:, 5]; inv0 = mine[:, 6]
    s = -sig
    j = np.searchsorted(ts, t, side='left') - 1                         # pure-market preceding callback (strict <)
    j5 = np.searchsorted(ts, t - 5000, side='right') - 1                # last pure callback <= t - 5 ms
    jo = np.searchsorted(ON['t'], t, side='left') - 1                   # online preceding callback
    X = feats(PURE, j, s); X5 = feats(PURE, j5, s); XO = feats(ON, np.maximum(jo, 0), s)
    elig = (t + H < hi) & (t - 10_000_000 >= lo) & (jo >= 0)
    tox_on = np.where(elig, sig * (px - mid_at(ON, np.minimum(t + H, hi - 1))), np.nan)
    tox_pure = np.where(elig, sig * (px - mid_at(PURE, np.minimum(t + H, TRAIN_END - 1))), np.nan)
    touch = np.where(s > 0, a[j], b[j])
    # proxy event for the same market row: pure row at the fill timestamp with flow on our maker side
    kr = np.searchsorted(ts, t, side='left')
    same = (kr < len(ts)) & (ts[np.minimum(kr, len(ts) - 1)] == t)
    kr = np.minimum(kr, len(ts) - 1)
    has_flow = same & np.where(s > 0, bv[kr] > 0, sv[kr] > 0)
    proxy_y = np.where(has_flow, s * (mid_at(PURE, np.minimum(ts[kr] + H, TRAIN_END - 1)) - np.where(s > 0, a[kr - 1], b[kr - 1])), np.nan)
    after = inv0 + sig * q
    flip = inv0 * after < 0
    reduce = (sig * inv0 < 0) & ~flip
    vol_online = cb[np.maximum(jo, 0), 6]
    df = pd.DataFrame(dict(policy=p.split('-')[0], fold=fold, t=t, sig=sig, s=s, px=px, q=q, kind=kind, inv0=inv0,
                           role=role, elig=elig, tox=tox_on, tox_pure=tox_pure, proxy_y=proxy_y,
                           touch_prev=touch, spread_prev=a[j] - b[j], offset=s * (touch - px) * -1,
                           action=np.where(flip, 'flip', np.where(reduce, 'reduce', 'increase')),
                           vol_online=vol_online, pv10_online=XO[:, 0]))
    for name, cols in MODELS.items():
        df['p_' + name] = predict(fits[name], X[:, cols])
        df['p5_' + name] = predict(fits[name], X5[:, cols])
        df['po_' + name] = predict(fits[name], XO[:, cols])
    df['pv10'] = X[:, 0]
    df['vol21'] = X[:, 0] > 21
    # our-replay vs pure market-only state at the same callback timestamps (own-order influence)
    jp = np.searchsorted(ts, ON['t'], side='right') - 1
    infl = {'callbacks': int(len(ON['t'])),
            'touch_price_mismatch': float(np.mean((ON['b'] != b[jp]) | (ON['a'] != a[jp]))),
            'touch_queue_mismatch': float(np.mean((ON['bq'] != bq[jp]) | (ON['aq'] != aq[jp]))),
            'mid_mismatch': float(np.mean(ON['mid'] != mid[jp]))}
    return df, infl


frames, infl = [], {}
for p in ('tsl0', 'vol21'):
    for fold in (4, 5):
        d, i = fill_table(f'{p}-f{fold}', fold)
        frames.append(d); infl[f'{p}-f{fold}'] = i
F = pd.concat(frames, ignore_index=True)
out['fills_counts'] = {f'{k[0]}-F{k[1]}': {r: int(n) for r, n in v.items()} for k, v in F.groupby(['policy', 'fold', 'role']).size().unstack(fill_value=0).to_dict('index').items()}
P = F[(F.kind < 8) & (F.role == 'maker') & F.elig].copy()
P['at_touch'] = P.px == P.touch_prev
P['sp1_touch'] = P.at_touch & (P.spread_prev == 1)


def block_ci(df, fn, n=400, block=10_000_000, seed=0):
    rng = np.random.default_rng(seed)
    blk = (df.t // block).to_numpy(); ub = np.unique(blk)
    idx = {u: np.flatnonzero(blk == u) for u in ub}
    vals = []
    for _ in range(n):
        pick = np.concatenate([idx[u] for u in rng.choice(ub, len(ub))])
        v = fn(df.iloc[pick])
        if v is not None and np.isfinite(v):
            vals.append(v)
    return [float(np.quantile(vals, .05)), float(np.quantile(vals, .95))] if vals else None


def topk_mean(df, col, lots):
    d = df.sort_values(col, ascending=False)
    c = d.q.cumsum().to_numpy()
    sel = d.iloc[:max(1, int(np.searchsorted(c, lots) + 1))]
    return wmean(sel.tox.to_numpy(), sel.q.to_numpy())


def evaluate(df):
    if len(df) < 20:
        return {'n': int(len(df))}
    r = {'n': int(len(df)), 'lots': int(df.q.sum()), 'mean_tox': wmean(df.tox, df.q)}
    for c in ('p_full8', 'p_full7', 'p_pv10', 'p5_full8', 'po_full8', 'po_pv10'):
        r['spearman_' + c] = spear(df[c], df.tox)
    r['spearman_vol21flag'] = spear(df.vol21.astype(float), df.tox)
    dec = pd.qcut(df.p_full8.rank(method='first'), 10, labels=False)
    r['decile_full8_mean_tox'] = [round(wmean(df.tox[dec == i], df.q[dec == i]), 3) for i in range(10)]
    dec = pd.qcut(df.p_pv10.rank(method='first'), 10, labels=False)
    r['decile_pv10_mean_tox'] = [round(wmean(df.tox[dec == i], df.q[dec == i]), 3) for i in range(10)]
    vol_lots = df.q[df.vol21].sum()
    r['vol21_flag'] = {'lot_share': float(vol_lots / df.q.sum()), 'mean_tox_flagged': wmean(df.tox[df.vol21], df.q[df.vol21]),
                       'mean_tox_unflagged': wmean(df.tox[~df.vol21], df.q[~df.vol21])}
    tf = df.p_full8 > tau
    r['tox_tau_flag'] = {'lot_share': float(df.q[tf].sum() / df.q.sum()), 'mean_tox_flagged': wmean(df.tox[tf], df.q[tf]),
                         'mean_tox_unflagged': wmean(df.tox[~tf], df.q[~tf]),
                         'overlap_lots_with_vol21': float(df.q[tf & df.vol21].sum() / max(1, df.q[tf | df.vol21].sum()))}
    if vol_lots > 0:
        r['matched_lots_selection'] = {'lots': int(vol_lots), 'vol21_mean_tox': r['vol21_flag']['mean_tox_flagged'],
                                       'top_full8_mean_tox': topk_mean(df, 'p_full8', vol_lots),
                                       'top_pv10_mean_tox': topk_mean(df, 'p_pv10', vol_lots)}
        r['matched_lots_selection']['ci90_top_full8_minus_top_pv10'] = block_ci(
            df, lambda x: (lambda u, v: None if u is None or v is None else u - v)(
                topk_mean(x, 'p_full8', vol_lots * len(x) / len(df)), topk_mean(x, 'p_pv10', vol_lots * len(x) / len(df))))
    r['ci90_spearman_full8_minus_pv10'] = block_ci(df, lambda x: spear(x.p_full8, x.tox) - spear(x.p_pv10, x.tox))
    return r


groups = {
    'all_passive': lambda d: d,
    'increase': lambda d: d[d.action == 'increase'],
    'reduce_or_flip': lambda d: d[d.action != 'increase'],
    'spread1_at_touch': lambda d: d[d.sp1_touch],
    'spread1_at_touch_reduce_or_flip': lambda d: d[d.sp1_touch & (d.action != 'increase')],
    'spread1_at_touch_increase': lambda d: d[d.sp1_touch & (d.action == 'increase')],
    'not_spread1_touch(improve/behind/spread>=2)': lambda d: d[~d.sp1_touch],
}
ev = {}
for pol in ('tsl0', 'vol21'):
    for fold in (4, 5, 'pooled'):
        d = P[(P.policy == pol) & ((P.fold == fold) if fold != 'pooled' else True)]
        for g, fn in groups.items():
            ev[f'{pol}|F{fold}|{g}'] = evaluate(fn(d))
out['fill_eval'] = ev
# proxy-vs-actual correspondence on the same market row
c = P[P.proxy_y.notna()]
out['proxy_vs_actual_same_row'] = {
    'passive_fills': int(len(P)), 'with_same_row_proxy_event': int(len(c)),
    'pearson_actual_vs_proxy': float(np.corrcoef(c.tox, c.proxy_y)[0, 1]), 'spearman_actual_vs_proxy': spear(c.tox, c.proxy_y),
    'mean_actual_tox': wmean(c.tox, c.q), 'mean_proxy_y': wmean(c.proxy_y, c.q),
    'mean_price_offset_vs_prev_touch': wmean(-(c.s * (c.px - c.touch_prev)), c.q),
    'share_lots_at_prev_touch': float(c.q[c.px == c.touch_prev].sum() / c.q.sum()),
    'mean_markout_mid_diff_online_minus_pure': wmean(c.tox - c.tox_pure, c.q)}
out['own_order_influence'] = infl
out['online_vs_offline_at_fills'] = {
    'vol21_flag_disagree_offline_pv10_vs_online_book_pv10': float(np.mean((P.pv10 > 21) != (P.pv10_online > 21))),
    'vol21_policy_flag_disagree_offline_vs_strategy_vsum': float(np.mean((P[P.policy == 'vol21'].pv10 > 21) != (P[P.policy == 'vol21'].vol_online > 21 + 1e-9))),
    'tox_flag_disagree_offline_vs_online_features': float(np.mean((P.p_full8 > tau) != (P.po_full8 > tau))),
    'spearman_offline_vs_online_pred': spear(P.p_full8, P.po_full8)}
# time-weighted activation on F4-F5 callbacks (pure market), per side
ff = ts >= FIT_END
jj = np.flatnonzero(ff)
dt = np.diff(np.r_[ts[jj], TRAIN_END]).astype(float)
pa = predict(f8, feats(PURE, jj, np.ones(len(jj)))) > tau
pb = predict(f8, feats(PURE, jj, -np.ones(len(jj)))) > tau
vf = feats(PURE, jj, np.ones(len(jj)))[:, 0] > 21
out['tau']['time_share_f45'] = {'tox_ask_side': float(dt[pa].sum() / dt.sum()), 'tox_bid_side': float(dt[pb].sum() / dt.sum()),
                                'tox_any_side': float(dt[pa | pb].sum() / dt.sum()), 'tox_both_sides': float(dt[pa & pb].sum() / dt.sum()),
                                'vol21': float(dt[vf].sum() / dt.sum()),
                                'tox_side_time_over_vol21_side_time': float((dt[pa].sum() + dt[pb].sum()) / (2 * dt[vf].sum()))}
(HERE / 'proxy_label_validation.json').write_text(json.dumps(out, indent=1, default=float))
print(json.dumps({k: out[k] for k in ('tau', 'std_coef_full8', 'proxy_oos_f45', 'proxy_vs_actual_same_row')}, indent=1, default=float))

# ------------------------------------------------------------------ why does proxy skill not transfer? (appended diagnostics)
sp_prev = (a - b)[ev_j]
X_oos = EVX[oos]; y_oos = ev_y[oos]; spo = sp_prev[oos]
filled_rows = {}
for pol in ('tsl0', 'vol21'):
    d = P[(P.policy == pol) & P.proxy_y.notna()]
    filled_rows[pol] = set(zip(d.t.tolist(), d.s.tolist()))
why = {}
for name, cols in MODELS.items():
    p = predict(fits[name], X_oos[:, cols])
    r = {'spread1_events': spear(p[spo == 1], y_oos[spo == 1]), 'spread_ge2_events': spear(p[spo >= 2], y_oos[spo >= 2])}
    for pol, rows in filled_rows.items():
        m = np.array([(int(t), float(s)) in rows for t, s in zip(ts[ev_k[oos]], ev_s[oos])])
        r[f'events_we_filled_{pol}'] = spear(p[m], y_oos[m]); r[f'events_not_filled_{pol}'] = spear(p[~m], y_oos[~m])
        r[f'n_filled_{pol}'] = int(m.sum())
    why[name] = r
why['share_oos_events_spread1'] = float(np.mean(spo == 1))
why['proxy_mean_y_by_spread_prefix'] = {str(v): wmean(ev_y[fm][sp_prev[fm] == v], ev_w[fm][sp_prev[fm] == v]) for v in (1, 2, 3, 4)}
why['proxy_mean_adverse_move_vs_prev_mid_by_spread_prefix'] = {
    str(v): wmean((ev_y[fm] + (sp_prev[fm] / 2))[sp_prev[fm] == v], ev_w[fm][sp_prev[fm] == v]) for v in (1, 2, 3, 4)}
comp = {}
for pol in ('tsl0', 'vol21'):
    d = P[P.policy == pol]
    cls = np.where(d.spread_prev == 1, np.where(d.at_touch, 'sp1_touch', 'sp1_behind'),
                   np.where(d.at_touch, 'sp2+_touch', np.where(-(d.s * (d.px - d.touch_prev)) > 0, 'sp2+_improve', 'sp2+_behind')))
    comp[pol] = {c: {'n': int((cls == c).sum()), 'lots': int(d.q[cls == c].sum()), 'mean_tox': wmean(d.tox[cls == c], d.q[cls == c]),
                     'mean_pred_full8': float(d.p_full8[cls == c].mean()) if (cls == c).any() else None} for c in np.unique(cls)}
why['fill_composition_by_spread_and_price'] = comp
out['why_no_transfer'] = why
(HERE / 'proxy_label_validation.json').write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(why, indent=1, default=float))
