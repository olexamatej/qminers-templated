"""Offline TOX gate (hypothesis revision 4): does a toxicity model rank OUR spread==1 at-touch passive fills
better than pv10 in F4 and in F5, for both TSL0 and VOL21 refit fills?

Arms: label L1 (touch proxy, D1 v1) / L2 (adverse move s*(mid(t+1s)-mid_{k-1}), fitted on spread==1 events only)
x features v1 (8) / v2 (14, README "TOX-v2 - rysy zapsane predem"; implemented independently here).
Fit per scored fold on proxy events with t_k + 1 s < fold start (F4 2700000016, F5 3150000008), ridge exactly as
experiment_tools/tox.py (volume-weighted standardization, weighted-mean intercept, alpha 1 on standardized coefs).
Statistic: Spearman(score, toxicity) - Spearman(pv10, toxicity), toxicity = 1 s maker loss per lot on the
market-only mid inside our replay (+ = loss; same sign convention for both terms). 90 % paired block bootstrap,
60 s blocks. Inputs read-only: logs/toxval (this worktree, rebuilt by proxy_market.py / proxy_replay.py) and lead
refit logs /home/dev/.t3/r2-refit-logs-20261107 (byte-checked). Train only (< 3600 s). Markouts are not PnL.
"""
import csv, json, sys, zlib
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
WT = HERE.parents[1]
sys.path.insert(0, str(WT))
LOG = WT / 'logs/toxval'
REFIT = Path('/home/dev/.t3/r2-refit-logs-20261107')
FOLDS = {4: (2700000016, 3150000008), 5: (3150000008, 3600000000)}
H = 1_000_000
V1 = ('pv10', 'am10', 'sm10', 'ltc', 'fimb', 'spr', 'lq', 's2')
V2 = V1 + ('sqi', 'nqd', 'sqi_nqd', 'ljmp', 'ldep', 'dlq')
NB = 2000
BLOCK = 60_000_000

M = np.load(LOG / 'market.npy')
assert M[-1, 0] < 3_600_000_000
ts = M[:, 0]; b = M[:, 1].astype(float); a = M[:, 2].astype(float)
bq, aq, bq2, aq2, nb, na = (M[:, c].astype(float) for c in (3, 4, 5, 6, 7, 8))
bv = M[:, 9].astype(float); sv = M[:, 10].astype(float)
mid = (a + b) / 2
spread = a - b
cum = np.r_[0., np.cumsum(np.abs(np.diff(mid)))]
dmid = np.r_[0., np.diff(mid)]
last_chg = np.maximum.accumulate(np.where(np.r_[True, dmid[1:] != 0], np.arange(len(ts)), 0))
jump = np.abs(dmid) >= 5
last_jump = np.maximum.accumulate(np.where(jump, np.arange(len(ts)), -1))
cbv = np.r_[0., np.cumsum(bv)]; csv_ = np.r_[0., np.cumsum(sv)]
qi = (bq - aq) / (bq + aq)
ni = (nb - na) / (nb + na)


def feats(j, s):
    tj = ts[j]
    j10 = np.maximum(np.searchsorted(ts, tj - 10_000_000, side='right') - 1, 0)
    j1 = np.maximum(np.searchsorted(ts, tj - 1_000_000, side='right') - 1, 0)   # state at t-1s (dlq)
    lo1 = np.searchsorted(ts, tj - 1_000_000, side='right')                      # flow window (t-1s, t]
    d10 = mid[j] - mid[j10]
    B = cbv[j + 1] - cbv[lo1]; S = csv_[j + 1] - csv_[lo1]
    lq = np.log1p(np.where(s > 0, aq[j], bq[j]))
    lq1 = np.log1p(np.where(s > 0, aq[j1], bq[j1]))
    sqi = s * qi[j]
    nqd = (ni[j] * qi[j] < 0).astype(float)
    lj = last_jump[j]
    since = np.where(lj >= 0, (tj - ts[np.maximum(lj, 0)]) / 1e6, 60.0)
    return np.column_stack([cum[j] - cum[j10], np.abs(d10), s * d10, np.log1p((tj - ts[last_chg[j]]) / 1e6),
                            s * (B - S) / (B + S + 1), np.minimum(spread[j], 5), lq, (spread[j] >= 2).astype(float),
                            sqi, nqd, sqi * nqd, np.log1p(np.minimum(since, 60.0)),
                            np.log1p(bq[j] + aq[j] + bq2[j] + aq2[j]), lq - lq1])


# proxy events (callback-major; label horizons inside the data are guaranteed by the per-fit mask)
k = np.arange(1, len(ts))
ev_k = np.r_[k[bv[k] > 0], k[sv[k] > 0]]
ev_s = np.r_[np.ones(int((bv[k] > 0).sum())), -np.ones(int((sv[k] > 0).sum()))]
o = np.lexsort((-ev_s, ev_k))
ev_k, ev_s = ev_k[o], ev_s[o]
ev_j = ev_k - 1
ev_w = np.minimum(np.where(ev_s > 0, bv[ev_k], sv[ev_k]), 200).astype(float)
fut = mid[np.searchsorted(ts, ts[ev_k] + H, side='right') - 1]
Y = {'L1': np.clip(ev_s * (fut - np.where(ev_s > 0, a[ev_j], b[ev_j])), -5, 5),
     'L2': np.clip(ev_s * (fut - mid[ev_j]), -5, 5)}
EVX = feats(ev_j, ev_s)
base_ok = ts[ev_j] - 10_000_000 >= 67


def fit_mask(label, end):
    m = base_ok & (ts[ev_k] + H < end)
    return m & (spread[ev_j] == 1) if label == 'L2' else m


def ridge(x, y, w):            # identical algebra to experiment_tools/tox.py fit()
    mu = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x - mu) ** 2, axis=0, weights=w)); sd[sd == 0] = 1
    z = (x - mu) / sd
    c0 = float(np.average(y, weights=w))
    coef = np.linalg.solve(z.T @ (w[:, None] * z) + np.eye(x.shape[1]), z.T @ (w * (y - c0)))
    pred = c0 + z @ coef
    r2 = 1 - np.sum(w * (y - pred) ** 2) / np.sum(w * (y - c0) ** 2)
    return dict(mu=mu, sd=sd, c0=c0, coef=coef, r2=float(r2))


def score(m, x):
    return m['c0'] + ((x - m['mu']) / m['sd']) @ m['coef']


out = {'registered_rule': json.loads((WT / 'experiments/r2-20261107-203000z-toxicity-model/hypothesis-r4.json').read_text())['success_criterion'],
       'n_bootstrap': NB, 'block_us': BLOCK}

# ---- cross-check v1 features/labels/fit against the lead implementation (experiment_tools/tox.py)
from experiment_tools import tox  # noqa: E402
xc = {}
for fold, end in ((4, FOLDS[4][0]), (5, FOLDS[5][0])):
    lx, ly, lw, lt = tox.build(M[:, :11], end)
    m = fit_mask('L1', end)
    same_n = len(ly) == int(m.sum())
    r = {'n_lead': int(len(ly)), 'n_mine': int(m.sum())}
    if same_n:
        r['max_abs_feature_diff'] = float(np.max(np.abs(lx - EVX[m][:, :8])))
        r['max_abs_label_diff'] = float(np.max(np.abs(ly - Y['L1'][m])))
        r['weights_equal'] = bool(np.array_equal(lw, ev_w[m]))
    mine = ridge(EVX[m][:, :8], Y['L1'][m], ev_w[m])
    ref = json.loads((HERE / 'tox_fits.json').read_text())[fold - 1]
    assert ref['fold']['training'][0][1] == end
    r['max_abs_coef_diff_vs_tox_fits_json'] = float(np.max(np.abs(np.array(ref['coef']) - mine['coef'])))
    r['intercept_diff_vs_tox_fits_json'] = float(abs(ref['intercept'] - mine['c0']))
    xc[f'F{fold}'] = r
out['crosscheck_v1_vs_lead_tox_py'] = xc

# ---- fits
FITS = {}
fit_info = {}
for label in ('L1', 'L2'):
    for fs, cols in (('v1', 8), ('v2', 14)):
        for fold in (4, 5):
            m = fit_mask(label, FOLDS[fold][0])
            f = ridge(EVX[m][:, :cols], Y[label][m], ev_w[m])
            FITS[(label, fs, fold)] = f
            fit_info[f'{label}|{fs}|F{fold}'] = {'n_events': int(m.sum()), 'weighted_r2_in_sample': f['r2'], 'intercept': f['c0'],
                                                 'std_coef': dict(zip(V2[:cols], np.round(f['coef'], 4).tolist()))}
out['fits'] = fit_info

# ---- per-feature summary stats for cross-checking Sol-TOX2 (fit events of each prefix)
def summ(x, w=None):
    q = np.quantile(x, [0, .01, .25, .5, .75, .99, 1], axis=0)
    r = {}
    for i, name in enumerate(V2):
        r[name] = {'mean': float(x[:, i].mean()), 'std': float(x[:, i].std()),
                   'q0/1/25/50/75/99/100': np.round(q[:, i], 6).tolist()}
        if w is not None:
            r[name]['wmean'] = float(np.average(x[:, i], weights=w))
    return r


fstats = {}
for fold in (4, 5):
    for label in ('L1', 'L2'):
        m = fit_mask(label, FOLDS[fold][0])
        fstats[f'fit_events|{label}|F{fold}'] = {'n': int(m.sum()), 'features': summ(EVX[m], ev_w[m]),
                                                  'label_wmean': float(np.average(Y[label][m], weights=ev_w[m]))}


# ---- actual fills (lead refit logs, byte-checked against this worktree's replays for order ids / roles)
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


def fills(pol, fold):
    lo, hi = FOLDS[fold]
    ref = pd.read_csv(REFIT / f'{pol}-f{fold}' / 'fills.csv')
    mine = np.load(LOG / f'{pol}-f{fold}' / 'fills.npy')
    assert np.array_equal(ref[['t_us', 'sign', 'price', 'qty', 'kind', 'inv_before']].to_numpy(), mine[:, 1:7])
    maker, taker = read_trades(LOG / f'{pol}-f{fold}' / 'trades.csv')
    is_maker = []
    for r in mine:
        key = (int(r[0]), int(r[1]), int(r[3]), int(r[4]))
        if maker[key] > 0:
            maker[key] -= 1; is_maker.append(True)
        else:
            assert taker[key] > 0, key
            taker[key] -= 1; is_maker.append(False)
    assert sum(maker.values()) == 0 and sum(taker.values()) == 0
    cb = np.load(LOG / f'{pol}-f{fold}' / 'cb.npy')
    cb = cb[(cb[:, 1] > 0) & (cb[:, 2] > cb[:, 1])]
    omid = (cb[:, 1] + cb[:, 2]) / 2
    t = mine[:, 1].astype(np.int64); sig = mine[:, 2]; px = mine[:, 3]; q = mine[:, 4]; kind = mine[:, 5]; inv0 = mine[:, 6]
    s = -sig
    j = np.searchsorted(ts, t, side='left') - 1
    elig = t + H < hi
    tox_v = np.where(elig, sig * (px - omid[np.searchsorted(cb[:, 0], np.minimum(t + H, hi - 1), side='right') - 1]), np.nan)
    touch = np.where(s > 0, a[j], b[j])
    after = inv0 + sig * q
    role = np.where((sig * inv0 < 0) | (inv0 * after < 0), 'reduce_or_flip', 'increase')
    sel = (kind < 8) & np.array(is_maker) & elig & (spread[j] == 1) & (px == touch)
    X = feats(j[sel], s[sel])
    return dict(t=t[sel], tox=tox_v[sel], q=q[sel], role=role[sel], X=X, warm=(t[sel] - lo >= 10_000_000))


def spear(x, y):
    rx, ry = rankdata(x), rankdata(y)
    if rx.std() == 0 or ry.std() == 0:
        return np.nan
    return float(np.corrcoef(rx, ry)[0, 1])


def boot(t, sc, pv, y, seed):
    blk = (t // BLOCK); ub, inv = np.unique(blk, return_inverse=True)
    groups = [np.flatnonzero(inv == i) for i in range(len(ub))]
    rng = np.random.default_rng(seed)
    d = []
    for _ in range(NB):
        idx = np.concatenate([groups[i] for i in rng.integers(0, len(ub), len(ub))])
        d.append(spear(sc[idx], y[idx]) - spear(pv[idx], y[idx]))
    d = np.array(d); d = d[np.isfinite(d)]
    return [float(np.quantile(d, .05)), float(np.quantile(d, .95))], int(len(ub))


rows = []
desc = []
fill_stats = {}
for pol in ('tsl0', 'vol21'):
    for fold in (4, 5):
        F = fills(pol, fold)
        fill_stats[f'fills|{pol}|F{fold}'] = {'n': int(len(F['t'])), 'lots': int(F['q'].sum()), 'features': summ(F['X'])}
        pv = F['X'][:, 0]
        for label in ('L1', 'L2'):
            for fs, cols in (('v1', 8), ('v2', 14)):
                sc = score(FITS[(label, fs, fold)], F['X'][:, :cols])
                seed = zlib.crc32(f"{pol}|{fold}|{label}|{fs}".encode())
                rs, rp = spear(sc, F['tox']), spear(pv, F['tox'])
                ci, nblk = boot(F['t'], sc, pv, F['tox'], seed)
                w = F['warm']
                rows.append(dict(label=label, features=fs, policy=pol, fold=fold, n=int(len(sc)), blocks=nblk,
                                 rho_model=rs, rho_pv10=rp, diff=rs - rp, ci90=ci, pass_fold=bool(ci[0] > 0),
                                 diff_excl_first10s=spear(sc[w], F['tox'][w]) - spear(pv[w], F['tox'][w])))
                for role in ('increase', 'reduce_or_flip'):
                    r = F['role'] == role
                    ci_r, _ = boot(F['t'][r], sc[r], pv[r], F['tox'][r], seed + 1) if r.sum() > 30 else ([np.nan, np.nan], 0)
                    desc.append(dict(label=label, features=fs, policy=pol, fold=fold, role=role, n=int(r.sum()),
                                     mean_tox_lotw=float(np.average(F['tox'][r], weights=F['q'][r])) if r.any() else None,
                                     rho_model=spear(sc[r], F['tox'][r]), rho_pv10=spear(pv[r], F['tox'][r]), ci90=ci_r))
out['arms'] = rows
out['role_split_descriptive'] = desc
arm = {}
for r in rows:
    arm.setdefault(f"{r['label']}|{r['features']}", []).append(r['pass_fold'])
out['arm_pass'] = {k: bool(len(v) == 4 and all(v)) for k, v in arm.items()}
v2_pass = [k for k, v in out['arm_pass'].items() if k.endswith('v2') and v]
out['gate_verdict'] = ('PASS: ' + ', '.join(v2_pass)) if v2_pass else \
    "FAIL: no v2 arm passes -> no TOX WF run; D1 closes as 'toxicity ranking not demonstrated'"
(HERE / 'tox_gate.json').write_text(json.dumps(out, indent=1, default=float))
(HERE / 'tox_gate_feature_stats.json').write_text(json.dumps({**fstats, **fill_stats}, indent=1, default=float))
print(json.dumps(out['crosscheck_v1_vs_lead_tox_py'], indent=1))
for r in rows:
    print(f"{r['label']} {r['features']} {r['policy']:5s} F{r['fold']} n={r['n']:4d} blk={r['blocks']} rho_m={r['rho_model']:+.3f} rho_pv={r['rho_pv10']:+.3f} diff={r['diff']:+.3f} CI=[{r['ci90'][0]:+.3f},{r['ci90'][1]:+.3f}] {'PASS' if r['pass_fold'] else 'fail'} (excl10s {r['diff_excl_first10s']:+.3f})")
print(json.dumps(out['arm_pass'])); print(out['gate_verdict'])
