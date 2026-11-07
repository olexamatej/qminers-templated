"""Record-only replay: the strategy's own features every REC_GAP_US plus every mid change; no trading.

usage: record.py <strategy.py> <data.csv> <out.npz> [PARAM=VALUE ...]
"""
import sys, time, json
from pathlib import Path
import numpy as np
from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND, load_strategy_from_file)
from simulator.simulator import ExchangeSimulator, SimulationConfig

strat, data, out = sys.argv[1:4]
s = load_strategy_from_file(strat)
for kv in sys.argv[4:]:
    k, v = kv.split('=', 1)
    assert hasattr(type(s), k), k
    setattr(s, k, json.loads(v))
s.QUOTE = 0
s.TAKE_TH = 0
s.SNIPE = 0
s.start_recording()
cfg = SimulationConfig(public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                       position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                       order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
t0 = time.time()
res = ExchangeSimulator(strategy=s, config=cfg).run(Path(data))
assert res.fills == 0
np.savez_compressed(out, rec=np.array(s.rec, dtype=float), mid=np.array(s.rec_mid, dtype=float),
                    names=np.array(['t', 'mid', 'spread', 'bq', 'aq'] + list(s.FEATURE_NAMES2 if s.FSET == 2 else s.FEATURE_NAMES)))
print('rows', len(s.rec), 'mids', len(s.rec_mid), 'runtime', round(time.time() - t0, 1), s.stats())
