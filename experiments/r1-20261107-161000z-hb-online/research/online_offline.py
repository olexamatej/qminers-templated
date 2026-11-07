"""Offline simulation of an online (recursive, exponentially forgetting, ridge-to-prior) 1 s forecast.

    uv run python <this> /abs/logs/hladder/tape_rich.npz

Uses the no-trade full-tape feature tape and the v3 28-feature set (hybrid-ladder feat_search.build).
Each fold is a cold start like the CV backtests: sufficient statistics start empty at the fold start.
Every BATCH seconds the model is re-solved from rows whose label (mid at t+5 ms+1 s) is already known,
exactly as the strategy can do causally. Scored: OOS R^2 of fixed LOFO coefficients vs online variants
on every row of each fold (row uses the coefficients current at its timestamp).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'r1-20261107-153700z-hybrid-ladder' / 'research'))
from feat_search import BASE, FOLD, H, build  # noqa: E402

PARENT_CV = HERE.parents[1] / 'r1-20261107-135000z-hybrid-mm' / 'research' / 'cv'
LAG = 5000 + H


def r2(y, p):
    return 1 - ((y - y.mean() - p) ** 2).mean() / y.var()


def online(ts, X, y, lo, hi, beta0, hl_s, lam, batch_s=10.0, sub=3, scale_prior=True):
    """Return per-row predictions inside [lo, hi) from a causally updated ridge-to-prior model."""
    sel = np.where((ts >= lo) & (ts < hi))[0]
    p = np.empty(len(sel))
    d = X.shape[1]
    A = np.zeros((d, d))
    b = np.zeros(d)
    w = 0.0
    beta = beta0.copy()
    B = int(batch_s * 1e6)
    added = 0           # index into sel of the next row to add to the stats
    t = lo
    j = 0
    decay = 0.5 ** (batch_s / hl_s) if hl_s else 1.0
    while j < len(sel):
        t_end = t + B
        k = j + np.searchsorted(ts[sel[j:]], t_end, side='left')
        p[j:k] = X[sel[j:k]] @ beta
        j = k
        # add rows whose label is known by t_end
        m = added + np.searchsorted(ts[sel[added:]] + LAG, t_end, side='right')
        rows = sel[added:m:sub]
        added = m
        A *= decay
        b *= decay
        w *= decay
        if len(rows):
            Xr = X[rows]
            A += Xr.T @ Xr
            b += Xr.T @ y[rows]
            w += len(rows)
        if w > 0:
            if scale_prior:
                D = np.diag(np.diag(A) / w + 1e-9) * lam
            else:
                D = np.eye(d) * lam
            D[0, 0] = lam * 1e-3 if scale_prior else 1e-6   # intercept lightly anchored
            beta = np.linalg.solve(A + D, b + D @ beta0)
        t = t_end
    return sel, p


def main():
    ts, y, valid, F = build(sys.argv[1])
    X = np.column_stack([np.ones(len(ts))] + [F[k] for k in BASE])
    lofo = []
    for k in range(5):
        c = json.loads((PARENT_CV / f'v3_coef_cv_f{k}.json').read_text())
        lofo.append(np.array([c['intercept']] + c['coef']))
    configs = [('lofo', None, None, None)]
    if len(sys.argv) > 2 and sys.argv[2] == 'cal':
        configs += [(f'cal hl={hl} lam={lam}', 'cal', hl, lam) for hl in (120, 600, 0) for lam in (100, 3000, 30000)]
    for prior in (() if len(sys.argv) > 2 else ('lofo', 'zero')):
        for hl in (300, 1200, 0):
            for lam in ((300, 3000, 30000) if prior == 'lofo' else (10, 300)):
                configs.append((f'{prior} hl={hl} lam={lam}', prior, hl, lam))
    for name, prior, hl, lam in configs:
        out = []
        early = []
        for k in range(5):
            lo, hi = k * FOLD, (k + 1) * FOLD
            if prior is None:
                sel = np.where((ts >= lo) & (ts < hi))[0]
                p = X[sel] @ lofo[k]
            elif prior == 'cal':
                # 2-parameter online calibration y ~ a + s * p_lofo, prior a=0, s=1
                Z = np.column_stack([np.ones(len(ts)), X @ lofo[k]])
                sel, p = online(ts, Z, y, lo, hi, np.array([0.0, 1.0]), hl, lam)
            else:
                b0 = lofo[k] if prior == 'lofo' else np.zeros(X.shape[1])
                sel, p = online(ts, X, y, lo, hi, b0, hl, lam)
            v = valid[sel]
            out.append(r2(y[sel][v], p[v]))
            e = v & (ts[sel] < lo + 600e6)
            early.append(r2(y[sel][e], p[e]))
        print(f'{name:<28} mean={np.mean(out):.4f} folds={np.round(out, 4)} first10min={np.mean(early):.4f}',
              flush=True)


if __name__ == '__main__':
    main()
