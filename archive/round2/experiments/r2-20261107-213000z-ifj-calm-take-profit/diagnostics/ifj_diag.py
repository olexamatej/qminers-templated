"""Fill attribution of the IFJ strategy on the 5 WF scored windows (cold start each; fixed [0,1350)s coefficients)."""
import sys, pickle
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
from simulator.models import OrderStatus

src = Path(sys.argv[1]).read_text()
ns = {}
exec(compile(src, sys.argv[1], 'exec'), ns)
Base = [v for v in ns.values() if isinstance(v, type) and issubclass(v, BaseStrategy) and v is not BaseStrategy][-1]

class Rec(Base):
    def __init__(self):
        super().__init__()
        self.fills = []
        self.cb = []
    def on_order_book_change(self, snapshot, trades):
        super().on_order_book_change(snapshot, trades)
        if self.b1 and self.a1:
            self.cb.append((snapshot.timestamp_us, (self.b1 + self.a1) / 2, self.a1 - self.b1, self.vol,
                            1 if self.gated else 0, self.inv, self.pred))
    def on_private_order_update(self, event):
        o = self.orders.get(event.order_id)
        if o is not None and event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            self.fills.append((event.timestamp_us, o[0], event.fill_price, event.filled_quantity, o[4],
                               self.inv, self.pred, 1 if self.gated else 0, self.vol, self.b1, self.a1))
        super().on_private_order_update(event)

folds = [[1350000041, 1800000032], [1800000032, 2250000024], [2250000024, 2700000016], [2700000016, 3150000008], [3150000008, 3600000000]]
out = []
for a, b in folds:
    cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                           position_breach_penalty_per_second=10000, order_accept_delay_ms=5)
    st = Rec()
    r = ExchangeSimulator(strategy=st, config=cfg).run(Path('/tmp/qminers-research-main/data/round2.csv'), start_us=a, end_us=b)
    out.append(dict(window=(a, b), pnl=r.pnl, penalty=r.breach_penalty if hasattr(r, 'breach_penalty') else None,
                    cb=np.array(st.cb), fills=np.array(st.fills, dtype=float)))
    print(a, b, 'pnl', r.pnl, 'fills', len(st.fills), st.stats(), flush=True)
pickle.dump(out, open(sys.argv[2], 'wb'))
