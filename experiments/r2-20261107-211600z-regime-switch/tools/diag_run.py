"""Observation-only instrumented continuous replay for pnlmax-family strategies (trading unchanged).

usage: diag_run.py <strategy.py> <data.csv> <out.npz> [--params JSON] [--start-us N] [--end-us N]

Records every fill (t, sign, price, qty, kind, inv_before, gated, vol, pred, b1, a1) using the strategy's own order
book (orders[oid] = [sign, price, rem, state, kind]) and a 100 ms state sample (t, b1, a1, inv, gated, vol, pred,
regime) where `regime` is the strategy's optional `regime` attribute (0 if absent). Prints the SimulationResult so
parity with an uninstrumented run can be checked.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.models import OrderStatus
from simulator.simulator import ExchangeSimulator, SimulationConfig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('strategy')
    ap.add_argument('data')
    ap.add_argument('out')
    ap.add_argument('--params', default='{}')
    ap.add_argument('--start-us', type=int, default=None)
    ap.add_argument('--end-us', type=int, default=None)
    a = ap.parse_args()
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    s = load_strategy_from_file(a.strategy)
    for k, v in json.loads(a.params).items():
        assert hasattr(type(s), k), k
        setattr(s, k, v)
    fills = []
    samples = []
    last = [-10**18]
    ob = s.on_order_book_change
    op = s.on_private_order_update
    PART, FILLED = OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED

    def book(snapshot, trades):
        ob(snapshot, trades)
        now = snapshot.timestamp_us
        if now - last[0] >= 100_000:
            last[0] = now
            samples.append((now, s.b1, s.a1, s.inv, 1.0 if getattr(s, 'vg_on', False) else 0.0,
                            getattr(s, 'vol', 0.0), getattr(s, 'pred', 0.0), float(getattr(s, 'regime', 0))))

    def priv(event):
        o = s.orders.get(event.order_id)
        if o is not None and event.status in (PART, FILLED):
            fills.append((event.timestamp_us, o[0], event.fill_price, event.filled_quantity, o[4], s.inv,
                          1.0 if getattr(s, 'vg_on', False) else 0.0, getattr(s, 'vol', 0.0),
                          getattr(s, 'pred', 0.0), s.b1, s.a1, float(getattr(s, 'regime', 0))))
        op(event)

    s.on_order_book_change = book
    s.on_private_order_update = priv
    sim = ExchangeSimulator(strategy=s, config=SimulationConfig(
        public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
        position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
        order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS))
    t0 = time.time()
    res = sim.run(Path(a.data), start_us=a.start_us, end_us=a.end_us)
    pts = sim.pnl_curve(res.pnl)
    np.savez_compressed(a.out, fills=np.array(fills, dtype=float).reshape(-1, 12),
                        samples=np.array(samples, dtype=float).reshape(-1, 8), pnl=np.array(pts, dtype=float))
    r = res.model_dump(mode='json')
    r['runtime_s'] = round(time.time() - t0, 1)
    r['stats'] = s.stats() if hasattr(s, 'stats') else None
    print(json.dumps(r))


if __name__ == '__main__':
    main()
