"""Instrumented native replay of a candidate on R3 train -> per-callback book features + strategy state.

uv run python research/r3_preevent_20261108/scripts/record.py <c003|c006> <train.csv> <out.npz>

<train.csv> must hold only rows with t < 3600 s. Book features use market orders only (as the
strategies do) and only what the public callback exposes: the 20-tick snapshot and `trades`.
Cancel proxy = visible market quantity that disappeared from a price still inside both snapshots,
minus what traded on that side in the same callback.
"""
import sys
from pathlib import Path

import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig

MODULES = {
    'c003': 'strategies.hybrid_mm_r3_regime_fv',
    'c006': 'strategies.hybrid_mm_r3_regime_fv_dmr',
}
COLS = ('t', 'bid', 'ask', 'bq1', 'aq1', 'bd3', 'ad3', 'bd20', 'ad20', 'nb', 'na',
        'tvol', 'tsv', 'ntr', 'bcan', 'acan', 'bins', 'ains',
        'pred', 'fv', 'regime', 'inv', 'ubid', 'uask', 'ubq', 'uaq')


def recorder(base):
    class Rec(base):
        def __init__(self):
            super().__init__()
            self.rows = []
            self.prev = ({}, {})  # oid -> (price, qty) per side

        def on_order_book_change(self, snapshot, trades):
            super().on_order_book_change(snapshot, trades)
            row = [snapshot.timestamp_us]
            ubid = uask = ubq = uaq = 0
            cur = ({}, {})
            feats = []
            for k, side in enumerate((snapshot.bids, snapshot.asks)):
                best = q1 = d3 = d20 = n = 0
                levels = 0
                last = None
                d = cur[k]
                for o in side:
                    if o.owner != 'market':
                        if k == 0:
                            ubid = max(ubid, o.price); ubq += o.quantity
                        else:
                            uask = o.price if uask == 0 else min(uask, o.price); uaq += o.quantity
                        continue
                    d[o.order_id] = (o.price, o.quantity)
                    if o.price != last:
                        levels += 1; last = o.price
                        if best == 0:
                            best = o.price
                    if levels == 1:
                        q1 += o.quantity
                    if levels <= 3:
                        d3 += o.quantity
                    d20 += o.quantity
                    n += 1
                feats.append((best, q1, d3, d20, n))
            (b, bq1, bd3, bd20, nb), (a, aq1, ad3, ad20, na) = feats
            tvol = tsv = 0
            hit = [0, 0]  # traded qty resting on bid / ask
            for tr in trades:
                tvol += tr.quantity
                if tr.book_side == 'ask':
                    tsv += tr.quantity; hit[1] += tr.quantity
                else:
                    tsv -= tr.quantity; hit[0] += tr.quantity
            can = [0, 0]; ins = [0, 0]
            for k in (0, 1):
                prv, now = self.prev[k], cur[k]
                if prv and now:
                    pmin = min(p for p, _ in now.values()); pmax = max(p for p, _ in now.values())
                    gone = 0
                    for oid, (p, q) in prv.items():
                        if pmin <= p <= pmax:
                            nq = now.get(oid)
                            gone += q if nq is None else max(0, q - nq[1])
                    can[k] = max(0, gone - hit[k])
                    ins[k] = sum(q for oid, (p, q) in now.items() if oid not in prv)
            self.prev = cur
            row += [b, a, bq1, aq1, bd3, ad3, bd20, ad20, nb, na, tvol, tsv, len(trades),
                    can[0], can[1], ins[0], ins[1],
                    self.pred, self.fv_signal, self.regime, self.inv, ubid, uask, ubq, uaq]
            self.rows.append(row)
    return Rec


def main(name, src, out):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    mod = __import__(MODULES[name], fromlist=['HybridTakeReplace'])
    rec = recorder(mod.HybridTakeReplace)()
    sim = ExchangeSimulator(rec, SimulationConfig(
        order_accept_delay_ms=5, public_depth=20, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10000))
    res = sim.run(Path(src))
    print(name, res.pnl if hasattr(res, 'pnl') else res)
    a = np.array(rec.rows, dtype=np.float64)
    np.savez_compressed(out, **{c: a[:, i] for i, c in enumerate(COLS)})


if __name__ == '__main__':
    main(*sys.argv[1:])
