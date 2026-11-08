"""a5 research helper: measure what an aggressive volume burst predicts.

Runs the simulator with a do-nothing recorder strategy (we never send orders, so our own
activity cannot distort the tape), replicates the `_js` burst definition
(sum of taker_owner=='market' trade quantities on one book side in ONE callback >= V,
strictly greater than the opposite side) and reports the forward mid/bid/ask path.

usage: uv run python experiments/.../a5/burst_study.py [start_s end_s]
"""
import json
import sys
from pathlib import Path

from simulator.main import (MAX_POSITION, MAX_POTENTIAL_POSITION, ORDER_ACCEPT_DELAY_MS,
                            POSITION_BREACH_PENALTY_PER_SECOND)
from simulator.simulator import ExchangeSimulator, SimulationConfig, BaseStrategy

assert ExchangeSimulator.__module__ == 'simulator._engine_native'

HORIZONS = [2_000, 5_000, 10_000, 20_000, 50_000, 100_000, 200_000, 500_000, 1_000_000]


class Recorder(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.t = []
        self.mid = []
        self.b1 = []
        self.a1 = []
        self.buy = []
        self.sell = []

    def on_order_book_change(self, snapshot, trades):
        b1 = a1 = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                b1 = o.price
                break
        for o in snapshot.asks:
            if o.owner == 'market':
                a1 = o.price
                break
        if not b1 or not a1 or a1 <= b1:
            return
        buy = sell = 0
        for tr in trades:
            if tr.taker_owner == 'market':
                if tr.book_side == 'ask':
                    buy += tr.quantity
                else:
                    sell += tr.quantity
        self.t.append(snapshot.timestamp_us)
        self.mid.append((a1 + b1) * 0.5)
        self.b1.append(b1)
        self.a1.append(a1)
        self.buy.append(buy)
        self.sell.append(sell)


def main():
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
    b = float(sys.argv[2]) if len(sys.argv) > 2 else 900.0
    strat = Recorder()
    cfg = SimulationConfig(max_position=MAX_POSITION, max_potential_position=MAX_POTENTIAL_POSITION,
                           position_breach_penalty_per_second=POSITION_BREACH_PENALTY_PER_SECOND,
                           order_accept_delay_ms=ORDER_ACCEPT_DELAY_MS)
    ExchangeSimulator(strategy=strat, config=cfg).run(
        Path('data/round3.csv'), start_us=int(a * 1e6) or None, end_us=int(b * 1e6))
    t, mid, b1, a1, buy, sell = (strat.t, strat.mid, strat.b1, strat.a1, strat.buy, strat.sell)
    n = len(t)
    print(f'callbacks {n} window [{a},{b})')

    def fwd(i, h):
        """index of the first callback >= t[i]+h, or -1"""
        lo, hi = i, n
        while lo + 1 < hi:
            m = (lo + hi) // 2
            if t[m] - t[i] <= h:
                lo = m
            else:
                hi = m
        return lo

    for V in (200, 300, 500, 800, 1200, 2000, 3000, 5000):
        for name, sel in (('buy', lambda i: buy[i] >= V and buy[i] > sell[i]),
                          ('sell', lambda i: sell[i] >= V and sell[i] > buy[i])):
            idx = [i for i in range(n) if sel(i)]
            # de-overlap: keep events at least 2 s apart (like a cooldown)
            kept = []
            for i in idx:
                if not kept or t[i] - t[kept[-1]] >= 2_000_000:
                    kept.append(i)
            if not kept:
                print(f'V={V:5d} {name:4s} n=0')
                continue
            row = [f'V={V:5d} {name:4s} n={len(idx):4d}/{len(kept):3d}']
            for h in HORIZONS:
                # signed forward mid move in ticks, positive = continuation of the burst direction
                d = []
                for i in kept:
                    j = fwd(i, h)
                    if j > i:
                        s = 1 if name == 'buy' else -1
                        d.append(s * (mid[j] - mid[i]))
                if d:
                    d.sort()
                    mean = sum(d) / len(d)
                    med = d[len(d) // 2]
                    q1 = d[len(d) // 4]
                    row.append(f'{h/1000:g}ms m{mean:+.2f} md{med:+.2f} q1{q1:+.2f}')
            print(' '.join(row))
        print(flush=True)


main()
