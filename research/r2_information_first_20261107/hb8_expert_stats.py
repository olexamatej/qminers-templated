"""Diagnostic (not a benchmark): HB8 built-in expert/forecast statistics per WF scored window on R2 train.

Reads only strategy attributes after the run; no decision changes. SSEs are on the 100 ms sampled
1 s label (mid +1.005 s minus mid +5 ms) that HB8 itself scores online. zero_sse = sum y^2.
"""
import json, sys
from pathlib import Path
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

DATA = Path('data/round2.csv')
FOLDS = [(1350000041, 1800000032), (1800000032, 2250000024), (2250000024, 2700000016),
         (2700000016, 3150000008), (3150000008, 3600000000)]

def one(path, lo, hi):
    cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                           max_potential_position=1000, position_breach_penalty_per_second=10000.)
    s = load_strategy_from_file(path)
    r = ExchangeSimulator(s, cfg).run(DATA, start_us=lo, end_us=hi)
    n = max(1, s.transfer_count)
    st = s.stats()
    return {'window': [lo, hi], 'pnl': r.pnl, 'n_labels': s.transfer_count,
            'zero_mse': s.label_sum2 / n, 'base_mse': s.base_sse / n, 'alt_mse': s.alt_sse / n,
            'used_mse': s.forecast_sse / n,
            'base_r2': 1 - s.base_sse / max(1e-9, s.label_sum2), 'alt_r2': 1 - s.alt_sse / max(1e-9, s.label_sum2),
            'used_r2': 1 - s.forecast_sse / max(1e-9, s.label_sum2),
            'expert_mean_weight': st['expert_mean_weight'], 'expert_active_fraction': st['expert_active_fraction'],
            'takes': st['takes'], 'take_vol': st['take_vol']}

if __name__ == '__main__':
    out = {p: [one(p, lo, hi) for lo, hi in FOLDS] for p in sys.argv[1:]}
    print(json.dumps(out, indent=1))
