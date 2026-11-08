"""Record causal ID gaps on B's actual public feed without changing its orders."""
from collections import deque
import importlib.util
import json
from pathlib import Path
import pickle
import sys

from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gap_base", HERE / "baseline.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def levels(book):
    result = []
    for order in book:
        if order.owner != "market":
            continue
        if result and result[-1][0] == order.price:
            result[-1][1] += order.quantity
        else:
            result.append([order.price, order.quantity])
    return result


class Recorder(module.HybridTakeReplace):
    def __init__(self):
        super().__init__()
        self.diag = []
        self.max_seen = 0
        self.gaps_recent = deque()
        self.quotes_recent = deque()
        self.gaps = []
        self.books = []
        self.mid_path = []
        self.rides = []
        self.capture_until = -1
        self.previous_mid = None
        self.previous_bid = self.previous_ask = 0

    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        known = set()
        fresh = []
        bid = ask = 0
        for sign, book in ((1, snapshot.bids), (-1, snapshot.asks)):
            for order in book:
                if order.owner != "market":
                    continue
                if sign == 1 and not bid:
                    bid = order.price
                elif sign == -1 and not ask:
                    ask = order.price
                oid = int(order.order_id)
                if oid > self.max_seen:
                    known.add(oid)
                    fresh.append((now, sign, order.price, order.quantity))
        for trade in trades:
            if trade.taker_owner == "market":
                oid = int(trade.taker_order_id)
                if oid > self.max_seen:
                    known.add(oid)
            if trade.maker_owner == "market":
                oid = int(trade.maker_order_id)
                if oid > self.max_seen:
                    known.add(oid)
        gap = 0
        if known:
            newest = max(known)
            if self.max_seen:
                gap = newest - self.max_seen - len(known)
            self.max_seen = newest
        self.quotes_recent.extend(fresh)
        while self.quotes_recent and self.quotes_recent[0][0] < now - 100_000:
            self.quotes_recent.popleft()
        while self.gaps_recent and self.gaps_recent[0][0] < now - 50_000:
            self.gaps_recent.popleft()
        if gap:
            self.gaps_recent.append((now, gap))
        count20 = sum(n for t, n in self.gaps_recent if t >= now - 20_000)
        count50 = sum(n for t, n in self.gaps_recent)
        before = self.ride
        super().on_order_book_change(snapshot, trades)
        if not before and self.ride:
            self.rides.append((now, self.ride, self.inv))
        if bid and ask:
            mid = (bid + ask) * 0.5
            if mid != self.previous_mid:
                self.mid_path.append((now, mid))
                self.previous_mid = mid
            if gap:
                self.gaps.append(dict(t=now, gap=gap, n20=count20, n50=count50,
                    bid=bid, ask=ask, inv=self.inv, pred=self.pred,
                    fv=self.fv_signal, r3=self.r3_signal, vol=self.vol,
                    ride_before=before, ride=self.ride, ride_t=self.ride_t,
                    previous_bid=self.previous_bid, previous_ask=self.previous_ask,
                    quotes=list(self.quotes_recent),
                    trades=[(t.timestamp_us, t.book_side, t.quantity, t.price)
                            for t in trades],
                    bids=levels(snapshot.bids), asks=levels(snapshot.asks)))
                if count20 >= 2:
                    self.capture_until = now + 1_000_000
            if now <= self.capture_until:
                self.books.append((now, self.inv, levels(snapshot.bids), levels(snapshot.asks)))
        self.previous_bid, self.previous_ask = bid, ask


assert ExchangeSimulator.__module__ == "simulator._engine_native"
print("attribution: Dominik Huml / gpt-6-astra / xhigh", flush=True)
recorder = Recorder()
config = SimulationConfig(public_depth=20, order_accept_delay_ms=5,
                          max_position=100, max_potential_position=1000,
                          position_breach_penalty_per_second=10000)
result = ExchangeSimulator(recorder, config).run(Path(sys.argv[1]))
out = Path(sys.argv[2])
with out.open("wb") as stream:
    pickle.dump(dict(gaps=recorder.gaps, books=recorder.books, mid=recorder.mid_path,
                     rides=recorder.rides, fills=recorder.diag), stream)
out.with_suffix(".result.json").write_text(json.dumps(result.model_dump(), indent=2))
print(result.model_dump(), flush=True)
print("gaps", len(recorder.gaps), "books", len(recorder.books), flush=True)
