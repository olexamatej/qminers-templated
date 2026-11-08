"""Synthetic assertions and real event-stream parity; no future labels or PnL."""
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pressure_state import PressureState
from simulator.main import load_strategy_from_file
from dashboard.build_market import sha256
from tools.tape_toolbox import Lifecycle, RULES, load_rules, numeric_rows, verified


def check():
    p = PressureState()
    assert p.step(0, True, 20, 20) == [False, False]
    assert p.step(100_000, True, 20, 20) == [True, False]
    assert p.step(110_000, True, 20, 0) == [True, False]
    assert p.step(200_000, True, 20, 0) == [False, False]
    assert p.changes == [(0, False, 'recovered')]
    assert p.step(210_000, True, 100, 100) == [False, False]
    assert p.step(220_000, True, 0, 0) == [True, False]
    assert p.step(230_000, False, 0, 0) == [False, False]
    assert p.changes == [(0, False, 'invalid_book')]
    assert p.step(240_000, True, 20, 20) == [False, False]
    assert p.step(340_000, True, 20, 20) == [True, False]
    assert p.step(900_000, True, 20, 20) == [False, False]
    assert p.changes == [(0, False, 'timeout')]
    assert p.step(2_000_001, True, 20, 20) == [False, False]
    assert p.origin == 2_000_001
    p.active = [True, False]
    assert p.opening_cap(-1, 30, 5, 100) == 25
    assert p.opening_cap(-1, -30, 0, 100) == 0
    assert p.opening_cap(1, 30, 0, 100) == 100
    p.mode = 3
    assert p.opening_cap(1, 30, 0, 100) == 0
    source = Path(__file__).with_name('strategy.py')
    helper = Path(__file__).with_name('pressure_state.py').read_text().split('from collections import deque\n', 1)[1]
    assert helper in source.read_text()
    for mode in range(4):
        instance = load_strategy_from_file(source, parameters={'PRESSURE_MODE': mode})
        assert instance.PRESSURE_MODE == instance.pressure.mode == mode
    s = load_strategy_from_file(source)
    sent = []
    s.send_order = lambda req: sent.append(req) or str(len(sent))
    s.pressure.active = [True, False]
    s.inv = 30
    s._side(-1, 103)
    assert len(sent) == 1 and sent[0].quantity == 30
    s.inv = -30
    s.orders = {}
    s._side(-1, 103)
    assert len(sent) == 1
    s.inv = 0
    s.orders = {'old': [-1, 103, 100, 1, 0]}
    s._side(-1, 103)
    assert s.orders['old'][3] == 1 and len(sent) == 1


def parity(pack):
    pack, manifest = verified(pack, 'tape-features')
    rules = [r for r in load_rules(RULES) if r['name'] in ('buy-pressure', 'sell-pressure')]
    reference = Lifecycle(rules, manifest['max_gap_us'])
    online = PressureState()
    counts = dict(events=0, transitions=0, entries=0)
    for row in numeric_rows(pack):
        reference.step(row)
        online.step(row['timestamp_us'], bool(row['valid_book']), row['trade_lots'], row['signed_trade_lots'])
        expected = [(0 if r['pattern'] == 'buy-pressure' else 1, r['state'] == 'active', r['reason'])
                    for r in reference.transitions]
        assert online.changes == expected, (row['event_index'], online.changes, expected)
        assert online.active == [n in reference.active for n in ('buy-pressure', 'sell-pressure')]
        counts['events'] += 1
        counts['transitions'] += len(expected)
        counts['entries'] += sum(active for _, active, _ in expected)
        reference.transitions.clear()
        reference.episodes.clear()
    return dict(counts, feature_manifest_sha256=sha256(pack/'manifest.json'))


if __name__ == '__main__':
    check()
    result = parity(sys.argv[1]) if len(sys.argv) > 1 else {'synthetic': 'passed'}
    print(json.dumps(result, indent=2))
