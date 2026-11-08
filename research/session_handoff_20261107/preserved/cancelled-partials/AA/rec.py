"""Run a strategy (default HB6) on a window with fill diag + per-event state recording. Research only."""
import sys, json
sys.path.insert(0, '/home/dev/projects/personal/qm-mmpush')
import numpy as np
from pathlib import Path
from simulator import main as cli
from simulator.simulator import ExchangeSimulator, SimulationConfig
import os
DATA = Path(os.environ.get('PUSH1M_DATA', '/home/dev/projects/personal/qm-mmpush/data/snapshots/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.csv'))
S = 1_000_000
strat_path, start, end, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
params = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
lat = float(sys.argv[6]) if len(sys.argv) > 6 else cli.ORDER_ACCEPT_DELAY_MS
if 'PUSH1M_DATA' not in os.environ:
    assert end <= 7200
base = cli.load_strategy_from_file(Path(strat_path))
cls = base.__class__
class Rec(cls):
    def __init__(self):
        super().__init__()
        self.diag = []
        self.ev = []
        self.TRACK_AHEAD = True
    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        bt = st_ = um = 0
        tpmax = 0; tpmin = 10**9
        for t in trades:
            if t.taker_owner == 'market':
                if t.book_side == 'ask':
                    bt += t.quantity
                else:
                    st_ += t.quantity
                if t.maker_owner == 'user':
                    um += t.quantity
                if t.price > tpmax: tpmax = t.price
                if t.price < tpmin: tpmin = t.price
        super().on_order_book_change(snapshot, trades)
        b1 = bq = bq2 = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                if b1 == 0: b1 = o.price
                if o.price == b1: bq += o.quantity
                elif o.price == b1 - 1: bq2 += o.quantity
                else: break
        a1 = aq = aq2 = 0
        for o in snapshot.asks:
            if o.owner == 'market':
                if a1 == 0: a1 = o.price
                if o.price == a1: aq += o.quantity
                elif o.price == a1 + 1: aq2 += o.quantity
                else: break
        # our resting orders (accepted, not cancel-sent): best price, qty there, min ahead
        bb = ba = 0; bbq = baq = 0; bah = aah = -1
        for oid, o in self.orders.items():
            if o[3] != 1 or o[4] == 8 or o[4] == 9:
                continue
            if o[0] > 0:
                if o[1] > bb: bb = o[1]; bbq = 0; bah = 10**9
                if o[1] == bb:
                    bbq += o[2]; a = self.ahead.get(oid, -1)
                    if 0 <= a < bah: bah = a
            else:
                if ba == 0 or o[1] < ba: ba = o[1]; baq = 0; aah = 10**9
                if o[1] == ba:
                    baq += o[2]; a = self.ahead.get(oid, -1)
                    if 0 <= a < aah: aah = a
        self.ev.append((now, b1, a1, bq, aq, bq2, aq2, self.pred, self.inv, bb, bbq, bah, ba, baq, aah,
                        bt, st_, um, tpmax, tpmin if tpmin < 10**9 else 0, self.last_chg_us))
st = Rec()
for k, v in params.items():
    setattr(st, k, v)
config = SimulationConfig(public_depth=20, max_position=cli.MAX_POSITION, max_potential_position=cli.MAX_POTENTIAL_POSITION,
    position_breach_penalty_per_second=cli.POSITION_BREACH_PENALTY_PER_SECOND, order_accept_delay_ms=lat)
sim = ExchangeSimulator(strategy=st, config=config)
r = sim.run(DATA, start_us=int(start*S) if start > 0 else None, end_us=int(end*S))
print(out, r.pnl, r.breach_penalty, r.traded_volume, type(sim).__module__, st.stats(), flush=True)
np.savez_compressed(out, diag=np.array(st.diag, float), ev=np.array(st.ev, np.int64) if False else np.array(st.ev, float),
                    curve=np.array(sim.pnl_curve(r.pnl)), pnl=r.pnl, pen=r.breach_penalty)
