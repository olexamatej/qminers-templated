"""Requested bounded F2 reproduction, not a WF run or candidate benchmark."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace as NS
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.models import PrivateOrderEvent, OrderStatus

L = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
OUT = Path(__file__).resolve().parent
K1 = L / 'experiments/r2-20261107-193000z-information-first/variants/tsl0_noimp_noflip.py'
FIT = L / 'experiments/runs/20261107T183344112005Z-a7af836057c5/folds/2/fit.json'
fit = json.loads(FIT.read_text())
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                       max_potential_position=1000, position_breach_penalty_per_second=10000.)

def replay(path, guard=None):
    s = load_strategy_from_file(str(path))
    if guard is not None:
        s.GUARD_US = guard
    s.COEF = tuple(fit['coef']); s.INTERCEPT = fit['intercept']
    fills = []
    original = s.on_private_order_update
    def capture(event):
        if event.filled_quantity:
            fills.append(event.model_dump(mode='json'))
        original(event)
    s.on_private_order_update = capture
    sim = ExchangeSimulator(s, cfg)
    result = sim.run(L / 'data/round2.csv', start_us=1800000032, end_us=2250000024)
    assert sim.last_event_us < 2250000024 and sim.current_ts_us <= 3600000000
    return result.model_dump(mode='json'), fills

# Real callback -> real _side -> send/cancel boundary. Existing resting quotes may
# fill before their asynchronous cancellation, as in Opus D.
def synthetic():
    checks = []
    base = type(load_strategy_from_file(str(OUT / 'k1_guard.py')))
    for sign in (1, -1):
        for spread in (1, 2, 3):
            for elapsed in (0, 1999999, 2000000):
                s = base(); s.TAKE_TH = 0; s.TAKE_SLOW_TH = 0
                s.FILL_GUARD = False
                s._features = lambda *args: (0., 0.)
                sent = []; canceled = []
                s.send_order = lambda request: sent.append(request) or str(len(sent))
                s.cancel_order = canceled.append
                # Avoid noflip suppressing the opposite quote independently.
                s.inv = sign * 50
                s.orders['take'] = [sign, 100, 1, 1, -999]
                # _TAKE is resolved from the loaded callback globals.
                s.orders['take'][4] = base.on_private_order_update.__globals__['_TAKE']
                s.on_private_order_update(PrivateOrderEvent(timestamp_us=10000000,
                    order_id='take', status=OrderStatus.FILLED, filled_quantity=1,
                    remaining_quantity=0, fill_price=100))
                assert (s.g_t, s.g_s) == (10000000, sign)
                blocked = -sign
                s.orders['old'] = [blocked, 100 if blocked > 0 else 100+spread, 1, 1, 0]
                book = NS(timestamp_us=10000000+elapsed,
                    bids=[NS(owner='market', price=100, quantity=100, order_id='b')],
                    asks=[NS(owner='market', price=100+spread, quantity=100, order_id='a')])
                s.on_order_book_change(book, [])
                guarded = spread >= 2 and elapsed < 2000000
                if guarded:
                    assert 'old' in canceled
                    assert all((1 if r.side.value == 'B' else -1) != blocked for r in sent), sent
                    before = s.inv
                    s.on_private_order_update(PrivateOrderEvent(timestamp_us=book.timestamp_us+1,
                        order_id='old', status=OrderStatus.FILLED, filled_quantity=1,
                        remaining_quantity=0, fill_price=100))
                    assert s.inv == before + blocked  # pre-take order can still fill during cancel latency
                else:
                    assert 'old' not in canceled
                checks.append([sign, spread, elapsed, guarded])
    return checks

if __name__ == '__main__':
    checks = synthetic()
    print('synthetic checks:', len(checks), flush=True)
    a, af = replay(K1)
    print('K1:', a, flush=True)
    b, bf = replay(OUT / 'k1_guard.py', 0)
    assert a == b and af == bf
    historical = json.loads((L/'experiments/runs/20261107T203857195521Z-9384d1d9921f/folds/2/result.json').read_text())
    assert a == historical, (a, historical)
    evidence = dict(backend=ExchangeSimulator.__module__, baseline=a, guard_off=b,
        exact_result_parity=a == b, exact_fill_events_parity=af == bf,
        fill_events=len(af), fills_sha256=hashlib.sha256(json.dumps(af, sort_keys=True).encode()).hexdigest(),
        synthetic_cases=checks, fit_sha256=hashlib.sha256(FIT.read_bytes()).hexdigest(),
        data_sha256=hashlib.sha256((L/'data/round2.csv').read_bytes()).hexdigest())
    assert evidence['data_sha256'] == '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
    (OUT/'verification.json').write_text(json.dumps(evidence, indent=2)+'\n')
    print('PASS: exact F2 result and fill-event parity; PnL 661.79 (historical exact; report rounded to 662)', flush=True)
