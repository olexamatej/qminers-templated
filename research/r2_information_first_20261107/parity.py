"""S2: HB8 with USE_R/USE_U off must reproduce HB5 exactly on a Round 2 train window."""
import json, sys, time
from pathlib import Path
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

DATA = Path('data/round2.csv')
TRAIN_END = 3_600_000_000

def run(path, start, end):
    assert end <= TRAIN_END
    cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                           max_potential_position=1000, position_breach_penalty_per_second=10000.)
    sim = ExchangeSimulator(load_strategy_from_file(path), cfg)
    t = time.time()
    r = sim.run(DATA, start_us=start, end_us=end).model_dump()
    r['runtime_s'] = round(time.time() - t, 2)
    r['backend'] = ExchangeSimulator.__module__
    return r

if __name__ == '__main__':
    start, end = int(sys.argv[1]), int(sys.argv[2])
    out = {p: run(p, start, end) for p in sys.argv[3:]}
    print(json.dumps(out, indent=1))
