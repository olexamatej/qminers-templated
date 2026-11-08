"""Gated-state dataset from a C003 replay on R3 train (research tool, not a strategy).

    uv run python experiments/r3-20261108-040536z-gated-forecast-fit/gated_dataset.py \
        --tape /tmp/qm_smoke/r3_train.csv --out logs/gated_forecast/r3_train_gated.npz

The tape must contain train rows only (t < 3600 s). The replay is continuous (no fold resets);
every logged quantity except `inv` is computed from market-only book/trade data, so it does
not depend on the account reset policy. Per gated callback (at most one per MIN_GAP_US) we
store the 25 HB features exactly as C003 computes them, the 4 FV components, the FV signal,
C003's gated take forecast t_pred, and a few depth/flow extras. Every callback stores
(t, market mid, spread) for labels.
"""

import argparse
from array import array
from pathlib import Path

import numpy as np

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND)
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / 'strategies/hybrid_mm_r3_regime_fv.py'
HOOK = '        p = self.INTERCEPT\n        for c, xi in zip(self.COEF, x):'
MIN_GAP_US = 10_000
EXTRA = ('d3_bid', 'd3_ask', 'f300_buy', 'f300_sell', 'laf3')


def parent_class():
    src = PARENT.read_text()
    assert src.count(HOOK) == 1
    src = src.replace(HOOK, '        self.last_x = x\n' + HOOK)
    ns = {}
    exec(compile(src, str(PARENT), 'exec'), ns)
    return ns['HybridTakeReplace']


def logger_class(base):
    class GatedLogger(base):
        def __init__(self):
            super().__init__()
            self.last_x = None
            self.cb_t, self.cb_mid, self.cb_spread = array('q'), array('d'), array('i')
            self.rows = array('d')
            self.ncol = None
            self.last_log = -10**18
            self.flow = []          # (t, buys, sells) market-taker lots
            self.fi = 0
            self.fb = self.fs = 0

        def on_order_book_change(self, snapshot, trades):
            now = snapshot.timestamp_us
            buys = sells = 0
            for t in trades:
                if t.taker_owner == 'market':
                    if t.book_side == 'ask':
                        buys += t.quantity
                    else:
                        sells += t.quantity
            if buys or sells:
                self.flow.append((now, buys, sells))
                self.fb += buys
                self.fs += sells
            i = self.fi
            while i < len(self.flow) and self.flow[i][0] <= now - 300_000:
                self.fb -= self.flow[i][1]
                self.fs -= self.flow[i][2]
                i += 1
            if i > 4096:
                del self.flow[:i]
                i = 0
            self.fi = i
            self.last_x = None
            super().on_order_book_change(snapshot, trades)
            b1 = next((o.price for o in snapshot.bids if o.owner == 'market'), 0)
            a1 = next((o.price for o in snapshot.asks if o.owner == 'market'), 0)
            if not b1 or not a1 or a1 <= b1:
                return
            self.cb_t.append(now)
            self.cb_mid.append((a1 + b1) * 0.5)
            self.cb_spread.append(a1 - b1)
            if self.regime != 1 or self.last_x is None or now - self.last_log < MIN_GAP_US:
                return
            self.last_log = now
            d3b = sum(o.quantity for o in snapshot.bids if o.owner == 'market' and o.price >= b1 - 2)
            d3a = sum(o.quantity for o in snapshot.asks if o.owner == 'market' and o.price <= a1 + 2)
            laf = 3.0 * (self.fb / max(d3a, 50) - self.fs / max(d3b, 50))
            laf = max(-6.0, min(6.0, laf))
            t_pred = self.pred + self.fv_signal   # gated take forecast (FV_MODE=3, VT_PRED2 off)
            row = [now, (a1 + b1) * 0.5, a1 - b1, self.inv, t_pred, self.pred, self.fv_signal,
                   *self.last_x, *self.fv_x, d3b, d3a, self.fb, self.fs, laf]
            if self.ncol is None:
                self.ncol = len(row)
            self.rows.extend(row)

    return GatedLogger


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tape', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    base = parent_class()
    strat = logger_class(base)()
    config = SimulationConfig(public_depth=20, max_position=MAX_POSITION,
                              max_potential_position=MAX_POTENTIAL_POSITION,
                              position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                              order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
    result = ExchangeSimulator(strategy=strat, config=config).run(args.tape)
    cols = (['t', 'mid', 'spread', 'inv', 't_pred', 'hb_pred', 'fv_signal']
            + [f'hb_{n}' for n in base.FEATS] + [f'fv_x{k}' for k in range(4)] + list(EXTRA))
    rows = np.frombuffer(strat.rows, dtype=np.float64).reshape(-1, strat.ncol)
    assert rows.shape[1] == len(cols)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(args.out, rows=rows, cols=np.array(cols),
                        cb_t=np.frombuffer(strat.cb_t, dtype=np.int64),
                        cb_mid=np.frombuffer(strat.cb_mid, dtype=np.float64),
                        cb_spread=np.frombuffer(strat.cb_spread, dtype=np.int32))
    print(f'pnl {result.pnl:.2f} gated rows {rows.shape[0]} callbacks {len(strat.cb_t)} -> {args.out}')


if __name__ == '__main__':
    main()
