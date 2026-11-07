"""Recording-only strategy for sweep analysis (tools use only, not a candidate).

Samples the market touch and aggregates market-initiated trades per callback into parallel lists.
No orders are sent, so the tape is unaffected.
"""
from simulator.models import OrderBookSnapshot, Trade
from simulator.strategy import BaseStrategy


class SweepRecorder(BaseStrategy):
    def __init__(self) -> None:
        super().__init__()
        self.ts = []
        self.b1 = []
        self.a1 = []
        self.bq = []
        self.aq = []
        # aggressive buys (trades resting on the bid side taken from asks): vol, levels, price range
        self.bvol = []
        self.blvl = []
        self.bmin = []
        self.bmax = []
        # aggressive sells (trades resting on the ask side, hit bids)
        self.svol = []
        self.slvl = []
        self.smin = []
        self.smax = []

    def on_order_book_change(self, snapshot, trades):
        b1 = a1 = 0
        bq = aq = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                if b1 == 0:
                    b1 = o.price
                if o.price == b1:
                    bq += o.quantity
                else:
                    break
        for o in snapshot.asks:
            if o.owner == 'market':
                if a1 == 0:
                    a1 = o.price
                if o.price == a1:
                    aq += o.quantity
                else:
                    break
        self.ts.append(snapshot.timestamp_us)
        self.b1.append(b1)
        self.a1.append(a1)
        self.bq.append(bq)
        self.aq.append(aq)
        bvol = svol = 0
        bset = set()
        sset = set()
        bmin = bmax = smin = smax = 0
        for t in trades:
            if t.taker_owner != 'market':
                continue
            if t.book_side == 'ask':  # aggressive buy
                bvol += t.quantity
                bset.add(t.price)
                if bmin == 0 or t.price < bmin:
                    bmin = t.price
                if t.price > bmax:
                    bmax = t.price
            else:  # aggressive sell
                svol += t.quantity
                sset.add(t.price)
                if smin == 0 or t.price < smin:
                    smin = t.price
                if t.price > smax:
                    smax = t.price
        self.bvol.append(bvol)
        self.blvl.append(len(bset))
        self.bmin.append(bmin)
        self.bmax.append(bmax)
        self.svol.append(svol)
        self.slvl.append(len(sset))
        self.smin.append(smin)
        self.smax.append(smax)
