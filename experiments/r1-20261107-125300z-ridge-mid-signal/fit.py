"""Fit ridge on train [0, 80 min), score on train [80, 120 min); print JSON report.

Usage: python fit.py <samples.npz>
Labels y_h = mid(g+h) - mid(g) on the 100 ms grid; fit rows whose label crosses the
80-minute cut are purged. Standardization and ridge (alpha=1 on standardized X) use
fit rows only. Exports raw-unit coefficients for scalar inference.
"""

import json
import sys

import numpy as np

from features import FEATURES

GRID_US = 100_000
CUT_US = 8661 + 80 * 60 * 1_000_000
HORIZONS_S = (0.2, 1.0, 5.0)
ALPHA = 1.0


def r2(y, p):
    return float(1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2))


def corr(y, p):
    return float(np.corrcoef(y, p)[0, 1]) if np.std(p) > 0 else 0.0


def main():
    d = np.load(sys.argv[1])
    t, x, mid = d['t'], d['x'], d['mid']
    # The recorder emits every grid point once ready, so index offsets equal time offsets.
    assert np.all(np.diff(t) == GRID_US)
    report = {'samples': int(len(t)), 'features': FEATURES, 'alpha': ALPHA, 'horizons': {}}
    for h in HORIZONS_S:
        steps = round(h * 1_000_000 / GRID_US)
        y = mid[steps:] - mid[:-steps]
        tx, xx = t[:-steps], x[:-steps]
        fit = tx + steps * GRID_US < CUT_US
        test = tx >= CUT_US
        mu, sd = xx[fit].mean(0), xx[fit].std(0)
        sd[sd == 0] = 1.0
        z = (xx - mu) / sd
        zf, yf = z[fit], y[fit]
        ym = yf.mean()
        beta = np.linalg.solve(zf.T @ zf + ALPHA * np.eye(len(FEATURES)), zf.T @ (yf - ym))
        pred = z[test] @ beta + ym
        # Single-feature OLS on qi1 as the rule baseline.
        q = xx[:, 0]
        b1 = np.polyfit(q[fit], yf, 1)
        pq = np.polyval(b1, q[test])
        yt = y[test]
        # Raw-unit linear form for the strategy: pred = intercept + sum(coef_i * x_i).
        coef = beta / sd
        intercept = float(ym - np.sum(coef * mu))
        hit = np.sign(pred) == np.sign(yt)
        nz = yt != 0
        report['horizons'][f'{h}s'] = {
            'n_fit': int(fit.sum()), 'n_test': int(test.sum()),
            'y_test_std_ticks': float(yt.std()), 'y_test_zero_share': float(np.mean(yt == 0)),
            'ridge': {'r2_oos': r2(yt, pred), 'corr_oos': corr(yt, pred), 'r2_fit': r2(yf, zf @ beta + ym),
                      'sign_hit_nonzero': float(hit[nz].mean())},
            'ols_qi1': {'r2_oos': r2(yt, pq), 'corr_oos': corr(yt, pq)},
            'zero': {'r2_oos': r2(yt, np.zeros_like(yt))},
            'standardized_beta': dict(zip(FEATURES, map(float, beta))),
            'raw_coef': dict(zip(FEATURES, map(float, coef))), 'raw_intercept': intercept,
            'pred_test_quantiles': [float(v) for v in np.quantile(pred, [0.01, 0.1, 0.5, 0.9, 0.99])],
            'abs_pred_test_share_over_0.5': float(np.mean(np.abs(pred) > 0.5)),
        }
    json.dump(report, sys.stdout, indent=1)


if __name__ == '__main__':
    main()
