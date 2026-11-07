"""Expanding per-fold refit walk-forward of the insert-fair forecast (local, train only).

1. Record-only replay of the parent on [0, 3600) s (parent tools/record.py semantics, end clipped at train end).
2. Per fold: OLS (parent tools/fit.py recipe, H = 0.5 s, all features + intercept) on rows t >= 60 s and t + H < start_k.
3. Per fold: cold-start replay of [start_k, end_k) with fixed literal coefficients (baseline) and with the refit ones.
Writes results.json next to this file.
"""
import json, re, hashlib
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

HERE = Path(__file__).resolve().parent
DATA = Path('/tmp/qminers-research-main/data/round2.csv')
TRAIN_END = 3_600_000_000
H = 0.5
FOLDS = [[1350000041, 1800000032], [1800000032, 2250000024], [2250000024, 2700000016], [2700000016, 3150000008], [3150000008, 3600000000]]
BASE_PARAMS = {'TAKE_SLIP_TH': 1.5}
SRC = (HERE / 'parent_strategy.py').read_text()


def build(params):
    src = SRC
    for k, v in params.items():
        src, n = re.subn(rf'^    {k} = .*$', f'    {k} = {v!r}', src, count=1, flags=re.M)
        assert n == 1, k
    return src


def instantiate(src):
    ns = {}
    exec(compile(src, 'strategy.py', 'exec'), ns)
    cls = [v for v in ns.values() if isinstance(v, type) and issubclass(v, BaseStrategy) and v is not BaseStrategy][-1]
    return cls()


def config():
    return SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                            position_breach_penalty_per_second=10000, order_accept_delay_ms=5)


def record():
    s = instantiate(build({}))
    s.QUOTE = 0; s.TAKE_TH = 0; s.SNIPE = 0
    s.start_recording()
    res = ExchangeSimulator(strategy=s, config=config()).run(DATA, start_us=67, end_us=TRAIN_END)
    assert res.fills == 0
    return np.array(s.rec, dtype=float), np.array(s.rec_mid, dtype=float), list(s.FEATURE_NAMES)


def fit(rec, mids, end_us):
    t, mid, X = rec[:, 0], rec[:, 1], rec[:, 5:]
    mt, mv = mids[:, 0], mids[:, 1]
    k = np.clip(np.searchsorted(mt, t + H * 1e6, side='right') - 1, 0, len(mv) - 1)
    y = mv[k] - mid
    tr = (t >= 60e6) & (t + H * 1e6 < end_us)
    A = np.column_stack([X, np.ones(len(t))])
    beta = np.linalg.lstsq(A[tr], y[tr], rcond=None)[0]
    return beta, int(tr.sum()), A, y, t


def main():
    rec, mids, names = record()
    base = instantiate(build({}))
    lit = np.array(list(base.COEF) + [base.INTERCEPT])
    out = dict(features=names, H=H, rows=len(rec), parent_sha256=hashlib.sha256(SRC.encode()).hexdigest(),
               base_params=BASE_PARAMS, folds=[])
    for a, b in FOLDS:
        beta, n, A, y, t = fit(rec, mids, a)
        oos = (t >= a) & (t + H * 1e6 < b)
        corr = lambda w: float(np.corrcoef(A[oos] @ w, y[oos])[0, 1])
        row = dict(window=[a, b], n_fit=n, max_abs_coef_diff_vs_literal=float(np.abs(beta - lit).max()),
                   corr_oos_literal=corr(lit), corr_oos_refit=corr(beta),
                   coef=[round(float(x), 6) for x in beta[:-1]], intercept=round(float(beta[-1]), 6))
        for label, params in (('fixed', BASE_PARAMS), ('refit', dict(BASE_PARAMS, COEF=tuple(row['coef']), INTERCEPT=row['intercept']))):
            src = build(params)
            r = ExchangeSimulator(strategy=instantiate(src), config=config()).run(DATA, start_us=a, end_us=b)
            row[label] = dict(pnl=r.pnl, penalty=r.breach_penalty if hasattr(r, 'breach_penalty') else None,
                              fills=r.fills, sha256=hashlib.sha256(src.encode()).hexdigest())
        out['folds'].append(row)
        print(json.dumps({k: v for k, v in row.items() if k not in ('coef',)}), flush=True)
    f, r = [x['fixed']['pnl'] for x in out['folds']], [x['refit']['pnl'] for x in out['folds']]
    out['summary'] = dict(fixed=sum(f), refit=sum(r), delta=sum(r) - sum(f),
                          paired_wins_2_5=sum(b > a for a, b in zip(f[1:], r[1:])))
    print(out['summary'])
    (HERE / 'results.json').write_text(json.dumps(out, indent=2) + '\n')


if __name__ == '__main__':
    main()
