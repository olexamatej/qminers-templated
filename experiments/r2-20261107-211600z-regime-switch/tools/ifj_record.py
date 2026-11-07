"""Market-only IFJ feature recording (QUOTE=0, no takes): rows (t, mid, spread, bq, aq, x...) every gap_us.

usage: ifj_record.py <ifj_strategy.py> <data.csv> <out.npy> [gap_us]
"""
import sys
from pathlib import Path

import numpy as np

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig

strat, data, out = sys.argv[1:4]
gap = int(sys.argv[4]) if len(sys.argv) > 4 else 20_000
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
s = load_strategy_from_file(strat)
s.QUOTE = 0
s.TAKE_TH = 0
s.IMPJ_K = 0
s.SNIPE = 0
s.REC_GAP_US = gap
s.start_recording()
sim = ExchangeSimulator(strategy=s, config=SimulationConfig(
    public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
    position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND, order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS))
res = sim.run(Path(data))
a = np.array(s.rec, dtype=float)
np.save(out, a)
print(a.shape, 'fills', res.fills)
