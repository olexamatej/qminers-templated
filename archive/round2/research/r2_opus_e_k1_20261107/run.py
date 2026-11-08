"""Opus E: diagnostic refit replay of k1p.py (K1 file + seeded placebo) on one R2-train window, with read-only
fill/book instrumentation. Not a benchmark; WF/PK fold PnL equality is checked separately (summarize.py).

usage: run.py '<json params>' <wf|pk> <k> <out.json>
params: class-attribute overrides set on the instance (e.g. {"MAX_IMPROVE": 1, "NOFLIP_HI": 0, "PL_P2": 0.3}).
wf: expanding-WF fold k, coefficients hb25-ols-v1 from run a7af836057c5 (identical to the lead WF runs).
pk: purged-K-fold block k, coefficients from the PK run d80db8b68069 (identical fit for every PK candidate).
"""
import json, sys, time
from array import array
from pathlib import Path

import numpy as np

LEAD = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
HERE = Path(__file__).resolve().parent
STRAT = HERE / 'k1p.py'
DATA = LEAD / 'data/round2.csv'
TRAIN_END = 3_600_000_000
WF = [(1350000041, 1800000032), (1800000032, 2250000024), (2250000024, 2700000016),
      (2700000016, 3150000008), (3150000008, 3600000000)]
PK = [(67, 720000053), (720000053, 1440000040), (1440000040, 2160000026), (2160000026, 2880000013),
      (2880000013, 3600000000)]
FIT = {'wf': LEAD / 'experiments/runs/20261107T183344112005Z-a7af836057c5/folds',
       'pk': LEAD / 'experiments/runs/20261107T203420287788Z-d80db8b68069/folds'}
H = (1_000_000, 5_000_000, 30_000_000)

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig


def config():
    return SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                            max_potential_position=1000, position_breach_penalty_per_second=10000.)


def make(params):
    base = type(load_strategy_from_file(str(STRAT)))

    class Rec(base):
        def __init__(self):
            super().__init__()
            self.r_book = array('d')  # t, b1, a1, inv, vhi
            self.r_fill = array('d')  # t, sign, price, qty, kind, inv_before, b1, a1, vhi

        def on_order_book_change(self, snapshot, trades):
            super().on_order_book_change(snapshot, trades)
            self.r_book.extend((snapshot.timestamp_us, self.b1, self.a1, self.inv,
                                1.0 if self.vsum > self.VOL_HI + 1e-9 else 0.0))

        def on_private_order_update(self, event):
            o = self.orders.get(event.order_id)
            if o is not None and event.filled_quantity and event.fill_price is not None:
                self.r_fill.extend((event.timestamp_us, o[0], event.fill_price, event.filled_quantity, o[4],
                                    self.inv, self.b1, self.a1, 1.0 if self.vsum > self.VOL_HI + 1e-9 else 0.0))
            super().on_private_order_update(event)

    s = Rec()
    for k, v in params.items():
        assert hasattr(s, k), k
        setattr(s, k, v)
    return s


def buckets(s):
    book = np.frombuffer(s.r_book, dtype=np.float64).reshape(-1, 5)
    fills = np.frombuffer(s.r_fill, dtype=np.float64).reshape(-1, 9)
    t, b1, a1 = book[:, 0], book[:, 1], book[:, 2]
    ok = (b1 > 0) & (a1 > b1)
    t, mid = t[ok], ((b1 + a1) / 2)[ok]
    ft, fs, fp, fq, fk, finv, fb, fa, fv = fills.T
    sp = fa - fb
    fmid = (fb + fa) / 2
    ix = {h: np.clip(np.searchsorted(t, ft + h, side='right') - 1, 0, len(t) - 1) for h in H}
    passive = fk < 8
    red = fs * finv < 0
    # flip excess: group passive fills by (t, sign); inventory before the group; excess beyond flat
    fx = np.zeros(len(fq))
    i = 0
    n = len(fq)
    while i < n:
        j = i
        while j + 1 < n and ft[j + 1] == ft[i] and fs[j + 1] == fs[i]:
            j += 1
        if passive[i] and fs[i] * finv[i] < 0:
            cap = -fs[i] * finv[i]
            for m in range(i, j + 1):
                take = min(cap, fq[m]) if passive[m] else 0
                cap -= take
                fx[m] = (fq[m] - take) if passive[m] else 0
        i = j + 1

    def row(m, w=None):
        q = fq[m] if w is None else w[m]
        out = {'n': int(m.sum()), 'lots': float(q.sum()),
               'edge0': float(np.sum(fs[m] * q * (fmid[m] - fp[m])))}
        for h in H:
            out[f'mo{h // 1000000}s'] = float(np.sum(fs[m] * q * (mid[ix[h][m]] - fp[m])))
        return out

    cats = {
        'all': np.ones(n, bool), 'take': fk == 8, 'unwind': fk == 9, 'passive': passive,
        'p_s1': passive & (sp == 1), 'p_s2': passive & (sp == 2), 'p_s3p': passive & (sp >= 3),
        'p_s2p': passive & (sp >= 2),
        'p_s2p_improve': passive & (sp >= 2) & (fk == 1), 'p_s2p_touch': passive & (sp >= 2) & (fk == 0),
        'p_s2p_behind': passive & (sp >= 2) & (fk < 0),
        'p_vhi': passive & (fv > 0), 'p_vhi_red': passive & (fv > 0) & red,
        'p_vhi_nonred': passive & (fv > 0) & ~red, 'p_vlo_red': passive & (fv == 0) & red,
    }
    out = {k: row(m) for k, m in cats.items()}
    out['p_vhi_flipx'] = row(passive & (fv > 0) & (fx > 0), fx)
    out['p_flipx'] = row(passive & (fx > 0), fx)
    # time shares (callback-weighted by duration)
    bt = book[:, 0]
    dt = np.diff(np.r_[bt, bt[-1]])
    tot = dt.sum() or 1.0
    out['time'] = {'s2p': float(dt[(book[:, 2] - book[:, 1]) >= 2].sum() / tot),
                   'vhi': float(dt[book[:, 4] > 0].sum() / tot),
                   'abs_inv_100': float(dt[np.abs(book[:, 3]) >= 100].sum() / tot)}
    return out


def main(params, mode, k, out):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    lo, hi = (WF if mode == 'wf' else PK)[k - 1]
    assert hi <= TRAIN_END
    fit = json.loads((FIT[mode] / str(k) / 'fit.json').read_text())
    s = make(params)
    s.COEF = tuple(fit['coef'])
    s.INTERCEPT = fit['intercept']
    sim = ExchangeSimulator(s, config())
    t0 = time.time()
    r = sim.run(DATA, start_us=lo, end_us=hi)
    rt = time.time() - t0
    assert sim.current_ts_us <= TRAIN_END
    res = {'params': params, 'mode': mode, 'k': k, 'window': [lo, hi], 'pnl': r.pnl, 'fills': r.fills,
           'volume': r.traded_volume, 'penalty': r.breach_penalty, 'inventory': r.inventory,
           'engine_final_us': sim.current_ts_us, 'runtime_s': round(rt, 2), 'b': buckets(s)}
    Path(out).write_text(json.dumps(res))
    print(json.dumps({k2: res[k2] for k2 in ('mode', 'k', 'pnl', 'volume', 'runtime_s')}))


if __name__ == '__main__':
    main(json.loads(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4])
