"""Log every send (t, side, price, qty, type) and every private event for a strategy run. usage: audit_send.py <strategy> <start_s> <end_s> <out.npz>"""
import sys, array
from pathlib import Path
import numpy as np
from simulator.main import load_strategy_from_file, MAX_POSITION, MAX_POTENTIAL_POSITION, POSITION_BREACH_PENALTY_PER_SECOND, ORDER_ACCEPT_DELAY_MS
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.models import OrderType, Side
path, a, b, out = sys.argv[1], int(float(sys.argv[2]) * 1e6), int(float(sys.argv[3]) * 1e6), sys.argv[4]
base = type(load_strategy_from_file(path))
S, E = [], []
class W(base):
    def send_order(self, order):
        oid = super().send_order(order)
        S.append((int(oid.lstrip('u')), self.now_us(), 1 if order.side == Side.BUY else -1, order.price, order.quantity, 1 if order.order_type == OrderType.IOC else 0))
        return oid
    def on_private_order_update(self, event):
        E.append((int(event.order_id.lstrip('u')), event.timestamp_us, event.status.value, event.filled_quantity, event.fill_price or 0))
        super().on_private_order_update(event)
s = W()
cfg = SimulationConfig(public_depth=20, max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION, position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND, order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS, show_progress=False)
r = ExchangeSimulator(strategy=s, config=cfg).run(Path('data/round3.csv'), start_us=a or None, end_us=b)
st = {'accepted': 0, 'partially_filled': 1, 'filled': 2, 'modified': 3, 'canceled': 4, 'rejected': 5}
np.savez_compressed(out, sends=np.array(S, dtype=np.int64), events=np.array([(o, t, st[x], q, p) for o, t, x, q, p in E], dtype=np.int64), pnl=r.pnl)
print(r.pnl, len(S), len(E))
