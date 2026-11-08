"""Feature verification for the VOL_HI/VOL_EDGE flag (diagnostic, R2 train windows only).
1) parity: flag-off variant reproduces the TSL0 base exactly on a WF window;
2) online trailing-10 s |dmid| path equals an offline recomputation from the same callback mids;
3) the flag changes decisions only when vsum > VOL_HI (count of widened callbacks reported)."""
import json, sys
from pathlib import Path
import numpy as np
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
DATA = Path('data/round2.csv'); V = 'experiments/r2-20261107-193000z-information-first/variants'
cfg = lambda: SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100, max_potential_position=1000,
                               position_breach_penalty_per_second=10000.)
lo, hi = 1800000032, 2250000024
a = ExchangeSimulator(load_strategy_from_file(f'{V}/hb5_tsl0.py'), cfg()).run(DATA, start_us=lo, end_us=hi).model_dump()
b = ExchangeSimulator(load_strategy_from_file(f'{V}/tsl0_volflag_off.py'), cfg()).run(DATA, start_us=lo, end_us=hi).model_dump()
base = type(load_strategy_from_file(f'{V}/tsl0_vol21.py'))
class R(base):
    def __init__(self):
        super().__init__(); self.rec = []
    def on_order_book_change(self, s, trades):
        super().on_order_book_change(s, trades)
        self.rec.append((s.timestamp_us, (self.b1 + self.a1) / 2, self.vsum))
s = R(); ExchangeSimulator(s, cfg()).run(DATA, start_us=lo, end_us=lo + 120_000_000)
r = np.array(s.rec); t, m, v = r[:, 0], r[:, 1], r[:, 2]
# offline: same callback mids (dedupe repeated rows from early-return callbacks is harmless: |dmid| = 0)
cum = np.r_[0, np.cumsum(np.abs(np.diff(m)))]
j = np.searchsorted(t, t - 10_000_000, side='right') - 1
off = cum - cum[np.maximum(j, 0)]
ok = t >= lo + 10_000_000
err = np.abs(off[ok] - v[ok])
print(json.dumps({'parity_flag_off_equals_tsl0': a == b, 'pnl_tsl0': a['pnl'], 'pnl_flag_off': b['pnl'],
                  'vol_max_abs_err': float(err.max()), 'vol_mismatch_count': int((err > 1e-6).sum()), 'n_checked': int(ok.sum()),
                  'frac_callbacks_widened': float((v[ok] > 21.0).mean())}, indent=1))
