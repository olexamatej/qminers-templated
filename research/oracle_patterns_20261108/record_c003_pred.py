"""Record C003's forecast (pred, fv_signal) at every public callback of the train prefix (continuous replay).
Output: logs/oracle_patterns/c003_pred.npz with ts, pred, fv (aligned to callback order)."""
import numpy as np
from simulator.main import load_strategy_from_file
from pathlib import Path
from simulator.simulator import ExchangeSimulator, SimulationConfig

s = load_strategy_from_file("strategies/hybrid_mm_r3_regime_fv.py")
T, P, V = [], [], []
orig = s.on_order_book_change
def wrapped(snapshot, trades):
    orig(snapshot, trades)
    T.append(snapshot.timestamp_us); P.append(s.pred); V.append(s.fv_signal)
s.on_order_book_change = wrapped
cfg = SimulationConfig(order_accept_delay_ms=5, public_depth=20, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10000.0)
r = ExchangeSimulator(strategy=s, config=cfg).run(Path("logs/oracle_patterns/train.csv"))
print(r)
np.savez("logs/oracle_patterns/c003_pred.npz", ts=np.array(T), pred=np.array(P), fv=np.array(V))
print(len(T))
