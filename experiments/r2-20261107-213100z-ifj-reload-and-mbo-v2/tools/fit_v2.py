"""Record prefix features on [0, max_s] and fit latency-aligned linear models strictly on [60, 1350) s.

Also computes internal [60, 900) -> [900, 1350) s validation inside the Fold 1 train prefix
so ridge/shrinkage/horizon choices never touch [1350, 3600) s!
"""
import json
import sys
import time
from pathlib import Path
import numpy as np

from simulator.main import (
    MAX_POSITION,
    MAX_POTENTIAL_POSITION,
    ORDER_ACCEPT_DELAY_MS,
    POSITION_BREACH_PENALTY_PER_SECOND,
    load_strategy_from_file,
)
from simulator.simulator import ExchangeSimulator, SimulationConfig


def slice_csv_prefix(csv_path: Path, out_path: Path, end_s: float):
    with csv_path.open('r') as fin, out_path.open('w') as fout:
        header = fin.readline()
        fout.write(header)
        for line in fin:
            if float(line.split(',', 1)[0]) >= end_s:
                break
            fout.write(line)


def record_prefix(strat_path: str, csv_path: str, out_npz: str, end_s: float = 1350.0, **overrides):
    slice_path = Path(out_npz).parent / f'slice_{int(end_s)}s.csv'
    if not slice_path.exists():
        slice_csv_prefix(Path(csv_path), slice_path, end_s=end_s)
    s = load_strategy_from_file(Path(strat_path))
    for k, v in overrides.items():
        setattr(s, k, v)
    s.QUOTE = 0
    s.TAKE_TH = 0
    s.SNIPE = 0
    s.start_recording()
    cfg = SimulationConfig(
        public_depth=20,
        max_position=MAX_POSITION,
        max_potential_position=MAX_POTENTIAL_POSITION,
        position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
        order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS,
    )
    t0 = time.time()
    res = ExchangeSimulator(strategy=s, config=cfg).run(slice_path)
    assert res.fills == 0
    feat_names = list(s.V2_FEATURE_NAMES if s.V2_FEAT else s.FEATURE_NAMES)
    np.savez_compressed(
        out_npz,
        rec=np.array(s.rec, dtype=float),
        mid=np.array(s.rec_mid, dtype=float),
        names=np.array(['t', 'mid', 'spread', 'bq', 'aq'] + feat_names),
    )
    print(f'Recorded {out_npz}: rows={len(s.rec)} mids={len(s.rec_mid)} dt={time.time()-t0:.1f}s stats={s.stats()}')


def fit_ridge(X, y, mask, l2=0.0):
    Xm = X[mask]
    ym = y[mask]
    p = Xm.shape[1]
    A = np.column_stack([Xm, np.ones(len(Xm))])
    G = A.T @ A
    if l2 > 0:
        reg = np.eye(p + 1) * l2
        reg[-1, -1] = 0.0
        G = G + reg
    beta = np.linalg.solve(G, A.T @ ym)
    return beta


def eval_pred(pred, y, mask):
    pm = pred[mask]
    ym = y[mask]
    corr = float(np.corrcoef(pm, ym)[0, 1]) if np.std(pm) > 1e-12 else 0.0
    r2 = float(1.0 - np.var(ym - pm) / np.var(ym))
    out = {'corr': round(corr, 4), 'r2': round(r2, 4)}
    for th in (0.6, 0.9, 1.5):
        mm = mask & (np.abs(pred) > th)
        out[f'n>{th}'] = int(mm.sum())
        out[f'edge>{th}'] = round(float(np.mean(np.sign(pred[mm]) * y[mm])), 3) if mm.any() else None
    return out


def analyze_npz(npz_path: str, out_json: str, fit_end_s: float = 1350.0):
    z = np.load(npz_path)
    rec = z['rec']
    mids = z['mid']
    names = list(z['names'])
    t = rec[:, 0]
    F = names[5:]
    X = rec[:, 5:]
    mt, mv = mids[:, 0], mids[:, 1]

    def mid_at(ts):
        k = np.searchsorted(mt, ts, side='right') - 1
        return mv[np.clip(k, 0, len(mv) - 1)]

    results = {}
    for lat_ms in (0.0, 5.0):
        lat_us = lat_ms * 1000.0
        m0 = mid_at(t + lat_us) if lat_us > 0 else rec[:, 1]
        for H in (0.25, 0.5, 0.75, 1.0):
            y = mid_at(t + H * 1e6) - m0
            sub_tr = (t >= 60e6) & (t + H * 1e6 < 900e6)
            sub_va = (t >= 900e6) & (t + H * 1e6 < fit_end_s * 1e6)
            full_tr = (t >= 60e6) & (t + H * 1e6 < fit_end_s * 1e6)
            for l2 in (0.0, 50.0, 200.0, 800.0):
                b_sub = fit_ridge(X, y, sub_tr, l2=l2)
                p_sub = X @ b_sub[:-1] + b_sub[-1]
                va_metrics = eval_pred(p_sub, y, sub_va)

                b_full = fit_ridge(X, y, full_tr, l2=l2)
                p_full = X @ b_full[:-1] + b_full[-1]
                tr_metrics = eval_pred(p_full, y, full_tr)

                key = f'lat{int(lat_ms)}ms_H{H}_l2{int(l2)}'
                results[key] = {
                    'features': F,
                    'n_fit': int(full_tr.sum()),
                    'inner_val_900_1350': va_metrics,
                    'fit_60_1350': tr_metrics,
                    'coef': [round(float(v), 6) for v in b_full[:-1]],
                    'intercept': round(float(b_full[-1]), 6),
                }
                if l2 in (0.0, 200.0):
                    print(f'{key:24s} inner_val={va_metrics} fit={tr_metrics}')
    Path(out_json).write_text(json.dumps(results, indent=2))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'record':
        strat_p, csv_p, npz_p, end_s = sys.argv[2:6]
        kw = {}
        for item in sys.argv[6:]:
            k, v = item.split('=', 1)
            kw[k] = json.loads(v)
        record_prefix(strat_p, csv_p, npz_p, float(end_s), **kw)
    elif mode == 'fit':
        analyze_npz(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1350.0)
