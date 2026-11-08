import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, Side
from simulator.strategy import StrategyContext
from client import submit

ROOT = Path(__file__).resolve().parent


def book(thin_side=Side.BUY, timestamp=1_000_000):
    def side_orders(side, touch, sign):
        qty = 30 if side == thin_side else 300
        return [BookOrderView(f'{side}1', side, touch, qty, 'market'),
                BookOrderView(f'{side}2', side, touch + sign*4, 20, 'market'),
                BookOrderView(f'{side}3', side, touch + sign*5, 999, 'market'),
                BookOrderView(f'{side}own', side, touch, 999, 'user')]
    return OrderBookSnapshot(timestamp, side_orders(Side.BUY,100,-1), side_orders(Side.SELL,101,1))


def attach(strategy):
    orders, cancels = [], []
    def send(order):
        orders.append(order.model_dump(mode='json'))
        return str(len(orders))
    strategy._attach_context(StrategyContext(send, cancels.append, lambda *_:None, lambda:1_000_000))
    return orders, cancels


class ExecutionTests(unittest.TestCase):
    def make(self, mode, inventory=0):
        s = load_strategy_from_file(ROOT/'strategy.py')
        s.TG_MODE, s.TG_D5 = mode, 50
        s.VG_TH, s.CAL_MODE, s.TAKE_TH = 0, 0, 0
        s._features = lambda *args: (0., 0.)
        s.inv = inventory
        sent, canceled = attach(s)
        return s, sent, canceled

    def test_cancel_thin_side_and_ignore_user_and_five_tick_boundary(self):
        for side in (Side.BUY, Side.SELL):
            s, sent, _ = self.make(1)
            s.on_order_book_change(book(side), [])
            self.assertEqual([x['side'] for x in sent], [side.opposite.value])

    def test_retreat_one_tick_keeps_opposite_side_at_touch(self):
        for side in (Side.BUY, Side.SELL):
            s, sent, _ = self.make(2)
            s.on_order_book_change(book(side), [])
            self.assertEqual({x['side']:x['price'] for x in sent},
                             {'B':99 if side==Side.BUY else 100, 'A':102 if side==Side.SELL else 101})

    def test_reduce_only_sizes_to_existing_inventory(self):
        for side, inventory in ((Side.BUY,-30),(Side.SELL,30)):
            s, sent, _ = self.make(3, inventory)
            s.on_order_book_change(book(side), [])
            self.assertEqual([x['quantity'] for x in sent if x['side']==side.value], [30])
            s, sent, _ = self.make(3, -inventory)
            s.on_order_book_change(book(side), [])
            self.assertEqual([x for x in sent if x['side']==side.value], [])

    def test_withdrawal_cancels_existing_bid_and_keeps_ask(self):
        s, sent, canceled = self.make(1)
        s.on_order_book_change(book(None), [])
        bid_id = str(next(i+1 for i,x in enumerate(sent) if x['side']=='B'))
        s.on_order_book_change(book(Side.BUY,1_010_000), [])
        self.assertEqual(canceled, [bid_id])

    def test_default_off_matches_incumbent_order_and_cancel_stream(self):
        baseline = load_strategy_from_file(ROOT/'uploads/baseline.py')
        disabled = load_strategy_from_file(ROOT/'uploads/disabled_parity.py')
        a, ac = attach(baseline)
        b, bc = attach(disabled)
        for i, side in enumerate((None, Side.BUY, Side.SELL, None)):
            snapshot = book(side,1_000_000+i*10_000)
            baseline.on_order_book_change(snapshot, [])
            disabled.on_order_book_change(snapshot, [])
        self.assertEqual((a, ac), (b, bc))


class UploadRecoveryTests(unittest.TestCase):
    def fixture(self, root):
        (root/'s.py').write_text('source')
        return dict(name='test',source='s.py',sha256=hashlib.sha256(b'source').hexdigest())

    def test_acknowledged_job_is_reused_without_a_second_post(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cfg=self.fixture(root);effects=[]
            def post(*args):
                effects.append('job');return {'job':'abc'}
            self.assertEqual(submit(root,cfg,'https://unused',post)['job'], 'abc')
            self.assertEqual(submit(root,cfg,'https://unused',post)['job'], 'abc')
            self.assertEqual(effects, ['job'])

    def test_lost_acknowledgement_is_uncertain_and_never_reposted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cfg=self.fixture(root);effects=[]
            def post(*args):
                effects.append('job');raise TimeoutError()
            self.assertEqual(submit(root,cfg,'https://unused',post)['state'], 'uncertain')
            self.assertEqual(submit(root,cfg,'https://unused',post)['state'], 'uncertain')
            self.assertEqual(effects, ['job'])

    def test_process_death_after_effect_preserves_reservation_on_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);cfg=self.fixture(root)
            code='''import os,sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from client import submit
import json
r=Path(sys.argv[2])
def post(*args):
 (r/'effect').write_text('one effect')
 os._exit(17)
submit(r,json.loads(sys.argv[3]),'https://unused',post)
'''
            result=subprocess.run([sys.executable,'-c',code,str(ROOT),str(root),json.dumps(cfg)])
            self.assertEqual(result.returncode,17)
            self.assertEqual((root/'effect').read_text(),'one effect')
            self.assertEqual(submit(root,cfg,'https://unused',lambda *_:self.fail('duplicate POST'))['state'],'reserved')


if __name__ == '__main__':
    unittest.main()
