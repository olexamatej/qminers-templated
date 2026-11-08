"""D2 implementation checks; cold native train windows, not research evaluation."""
import importlib.util
from pathlib import Path
import pytest
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.models import OrderStatus

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT / 'experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py'
VARIANT = ROOT / 'experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_vol21_rioc.py'
DATA = ROOT / 'data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'


def load(path):
    spec = importlib.util.spec_from_file_location('strategy_check', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.HybridTakeReplace()


def replay(s, start, end):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    return ExchangeSimulator(s, SimulationConfig(
        order_accept_delay_ms=5, public_depth=20, max_position=100,
        max_potential_position=1000, position_breach_penalty_per_second=10_000,
    )).run(DATA, start_us=start * 1_000_000, end_us=end * 1_000_000)


@pytest.mark.parametrize('start,end', [(1800,1900), (2000,2100)])
def test_off_exact_parity(start,end):
    parent = replay(load(PARENT), start,end)
    s = load(VARIANT)
    s.RIOC = 0
    actual = replay(s,start,end)
    assert (actual.pnl, actual.fills, actual.traded_volume) == (parent.pnl,parent.fills,parent.traded_volume)
    assert actual == parent
    assert s.stats()['rioc_sends'] == 0
    print('PARITY', start,end,actual.model_dump())


def test_enabled_native_invariants():
    s = load(VARIANT)
    private = s.on_private_order_update
    public = s.on_order_book_change
    count = {'fills':0, 'lots':0, 'orders':0, 'high_vol_callbacks':0}
    def rioc(pred,bq,aq,now):
        before = s.n_rioc
        original_rioc(pred,bq,aq,now)
        if s.n_rioc > before:
            o = s.orders[s.rioc_id]
            assert o[2] == min(abs(s.inv),bq if s.inv > 0 else aq)
            assert o[0] * s.inv < 0
            assert s.vsum > s.VOL_HI and s.inv * pred < 0
            assert not any(v[0] == o[0] for k,v in s.orders.items() if k != s.rioc_id)
            count['orders'] += 1
    original_rioc = s._rioc
    s._rioc = rioc
    def on_private(event):
        assert not (event.status is OrderStatus.REJECTED and 'position limit' in (event.message or ''))
        o = s.orders.get(event.order_id)
        assert not (event.status is OrderStatus.REJECTED and o is not None and o[3] == 0)
        is_rioc = o is not None and o[4] == 10
        inv = s.inv
        if is_rioc:
            assert event.status is not OrderStatus.REJECTED
        private(event)
        if is_rioc and event.status in (OrderStatus.PARTIALLY_FILLED,OrderStatus.FILLED):
            assert inv * s.inv >= 0
            assert abs(s.inv) <= abs(inv)
            assert abs(s.inv-inv) == event.filled_quantity
            count['fills'] += 1
            count['lots'] += event.filled_quantity
    def on_public(snapshot,trades):
        public(snapshot,trades)
        count['high_vol_callbacks'] += s.vsum > 21
    s.on_private_order_update = on_private
    s.on_order_book_change = on_public
    result = replay(s,1800,2250)
    assert count['orders'] > 0 and count['lots'] > 0
    assert count['orders'] == s.n_rioc
    assert count['lots'] == s.rioc_lots
    assert result.inventory == s.inv
    print('RIOC', count, s.stats(), result.model_dump())


def test_cancel_confirmation_and_cooldown():
    from types import SimpleNamespace
    from simulator.models import OrderStatus
    s = load(VARIANT)
    s.inv = 80
    s.vsum = 22
    s.b1, s.a1 = 100, 101
    s.orders['passive'] = [-1, 102, 200, 1, 0]
    canceled, sent = [], []
    s.cancel_order = canceled.append
    def send(request):
        sent.append(request)
        return 'rioc'
    s.send_order = send
    s._rioc(-0.1, 30, 40, 0)
    assert canceled == ['passive'] and not sent
    s._side(-1, 102, 101, 102, 102)
    assert not sent
    s.on_private_order_update(SimpleNamespace(order_id='passive',status=OrderStatus.CANCELED))
    s._rioc(-0.1, 30, 40, 1)
    assert len(sent) == 1 and sent[0].quantity == 30 and sent[0].price == 100
    s._take(-1, 100, 2)
    s._unwind()
    s._side(-1,102,101,102,102)
    assert len(sent) == 1
    s.on_private_order_update(SimpleNamespace(order_id='rioc',status=OrderStatus.CANCELED))
    s._rioc(-0.1,30,40,2)
    assert len(sent) == 1
    s.inv = -80
    s._rioc(0.1,30,40,1_000_001)
    assert len(sent) == 2 and sent[1].quantity == 40 and sent[1].price == 101
