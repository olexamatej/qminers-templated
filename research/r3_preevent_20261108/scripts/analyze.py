"""Pre-jump order-book analysis and reaction benchmark on R3 train (diagnostic only).

uv run python research/r3_preevent_20261108/scripts/analyze.py <c003.npz> <c006.npz> <out_dir> [extra]
(`extra` adds adverse-fill markouts and a joint out-of-sample direction model -> extra.json)

Events: K10 catalog from research/r3_peaks_20261108 (mid moves >=10 ticks within <=2 s).
ts = start of the move (last extreme before t0, known only in hindsight), t0 = first callback at K.
Every feature is causal at its sampling time (built only from callbacks <= t).
Control = 50 ms grid outside [ts-3 s, t0+5 s] of any event.
"""
import json
import sys
from pathlib import Path

import numpy as np

CAT = Path('research/r3_peaks_20261108/catalog/events_K10.json')
LAGS_MS = (1000, 500, 200, 100, 50, 0)


def load(path):
    z = dict(np.load(path))
    t = z['t'].astype(np.int64)
    ok = (z['bid'] > 0) & (z['ask'] > z['bid'])
    # forward-fill mid over one-sided books (feature only; jumps come from the catalog)
    mid = np.where(ok, (z['bid'] + z['ask']) / 2, np.nan)
    idx = np.where(ok, np.arange(len(t)), 0)
    np.maximum.accumulate(idx, out=idx)
    z['mid'] = mid[idx]
    z['spread'] = np.where(ok, z['ask'] - z['bid'], np.nan)[idx]
    z['t'] = t
    return z


def at(t, ts):
    """Index of the last callback at or before each time in ts."""
    return np.clip(np.searchsorted(t, ts, side='right') - 1, 0, len(t) - 1)


def window_sum(t, x, ts, w_us):
    """Sum of x over callbacks in (ts-w, ts]."""
    c = np.concatenate([[0.0], np.cumsum(x)])
    hi = np.searchsorted(t, ts, side='right')
    lo = np.searchsorted(t, ts - w_us, side='right')
    return c[hi] - c[lo]


def features(z, ts):
    """Causal features at times ts (µs). Directional ones are signed so that + predicts an up move."""
    t = z['t']
    i = at(t, ts)
    f = {}
    bq, aq = z['bq1'][i], z['aq1'][i]
    f['qi'] = (bq - aq) / np.maximum(bq + aq, 1)
    f['imb3'] = (z['bd3'][i] - z['ad3'][i]) / np.maximum(z['bd3'][i] + z['ad3'][i], 1)
    f['imb20'] = (z['bd20'][i] - z['ad20'][i]) / np.maximum(z['bd20'][i] + z['ad20'][i], 1)
    for w in (100, 500):
        W = w * 1000
        f[f'flow{w}'] = window_sum(t, z['tsv'], ts, W)
        f[f'canimb{w}'] = window_sum(t, z['acan'] - z['bcan'], ts, W)   # ask pulled -> up
        f[f'insimb{w}'] = window_sum(t, z['bins'] - z['ains'], ts, W)   # bid joined -> up
        f[f'mom{w}'] = z['mid'][i] - z['mid'][at(t, ts - W)]
        f[f'thin{w}'] = (z['bq1'][i] - z['bq1'][at(t, ts - W)]) - (z['aq1'][i] - z['aq1'][at(t, ts - W)])  # ask touch depleted -> up
    f['pred'] = z['pred'][i]
    f['predfv'] = z['pred'][i] + z['fv'][i]
    # unsigned (hazard) features
    f['spread'] = z['spread'][i]
    f['touch_min'] = np.log1p(np.minimum(bq, aq))
    f['depth20'] = np.log1p(z['bd20'][i] + z['ad20'][i])
    for w in (100, 500):
        W = w * 1000
        f[f'rate{w}'] = np.searchsorted(t, ts, side='right') - np.searchsorted(t, ts - W, side='right')
        f[f'vol{w}'] = window_sum(t, z['tvol'], ts, W)
        f[f'can{w}'] = window_sum(t, z['acan'] + z['bcan'], ts, W)
    f['abspred'] = np.abs(f['predfv'])
    f['regime'] = z['regime'][i]
    f['rv1s'] = np.abs(f['mom500']) + np.abs(z['mid'][at(t, ts - 500_000)] - z['mid'][at(t, ts - 1_000_000)])
    return f


DIRECTIONAL = ('qi', 'imb3', 'imb20', 'flow100', 'flow500', 'canimb100', 'canimb500', 'insimb100', 'insimb500',
               'mom100', 'mom500', 'thin100', 'thin500', 'pred', 'predfv')
HAZARD = ('spread', 'touch_min', 'depth20', 'rate100', 'rate500', 'vol100', 'vol500', 'can100', 'can500',
          'abspred', 'regime', 'rv1s')


def auc(pos, neg):
    """P(pos > neg) with ties counted half (Mann-Whitney)."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    allv = np.concatenate([pos, neg])
    order = allv.argsort(kind='mergesort')
    ranks = np.empty(len(allv)); ranks[order] = np.arange(1, len(allv) + 1)
    # average ranks for ties
    s = allv[order]
    j = 0
    while j < len(s):
        k = j
        while k + 1 < len(s) and s[k + 1] == s[j]:
            k += 1
        if k > j:
            ranks[order[j:k + 1]] = (j + k + 2) / 2
        j = k + 1
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def ols_resid(x, y):
    A = np.column_stack([np.ones_like(x), x])
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    return y - A @ beta, beta


def reaction(z, ev):
    """Per-event reaction of one model: inventory alignment, latency, holding PnL and wrong-way fills."""
    t, inv, mid = z['t'], z['inv'], z['mid']
    dmid = np.nan_to_num(np.diff(mid, prepend=mid[0]))
    hold = np.concatenate([[0.0], inv[:-1]]) * dmid       # PnL of inventory held into each callback
    chold = np.cumsum(hold)
    out = []
    for e in ev:
        ts, t0, d = int(e['start_s'] * 1e6), int(e['t0_s'] * 1e6), e['dir']
        r = dict(t0=e['t0_s'], dir=d, move=e['move_ticks'], dur_ms=e['dur_ms'], vacuum=e['vacuum'])
        for name, tt in (('pre500', ts - 500_000), ('ts', ts), ('t0', t0), ('t0p1', t0 + 1_000_000)):
            k = at(t, tt)
            r[f'inv_{name}'] = float(inv[k] * d)
            r[f'pred_{name}'] = float((z['pred'][k] + z['fv'][k]) * d)
        a, b = at(t, ts), at(t, t0 + 5_000_000)
        seg = inv[a:b + 1] * d
        hit = np.flatnonzero(seg >= 100)
        r['lat_full_ms'] = float((t[a + hit[0]] - ts) / 1e3) if len(hit) else None
        r['t0_ms_after_ts'] = (t0 - ts) / 1e3
        p0, p1, q1, p2 = at(t, ts - 500_000), at(t, t0), at(t, t0 + 1_000_000), at(t, t0 + 5_000_000)
        r['total_move'] = float(d * (mid[p2] - mid[p0]))
        r['hold_pre'] = float(chold[p1] - chold[p0])           # [ts-0.5 s, t0]
        r['hold_post1'] = float(chold[q1] - chold[p1])         # (t0, t0+1 s]
        r['hold_post5'] = float(chold[p2] - chold[q1])         # (t0+1 s, t0+5 s]
        r['oracle_pre'] = float(100 * abs(mid[p1] - mid[p0]))
        r['ride_post1'] = float(100 * d * (mid[q1] - mid[p1]))  # counterfactual: hold +100 in jump dir
        r['ride_post5'] = float(100 * d * (mid[p2] - mid[q1]))
        r['flat_t0'] = float(inv[p1] * d)
        di = np.diff(inv[p0:p1 + 1]) * d
        r['against_lots'] = float(-di[di < 0].sum())         # inventory moved against the jump before t0
        r['with_lots'] = float(di[di > 0].sum())
        out.append(r)
    return out


def summarize_reaction(rows):
    R = {k: np.array([r[k] for r in rows], float) for k in rows[0] if k not in ('vacuum',)}
    lat = np.array([r['lat_full_ms'] if r['lat_full_ms'] is not None else np.nan for r in rows])
    s = dict(n=len(rows))
    for name in ('pre500', 'ts', 't0', 't0p1'):
        s[f'aligned_{name}'] = float((R[f'inv_{name}'] > 0).mean())
        s[f'full_wrong_{name}'] = float((R[f'inv_{name}'] <= -100).mean())
        s[f'pred_right_{name}'] = float((R[f'pred_{name}'] > 0).mean())
    s['lat_full_med_ms'] = float(np.nanmedian(lat))
    s['lat_full_vs_t0_med_ms'] = float(np.nanmedian(lat - R['t0_ms_after_ts']))
    s['never_full'] = int(np.isnan(lat).sum())
    for k in ('hold_pre', 'hold_post1', 'hold_post5', 'oracle_pre', 'ride_post1', 'ride_post5',
              'against_lots', 'with_lots'):
        s[k] = float(R[k].sum())
    s['capture_pre'] = s['hold_pre'] / s['oracle_pre']
    # latency to full alignment for events where the model was NOT aligned at ts, relative to t0
    late = R['inv_ts'] <= 0
    s['n_not_aligned_ts'] = int(late.sum())
    s['lat_vs_t0_not_aligned_med_ms'] = float(np.nanmedian((lat - R['t0_ms_after_ts'])[late]))
    return s


def main(p3, p6, out_dir):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    ev = json.loads(CAT.read_text())
    z3, z6 = load(p3), load(p6)
    res = {'n_events': len(ev)}

    # --- 1. reaction benchmark
    rx = {}
    for name, z in (('C003', z3), ('C006', z6)):
        rows = reaction(z, ev)
        rx[name] = rows
        res[f'reaction_{name}'] = summarize_reaction(rows)
        big = [r for r in rows if r['total_move'] >= 20]
        res[f'reaction_{name}_K15'] = summarize_reaction(big)
    (out / 'reaction_events.json').write_text(json.dumps(rx, indent=0))

    # --- 2. pre-jump features vs control (C006 book; market tape is identical, our takes differ slightly)
    z = z6
    t = z['t']
    ts = np.array([int(e['start_s'] * 1e6) for e in ev])
    t0 = np.array([int(e['t0_s'] * 1e6) for e in ev])
    d = np.array([e['dir'] for e in ev])
    grid = np.arange(10_000_000, 3_595_000_000, 50_000)
    mask = np.ones(len(grid), bool)
    for a, b in zip(ts, t0):
        mask &= ~((grid >= a - 3_000_000) & (grid <= b + 5_000_000))
    ctrl = grid[mask]
    fc = features(z, ctrl)
    fwd = z['mid'][at(t, ctrl + 1_000_000)] - z['mid'][at(t, ctrl + 5_000)]
    half = ctrl < 1_800_000_000
    tab = {}
    for lag in LAGS_MS:
        fe = features(z, ts - lag * 1000)
        row = {}
        for k in DIRECTIONAL:
            x = fe[k] * d
            row[k] = dict(dir_acc=float((np.sign(fe[k]) == d).mean()), nonzero=float((fe[k] != 0).mean()),
                          auc_dir=auc(fe[k][d > 0], fe[k][d < 0]),
                          mean_signed=float(np.nanmean(x)), ctrl_sd=float(np.nanstd(fc[k])))
        for k in HAZARD:
            row[k] = dict(auc_hazard=auc(fe[k], fc[k]), ev_mean=float(np.nanmean(fe[k])), ctrl_mean=float(np.nanmean(fc[k])))
        tab[lag] = row
    res['pre_start'] = tab
    fe0 = features(z, t0)
    res['at_t0'] = {k: dict(auc_dir=auc(fe0[k][d > 0], fe0[k][d < 0])) for k in DIRECTIONAL}

    # --- 3. residual information beyond the model's own forecast
    #     (a) unconditional, control grid: corr(feature, 1 s move - fit(predfv)) fit H1 -> eval H2 and back
    #     (b) on events: AUC of residualised feature for jump direction at ts-200 ms / ts-50 ms
    resid = {}
    for k in DIRECTIONAL:
        if k in ('pred', 'predfv'):
            continue
        out_k = {}
        for fit_h, ev_h, tag in ((half, ~half, 'H1->H2'), (~half, half, 'H2->H1')):
            ok_f = fit_h & np.isfinite(fwd) & np.isfinite(fc['predfv']) & np.isfinite(fc[k])
            ok_e = ev_h & np.isfinite(fwd) & np.isfinite(fc['predfv']) & np.isfinite(fc[k])
            A = np.column_stack([np.ones(ok_f.sum()), fc['predfv'][ok_f]])
            beta, *_ = np.linalg.lstsq(A, fwd[ok_f], rcond=None)
            r = fwd[ok_e] - (beta[0] + beta[1] * fc['predfv'][ok_e])
            # feature residualised on predfv with the same fit half
            g, *_ = np.linalg.lstsq(A, fc[k][ok_f], rcond=None)
            fr = fc[k][ok_e] - (g[0] + g[1] * fc['predfv'][ok_e])
            out_k[tag] = float(np.corrcoef(fr, r)[0, 1]) if fr.std() > 0 else 0.0
            out_k['raw_' + tag] = float(np.corrcoef(fc[k][ok_e], fwd[ok_e])[0, 1]) if fc[k][ok_e].std() > 0 else 0.0
        for lag in (500, 200, 50):
            fe = features(z, ts - lag * 1000)
            ok = np.isfinite(fc[k]) & np.isfinite(fc['predfv'])
            A = np.column_stack([np.ones(ok.sum()), fc['predfv'][ok]])
            g, *_ = np.linalg.lstsq(A, fc[k][ok], rcond=None)
            fr = fe[k] - (g[0] + g[1] * fe['predfv'])
            out_k[f'ev_auc_resid_{lag}'] = auc(fr[d > 0], fr[d < 0])
        resid[k] = out_k
    res['residual'] = resid

    # --- 4. benchmark: can a pre-start detector add value? precision of "jump starts within 500 ms"
    #        for the best hazard features at fixed control false-alarm rates.
    bench = {}
    fe = features(z, ts - 200_000)
    for k in HAZARD:
        thr = {}
        for fa in (0.01, 0.05):
            c = np.nanquantile(fc[k], 1 - fa)
            rec = float(np.nanmean(fe[k] > c))
            # events per hour vs. alarms per hour (control = 50 ms grid -> 20 samples/s)
            alarms_h = fa * 20 * 3600 / 10   # one alarm per 500 ms episode, approx
            thr[f'fa{fa}'] = dict(threshold=float(c), recall=rec, alarms_per_h=alarms_h,
                                  precision_approx=rec * len(ev) / (rec * len(ev) + alarms_h))
        bench[k] = thr
    res['hazard_bench'] = bench

    (out / 'analysis.json').write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if k.startswith('reaction')}, indent=1))


if __name__ == '__main__' and len(sys.argv) == 4:
    main(*sys.argv[1:])


def adverse_fills(z, ev, horizon_us=1_000_000):
    """Inventory changes against the jump direction in [ts, t0]: lots and their markout to t0+horizon (ticks*lots).
    Compared with all other inventory changes on train at the same horizon (baseline adverse selection)."""
    t, inv, mid = z['t'], z['inv'], z['mid']
    dinv = np.diff(inv, prepend=inv[0])
    ch = np.flatnonzero(dinv != 0)
    j = at(t, t[ch] + horizon_us)
    mk = dinv[ch] * (mid[j] - mid[ch])          # markout of every inventory change (mid based)
    inside = np.zeros(len(ch), bool)
    against = cost = 0.0
    for e in ev:
        ts, t0, d = int(e['start_s'] * 1e6), int(e['t0_s'] * 1e6), e['dir']
        sel = (t[ch] >= ts) & (t[ch] <= t0)
        inside |= sel
        a = sel & (dinv[ch] * d < 0)
        against += -dinv[ch][a].sum() * d
        cost += mk[a].sum()
    return dict(against_lots=float(against), against_markout=float(cost),
                against_per_lot=float(cost / max(against, 1)),
                outside_per_lot=float(mk[~inside].sum() / np.abs(dinv[ch][~inside]).sum()),
                inside_all_per_lot=float(mk[inside].sum() / np.abs(dinv[ch][inside]).sum()))


def direction_model(z, ev):
    """Joint linear direction test at ts-200/-50 ms: fit sign(dir) ~ visible features (no pred) on H1 events,
    score on H2 and back. Reports out-of-sample AUC of the combination and of predfv alone."""
    ts = np.array([int(e['start_s'] * 1e6) for e in ev]); d = np.array([e['dir'] for e in ev], float)
    h1 = np.array([e['t0_s'] < 1800 for e in ev])
    cols = [k for k in DIRECTIONAL if k not in ('pred', 'predfv') and not k.startswith('mom')]
    out = {}
    for lag in (1000, 500, 200, 50):
        f = features(z, ts - lag * 1000)
        X = np.column_stack([f[k] for k in cols]); X = (X - X.mean(0)) / (X.std(0) + 1e-9)
        sc = np.zeros(len(d))
        for fit, ev_ in ((h1, ~h1), (~h1, h1)):
            A = np.column_stack([np.ones(fit.sum()), X[fit]])
            beta = np.linalg.solve(A.T @ A + 5.0 * np.eye(A.shape[1]), A.T @ d[fit])   # ridge
            sc[ev_] = np.column_stack([np.ones(ev_.sum()), X[ev_]]) @ beta
        out[lag] = dict(oos_auc_book=auc(sc[d > 0], sc[d < 0]),
                        auc_predfv=auc(f['predfv'][d > 0], f['predfv'][d < 0]),
                        n_features=len(cols))
    return out


if __name__ == '__main__' and len(sys.argv) > 4 and sys.argv[4] == 'extra':
    ev = json.loads(CAT.read_text())
    res = {}
    for name, p in (('C003', sys.argv[1]), ('C006', sys.argv[2])):
        z = load(p)
        res[name] = dict(adverse=adverse_fills(z, ev), direction=direction_model(z, ev))
    Path(sys.argv[3], 'extra.json').write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
