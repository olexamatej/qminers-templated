"""Shadow C003: same code, but orders never reach the exchange (send/cancel are no-ops, order book of the
strategy is cleared after each callback). Its features therefore see the market-only tape without our own impact.
Records pred, fv, vol, regime per callback -> logs/fresh_shadow_state.npz (rows align with c003_state.npz)."""
from pathlib import Path
import itertools
import numpy as np
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

s = load_strategy_from_file('strategies/hybrid_mm_r3_regime_fv.py')
ctr = itertools.count()
s.send_order = lambda req: f'x{next(ctr)}'
s.cancel_order = lambda oid: None
T, P, V, R, VOL = [], [], [], [], []
orig = s.on_order_book_change
def wrapped(snapshot, trades):
    orig(snapshot, trades)
    s.orders.clear()
    T.append(snapshot.timestamp_us); P.append(s.pred); V.append(s.fv_signal); R.append(s.regime); VOL.append(s.vol)
s.on_order_book_change = wrapped
cfg = SimulationConfig(order_accept_delay_ms=5, public_depth=20, max_position=100, max_potential_position=1000,
                       position_breach_penalty_per_second=10000.0)
print(ExchangeSimulator(strategy=s, config=cfg).run(Path('logs/oracle_patterns/train.csv')).pnl)
np.savez('logs/fresh_shadow_state.npz', ts=np.array(T), pred=np.array(P), fv=np.array(V), regime=np.array(R), vol=np.array(VOL))
print(len(T))
