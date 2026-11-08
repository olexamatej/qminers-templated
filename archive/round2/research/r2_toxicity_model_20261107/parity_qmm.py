"""Flag-off parity: tsl0_vol21_nimp.py with QMM_SRC=0 must equal tsl0_vol21.py; reports QI0/NI deltas too."""
import sys
from pathlib import Path
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
CFG = dict(public_depth=20, order_accept_delay_ms=5, max_position=100, max_potential_position=1000,
           position_breach_penalty_per_second=10000.)

def run(path, start, end, **attrs):
    s = load_strategy_from_file(str(ROOT / path))
    for k, v in attrs.items():
        setattr(s, k, v)
    r = ExchangeSimulator(s, SimulationConfig(**CFG)).run(DATA, start_us=start, end_us=end)
    return round(r.pnl, 6), r.fills, r.traded_volume

assert ExchangeSimulator.__module__ == 'simulator._engine_native'
P = 'experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py'
N = 'experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_vol21_nimp.py'
Q = 'experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_vol21_qi0.py'
for a, b in ((1_800_000_032, 1_900_000_000), (2_700_000_016, 2_800_000_000)):
    base = run(P, a, b); off = run(N, a, b, QMM_SRC=0); ni = run(N, a, b); q0 = run(Q, a, b)
    print(a, 'parent', base, 'nimp_off', off, 'PARITY', base == off, '| nimp_on', ni, '| qi0', q0)
    assert base == off
