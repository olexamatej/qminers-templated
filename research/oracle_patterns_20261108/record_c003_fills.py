"""Record every C003 fill with internal state (continuous train replay) for bucketed markout attribution.
Output logs/oracle_patterns/c003_fills.pkl and c003_state.npz (per-callback ts/mid/regime/pred/vol/inv)."""
from pathlib import Path
import numpy as np, pandas as pd
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

s = load_strategy_from_file("strategies/hybrid_mm_r3_regime_fv.py")
s.diag = []
T, P, V, R, VOL, CR = [], [], [], [], [], []
orig = s.on_order_book_change
def wrapped(snapshot, trades):
    orig(snapshot, trades)
    T.append(snapshot.timestamp_us); P.append(s.pred); V.append(s.fv_signal); R.append(s.regime); VOL.append(s.vol); CR.append(s.cal_r)
s.on_order_book_change = wrapped
cfg = SimulationConfig(order_accept_delay_ms=5, public_depth=20, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10000.0)
print(ExchangeSimulator(strategy=s, config=cfg).run(Path("logs/oracle_patterns/train.csv")).pnl)
d = pd.DataFrame(s.diag, columns=["ts", "sign", "price", "qty", "ahead", "pred", "inv_before", "kind", "b1", "a1"])
d.to_pickle("logs/oracle_patterns/c003_fills.pkl")
np.savez("logs/oracle_patterns/c003_state.npz", ts=np.array(T), pred=np.array(P), fv=np.array(V), regime=np.array(R),
         vol=np.array(VOL), cal_r=np.array(CR))
print(len(d), d.kind.value_counts().to_dict())
