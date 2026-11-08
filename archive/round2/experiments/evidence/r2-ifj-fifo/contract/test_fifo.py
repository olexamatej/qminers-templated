"""Temporary public-API proof; synthetic rows only, no economic tape.
Run in separate processes for native and QMINERS_PYTHON=1.
"""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest

from simulator.models import OrderRequest, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

ROOT = Path(os.environ.get('FIFO_PROOF_ROOT', Path(__file__).resolve().parents[4]))
OUT = Path(os.environ.get('FIFO_PROOF_OUT', '/tmp/ifj-fifo-proof'))
OUT.mkdir(parents=True, exist_ok=True)
TRACES = []


def ahead(views, order_id):
    """Exact same-price lots before a visible ID, including earlier own orders.
    Missing ID -> unknown, never zero. Target price comes from the target view.
    """
    for i, target in enumerate(views):
        if target[0] == order_id:
            return sum(v[2] for v in views[:i] if v[1] == target[1])
    return None


class Probe(BaseStrategy):
    def __init__(self, actions):
        super().__init__()
        self.actions, self.ids, self.public, self.private, self.timeline = actions, {}, [], [], []

    def on_order_book_change(self, snapshot, trades):
        view = lambda orders: [(o.order_id, o.price, o.quantity, o.owner) for o in orders]
        record = {'t': snapshot.timestamp_us, 'B': view(snapshot.bids), 'A': view(snapshot.asks),
                  'trades': [t.model_dump(mode='json') for t in trades]}
        self.public.append(record)
        self.timeline.append(('public', record))
        for action in self.actions.get(len(self.public) - 1, []):
            op, label, *args = action
            if op == 'send':
                side, price, quantity = args
                self.ids[label] = self.send_order(OrderRequest(
                    side=Side(side), price=price, quantity=quantity, order_type=OrderType.LIMIT))
            elif op == 'cancel':
                self.cancel_order(self.ids[label])
            elif op == 'modify':
                self.modify_order(self.ids[label], args[0])
            else:
                raise AssertionError(op)

    def on_private_order_update(self, event):
        record = event.model_dump(mode='json')
        assert self.now_us() == event.timestamp_us
        self.private.append(record)
        self.timeline.append(('private', record))


def insert(t, oid, side, q, p, kind='G'):
    return (t, 'Insert', oid, side, q, p, kind)


def cancel(t, oid='absent'):
    return (t, 'Cancel', oid, '', '', '', '')


def replay(rows, actions):
    probe = Probe(actions)
    cfg = SimulationConfig(order_accept_delay_ms=5, public_depth=20,
                           max_position=100, max_potential_position=1000,
                           position_breach_penalty_per_second=10000)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        path = Path(tmp) / 'synthetic.csv'
        def csvrow(row):
            t, *rest = row
            return ','.join([f'{t // 1000000}.{t % 1000000:06d}', *map(str, rest)])
        path.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n' +
                        '\n'.join(csvrow(row) for row in rows) + '\n')
        engine = ExchangeSimulator(probe, cfg)
        engine.run(path)
    TRACES.append({'rows': rows, 'ids': probe.ids, 'timeline': probe.timeline})
    return probe


class FIFOProof(unittest.TestCase):
    def each_side(self):
        return [('B', 'A', 1), ('A', 'B', -1)]

    def test_backend_and_frozen_parent_identity(self):
        expected = 'simulator.simulator' if os.environ.get('QMINERS_PYTHON') == '1' else 'simulator._engine_native'
        self.assertEqual(ExchangeSimulator.__module__, expected)
        parent = ROOT / 'experiments/r2-20261107-214000z-ifj-fifo/variants/baseline.py'
        self.assertEqual(hashlib.sha256(parent.read_bytes()).hexdigest(),
                         'e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b')
        if expected.endswith('_engine_native'):
            from simulator.native import available
            self.assertTrue(available())  # verifies all recorded native source hashes

    def test_prices_pending_send_and_earlier_own_order(self):
        for side, opp, sign in self.each_side():
            with self.subTest(side=side):
                p = replay([insert(0, 'early', side, 7, 100), insert(0, 'better', side, 11, 100+sign),
                            insert(0, 'opposite', opp, 3, 100+10*sign),
                            insert(4999, 'while_pending', side, 5, 100),
                            insert(5000, 'same_time_row', side, 13, 100)],
                           {2: [('send', 'a', side, 100, 4), ('send', 'b', side, 100, 6)]})
                a, b = p.ids['a'], p.ids['b']
                self.assertIsNone(ahead(p.public[3][side], a))
                self.assertEqual(p.public[4][side], [('better', 100+sign, 11, 'market'),
                    ('early', 100, 7, 'market'), ('while_pending', 100, 5, 'market'),
                    (a, 100, 4, 'user'), (b, 100, 6, 'user'), ('same_time_row', 100, 13, 'market')])
                self.assertEqual(ahead(p.public[4][side], a), 12)
                self.assertEqual(ahead(p.public[4][side], b), 16)
                self.assertEqual([e['timestamp_us'] for e in p.private], [5000, 5000])

    def test_partial_market_then_cancel_then_partial_own(self):
        for side, opp, _ in self.each_side():
            with self.subTest(side=side):
                p = replay([insert(0, 'early', side, 7, 100), insert(5000, 'later', side, 9, 100),
                            insert(6000, 'hit_market', opp, 3, 100, 'F'), cancel(7000, 'early'),
                            insert(8000, 'hit_own', opp, 2, 100, 'F'),
                            insert(9000, 'finish_then_next', opp, 3, 100, 'F')],
                           {0: [('send', 'a', side, 100, 4), ('send', 'b', side, 100, 6)]})
                a, b = p.ids['a'], p.ids['b']
                self.assertEqual(ahead(p.public[1][side], a), 7)
                self.assertEqual(ahead(p.public[2][side], a), 4)
                self.assertEqual(ahead(p.public[3][side], a), 0)
                self.assertEqual(p.public[4][side], [(a,100,2,'user'), (b,100,6,'user'), ('later',100,9,'market')])
                self.assertEqual(ahead(p.public[4][side], b), 2)
                self.assertEqual(p.public[5][side], [(b,100,5,'user'), ('later',100,9,'market')])
                self.assertEqual([t['maker_order_id'] for t in p.public[5]['trades']], [a, b])
                self.assertEqual(ahead(p.public[5][side], b), 0)
                self.assertIsNone(ahead(p.public[5][side], a))

    def test_modify_reduction_preserves_fifo_and_takes_5ms(self):
        for side, opp, _ in self.each_side():
            with self.subTest(side=side):
                p = replay([insert(0, 'early', side, 7, 100), insert(5000, 'later', side, 9, 100),
                            cancel(9999), insert(10000, 'latest', side, 2, 100),
                            insert(11000, 'hit', opp, 12, 100, 'F')],
                           {0: [('send','a',side,100,10), ('send','b',side,100,6)],
                            1: [('modify','a',4)]})
                a, b = p.ids['a'], p.ids['b']
                self.assertEqual(ahead(p.public[2][side], b), 17)
                self.assertEqual(p.public[3][side], [('early',100,7,'market'), (a,100,4,'user'),
                    (b,100,6,'user'), ('later',100,9,'market'), ('latest',100,2,'market')])
                self.assertEqual(ahead(p.public[3][side], b), 11)
                self.assertEqual([(e['timestamp_us'],e['remaining_quantity']) for e in p.private
                                  if e['status']=='modified'], [(10000,4)])
                self.assertEqual([t['maker_order_id'] for t in p.public[4]['trades']], ['early',a,b])
                self.assertEqual(p.public[4][side][0], (b,100,5,'user'))

    def test_cancel_stays_live_until_5ms_and_precedes_due_row(self):
        for side, opp, _ in self.each_side():
            with self.subTest(side=side):
                p = replay([insert(0,'early',side,7,100), insert(5000,'later',side,9,100),
                            cancel(9999), insert(10000,'hit',opp,8,100,'F')],
                           {0:[('send','a',side,100,4),('send','b',side,100,6)], 1:[('cancel','a')]})
                a, b = p.ids['a'], p.ids['b']
                self.assertEqual(ahead(p.public[2][side], b), 11)
                self.assertEqual([(e['timestamp_us'],e['remaining_quantity']) for e in p.private
                                  if e['status']=='canceled'], [(10000,4)])
                self.assertEqual([t['maker_order_id'] for t in p.public[3]['trades']], ['early', b])
                self.assertEqual(p.public[3][side][0], (b,100,5,'user'))
                self.assertIsNone(ahead(p.public[3][side], a))

    def test_cancel_sent_can_still_partially_fill(self):
        for side, opp, _ in self.each_side():
            with self.subTest(side=side):
                p = replay([insert(0,'early',side,1,100), cancel(5000),
                            insert(9999,'hit',opp,3,100,'F'), cancel(10000)],
                           {0:[('send','a',side,100,4),('send','b',side,100,6)], 1:[('cancel','a')]})
                a, b = p.ids['a'], p.ids['b']
                self.assertEqual(p.public[2][side][0], (a,100,2,'user'))
                self.assertEqual(ahead(p.public[2][side], b), 2)
                self.assertEqual([(e['timestamp_us'],e['status'],e['remaining_quantity']) for e in p.private
                    if e['order_id']==a], [(5000,'accepted',4), (9999,'partially_filled',2), (10000,'canceled',2)])
                self.assertEqual(ahead(p.public[3][side], b), 0)

    def test_out_of_depth_is_unknown_and_whole_level_reappears(self):
        for side, _, sign in self.each_side():
            with self.subTest(side=side):
                p = replay([insert(0,'early',side,7,100), insert(5000,'edge19',side,1,100+19*sign),
                            insert(6000,'edge20',side,1,100+20*sign), cancel(7000,'edge20')],
                           {0:[('send','a',side,100,4)]})
                a = p.ids['a']
                self.assertEqual(ahead(p.public[1][side], a), 7)
                self.assertEqual([v[0] for v in p.public[2][side]], ['edge20','edge19'])
                self.assertIsNone(ahead(p.public[2][side], a))
                self.assertEqual(ahead(p.public[3][side], a), 7)
                self.assertFalse(any(e['status']=='canceled' for e in p.private))

    def test_duplicate_timestamps_follow_rows_and_pending_submission_order(self):
        p = replay([insert(0,'z_first','B',2,100), insert(0,'a_second','B',3,100),
                    insert(5000,'z_third','B',5,100), insert(5000,'a_fourth','B',7,100)],
                   {0:[('send','a','B',100,4),('send','b','B',100,6)]})
        a,b = p.ids['a'],p.ids['b']
        self.assertEqual([r['t'] for r in p.public], [0,0,5000,5000])
        self.assertEqual([v[0] for v in p.public[2]['B']], ['z_first','a_second',a,b,'z_third'])
        self.assertEqual([v[0] for v in p.public[3]['B']], ['z_first','a_second',a,b,'z_third','a_fourth'])
        self.assertEqual(ahead(p.public[3]['B'],a),5)
        self.assertEqual(ahead(p.public[3]['B'],b),9)

    def test_sparse_rows_private_activation_has_no_extra_public_callback(self):
        p = replay([insert(0,'early','B',7,100), cancel(10000)], {0:[('send','a','B',100,4)]})
        self.assertEqual([r['t'] for r in p.public], [0,10000])
        self.assertEqual([e['timestamp_us'] for e in p.private], [5000])
        self.assertEqual(ahead(p.public[1]['B'],p.ids['a']),7)

    def test_eof_drain_has_private_acceptance_without_fresh_snapshot(self):
        p = replay([insert(0,'early','B',7,100)], {0:[('send','a','B',100,4)]})
        self.assertEqual(len(p.public),1)
        self.assertIsNone(ahead(p.public[0]['B'],p.ids['a']))
        self.assertEqual([(e['timestamp_us'],e['status']) for e in p.private], [(5000,'accepted')])

    def test_public_price_time_sequence_predicts_actual_makers(self):
        for side,opp,sign in self.each_side():
            with self.subTest(side=side):
                p = replay([insert(0,'better',side,2,100+sign), insert(0,'early',side,3,100),
                            insert(5000,'later',side,6,100), insert(6000,'sweep',opp,11,100,'F')],
                           {1:[('send','a',side,100,4),('send','b',side,100,5)]})
                a,b = p.ids['a'],p.ids['b']
                self.assertEqual(ahead(p.public[2][side], b),7)
                self.assertEqual([(t['maker_order_id'],t['quantity']) for t in p.public[3]['trades']],
                                 [('better',2),('early',3),(a,4),(b,2)])
                self.assertEqual(p.public[3][side],[(b,100,3,'user'),('later',100,6,'market')])


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(FIFOProof)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    backend = 'python' if os.environ.get('QMINERS_PYTHON') == '1' else 'native'
    (OUT / f'{backend}-trace.json').write_text(json.dumps(TRACES,sort_keys=True,indent=2)+'\n')
    raise SystemExit(not result.wasSuccessful())
