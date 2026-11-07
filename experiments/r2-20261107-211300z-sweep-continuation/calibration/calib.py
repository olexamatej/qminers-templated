"""Calibration of aggressive-flow statistics on [67,1350)s (fold-1 fit prefix only). No-trade observer."""
import numpy as np
from pathlib import Path
from simulator.simulator import ExchangeSimulator
from simulator.simulator import SimulationConfig
from simulator.strategy import BaseStrategy

class Obs(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = []  # (t, mid, aggr_buy_q, aggr_sell_q, span)
    def on_order_book_change(self, s, trades):
        if not s.bids or not s.asks: return
        bq = sq = 0; lo = hi = None
        for t in trades:
            if t.taker_owner != 'market': continue
            if t.book_side == 'ask': bq += t.quantity
            else: sq += t.quantity
            lo = t.price if lo is None or t.price < lo else lo
            hi = t.price if hi is None or t.price > hi else hi
        self.rows.append((s.timestamp_us, (s.bids[0].price + s.asks[0].price) / 2, bq, sq, 0 if lo is None else hi - lo))
    def on_private_order_update(self, e): pass

cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10000, order_accept_delay_ms=5)
st = Obs()
ExchangeSimulator(strategy=st, config=cfg).run(Path('data/round2.csv'), start_us=67, end_us=1_350_000_000)
a = np.array(st.rows, dtype=float)
np.save(Path(__file__).with_name('calib.npy'), a)
t, mid, b, s, sp = a.T
q = b + s
print('callbacks', len(a), 'with trades', (q > 0).sum())
print('per-callback aggr qty (nonzero) quantiles 50/90/99/99.9:', np.percentile(q[q > 0], [50, 90, 99, 99.9]))
print('span ticks distribution (nonzero trades):', {k: int((sp[q > 0] == k).sum()) for k in range(6)}, '>=6', int((sp >= 6).sum()))
# 1s bucketed volume
sec = (t // 1_000_000).astype(int)
vol1 = np.bincount(sec - sec.min(), weights=q)
print('1s aggr volume quantiles 50/90/99/99.9:', np.percentile(vol1, [50, 90, 99, 99.9]), 'mean', vol1.mean())
# 1s mid change |dm| vs volume in same and previous second (lead check)
m1 = np.full(len(vol1), np.nan)
for i, (tt, mm) in enumerate(zip(sec - sec.min(), mid)): m1[tt] = mm
m1 = __import__('pandas').Series(m1).ffill().values
dm = np.abs(np.diff(m1, prepend=m1[0]))
for lag in (0, 1, 2):
    x = vol1[:len(vol1) - lag]; y = dm[lag:]
    print(f'corr(vol_t, |dm|_t+{lag})', np.corrcoef(x, y)[0, 1])
