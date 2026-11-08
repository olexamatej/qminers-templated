import csv
import random
import tempfile
import unittest
from pathlib import Path

from max_gain import CONFIG, MAKER, TAKER, backward, replay_tape, solve
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']


def write(root, rows):
    path = Path(root) / 'tape.csv'
    with path.open('w', newline='') as stream:
        csv.writer(stream).writerows([HEADER] + rows)
    return path


class Recorder(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.tops = []
        self.last = None

    def on_order_book_change(self, snapshot, trades):
        self.tops.append((snapshot.bids[0].price if snapshot.bids else -1,
                          snapshot.asks[0].price if snapshot.asks else -1))
        self.last = snapshot


class MaxGainTests(unittest.TestCase):
    def test_replay_matches_simulator_book(self):
        rng = random.Random(7)
        rows, live, t = [], [], 0.0
        for n in range(3000):
            t += rng.choice([0.0, 0.0005, 0.002, 0.01])
            if live and rng.random() < 0.35:
                rows.append([f'{t:.6f}', 'Cancel', live.pop(rng.randrange(len(live))), '', '', '', ''])
                continue
            side = rng.choice('AB')
            price = rng.randint(96, 104) + (1 if side == 'A' else -1)
            life = 'F' if rng.random() < 0.15 else 'G'
            rows.append([f'{t:.6f}', 'Insert', str(n), side, rng.randint(1, 40), price, life])
            if life == 'G':
                live.append(str(n))
        with tempfile.TemporaryDirectory() as root:
            path = write(root, rows)
            tape = replay_tape(path)
            rec = Recorder()
            ExchangeSimulator(rec, SimulationConfig(**CONFIG)).run(path)
        self.assertEqual(list(zip(tape['best_bid'].tolist(), tape['best_ask'].tolist())), rec.tops)
        for side, views in (('bids', rec.last.bids), ('asks', rec.last.asks)):
            levels = {}
            for o in views:
                levels[o.price] = levels.get(o.price, 0) + o.quantity
            self.assertEqual(tape['final'][side][:len(levels)], list(levels.items())[:len(tape['final'][side])])

    def test_dense_ioc_slots_add_timing_without_changing_market_replay(self):
        rows = [["0.000000", "Insert", "b", "B", 100, 99, "G"],
                ["0.001000", "Insert", "a", "A", 100, 101, "G"]]
        rows += [[f"{i / 100:.6f}", "Insert", f"deep{i}", "B", 10, 98, "G"]
                 for i in range(1, 6)]
        with tempfile.TemporaryDirectory() as root:
            path = write(root, rows)
            ordinary = replay_tape(path)
            dense = replay_tape(path, dense_windows=[(0, 50000)])
        self.assertGreater(len(dense['taker_slots']), len(ordinary['taker_slots']))
        self.assertEqual(dense['final'], ordinary['final'])
        self.assertEqual(dense['best_bid'].tolist(), ordinary['best_bid'].tolist())
        self.assertEqual(dense['maker_opps'], ordinary['maker_opps'])
        for i, callback, _, _ in dense['taker_slots']:
            activation = dense['T'][callback] + 5000
            self.assertGreater(activation, dense['T'][i - 1])
            self.assertLessEqual(activation, dense['T'][i])

    def test_dp_matches_brute_force(self):
        L = 3
        ops = [(0, TAKER, (0, [(99, 2), (98, 5)], [(101, 1), (103, 4)])),
               (1, MAKER, (-1, [(104, 2, 0, 0, 0, []), (102, 3, 0, 0, 0, [])], 0)),
               (2, TAKER, (0, [(97, 4)], [(98, 1), (100, 6)])),
               (3, MAKER, (1, [(96, 5, 0, 0, 0, [])], 0))]
        final = dict(bids=[(99, 2), (95, 10)], asks=[(101, 10)], last_trade=100)
        store = backward(ops, final, L)

        def take_options(bids, asks, inv):
            yield 0, 0
            for sign, levels in ((1, asks), (-1, bids)):
                lots = [p for p, q in levels for _ in range(q)]
                for q in range(1, len(lots) + 1):
                    if -L <= inv + sign * q <= L:
                        yield sign * q, -sign * sum(lots[:q])

        def best(j, inv):
            if j == len(ops):
                return int(store[len(ops)][inv + L])
            _, kind, data = ops[j]
            if kind == TAKER:
                return max(cash + best(j + 1, inv + q) for q, cash in take_options(data[1], data[2], inv))
            side, alts, _ = data
            outs = [best(j + 1, inv)]
            for p, R, *_ in alts:
                for x in range(1, R + 1):
                    if -L <= inv + side * x <= L:
                        outs.append(-side * p * x + best(j + 1, inv + side * x))
            return max(outs)

        for inv in range(-L, L + 1):
            self.assertEqual(int(store[0][inv + L]), best(0, inv), inv)

    def test_oracle_earns_known_optimum_in_simulator(self):
        # Spread 99/101, a 10-lot buyer arrives, then the market drops to 90/91.
        # Best: sell 90 into the 99 bid, rest 10 inside the spread at 100 for the buyer,
        # cover 100 at 91 in the final sweep: 90*99 + 10*100 - 100*91 = 810.
        rows = [['0.000000', 'Insert', 'b1', 'B', 100, 99, 'G'],
                ['0.000001', 'Insert', 'a1', 'A', 100, 101, 'G'],
                ['1.000000', 'Insert', 't1', 'B', 10, 101, 'F'],
                ['2.000000', 'Cancel', 'b1', '', '', '', ''],
                ['2.000001', 'Cancel', 'a1', '', '', '', ''],
                ['2.000002', 'Insert', 'b2', 'B', 100, 90, 'G'],
                ['2.000003', 'Insert', 'a2', 'A', 100, 91, 'G']]
        with tempfile.TemporaryDirectory() as root:
            best, history, _ = solve(write(root, rows), iterations=1, L=100, log=lambda m: None)
        self.assertEqual(history[0]['planning_value'], 810)
        self.assertEqual(best['result']['pnl'], 810)
        self.assertEqual(best['result']['inventory'], -100)
        self.assertEqual(best['result']['breach_penalty'], 0)


if __name__ == '__main__':
    unittest.main()
