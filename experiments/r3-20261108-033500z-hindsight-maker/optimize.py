"""Full Round 3 hindsight maker/taker planning; actual simulator PnL only."""
import argparse
import gc
import json
import pickle
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiment_tools.attribution import resolve_attribution
from max_gain import (CONFIG, MAKER, TAKER, Oracle, _wmax_back, _wmax_fwd,
                      build_ops, forward_plan, sha256, terminal_values)
from simulator.main import load_strategy_from_file
from simulator.models import OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import StrategyContext

DATA_HASH = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
CACHE = Path('/tmp/r3-full-hindsight-tape-' + DATA_HASH + '.pkl')


def backward_mixed(ops, final, times, band, weight=1., free=100):
    inventory = np.arange(-band, band + 1)
    outside = np.abs(inventory) > free
    value = terminal_values(final, band).astype(float)
    store = np.empty((len(ops) + 1, len(inventory)))
    store[-1] = value
    for j in range(len(ops) - 1, -1, -1):
        now = times[ops[j][0] // 2]
        end = times[ops[j + 1][0] // 2] if j + 1 < len(ops) else times[-1]
        value = value - outside * ((end - now) * .01 * weight)
        store[j + 1] = value
        _, kind, data = ops[j]
        if kind == TAKER:
            buy, sell = value.copy(), value.copy()
            for price, quantity in data[2]:
                buy = np.maximum(buy, _wmax_fwd(buy - price * inventory, quantity) + price * inventory)
            for price, quantity in data[1]:
                sell = np.maximum(sell, _wmax_back(sell - price * inventory, quantity) + price * inventory)
            value = np.maximum(buy, sell)
        else:
            side, alternatives, _ = data
            result = value.copy()
            window = _wmax_fwd if side == 1 else _wmax_back
            for price, quantity, *_ in alternatives:
                result = np.maximum(result, window(value - price * inventory, quantity) + price * inventory)
            value = result
    store[0] = value
    return store


class RecordedOracle(Oracle):
    def __init__(self, *args):
        super().__init__(*args)
        self.callback_indices = [-1, -1]
        self.channel = 0
        self.actions = [[], []]
        self.order_indices = {}

    def on_order_book_change(self, snapshot, trades):
        self.channel = 0
        self.callback_indices[0] += 1
        super().on_order_book_change(snapshot, trades)

    def on_private_order_update(self, event):
        self.channel = 1
        self.callback_indices[1] += 1
        super().on_private_order_update(event)

    def send_order(self, request):
        oid = super().send_order(request)
        self.order_indices[oid] = len(self.order_indices)
        self.actions[self.channel].append((self.callback_indices[self.channel], 0,
            1 if request.side == Side.BUY else -1, int(request.price), int(request.quantity),
            0 if request.order_type == OrderType.IOC else 1))
        return oid

    def cancel_order(self, oid):
        self.actions[self.channel].append((self.callback_indices[self.channel], 1, self.order_indices[oid]))
        super().cancel_order(oid)

    def modify_order(self, oid, quantity):
        self.actions[self.channel].append((self.callback_indices[self.channel], 2, self.order_indices[oid], int(quantity)))
        super().modify_order(oid, quantity)


def export(actions, path):
    encoded = []
    for channel in actions:
        previous = 0
        rows = []
        for index, *action in channel:
            assert index >= previous
            rows.append((index - previous, *action))
            previous = index
        encoded.append(tuple(rows))
    path.write_text('''"""Full Round 3 hindsight actions. Exact tape only; see hindsight-maker report."""
from simulator.models import OrderRequest, OrderType, Side
from simulator.strategy import BaseStrategy
PUBLIC = ''' + repr(encoded[0]).replace(', ', ',') + '''
PRIVATE = ''' + repr(encoded[1]).replace(', ', ',') + '''

class Round3HindsightMixed(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.counts = [-1, -1]
        self.pointers = [0, 0]
        self.next_at = [PUBLIC[0][0] if PUBLIC else -1, PRIVATE[0][0] if PRIVATE else -1]
        self.ids = []
    def _replay(self, channel, actions):
        self.counts[channel] += 1
        index = self.pointers[channel]
        while index < len(actions) and self.counts[channel] == self.next_at[channel]:
            action = actions[index]
            if action[1] == 0:
                self.ids.append(self.send_order(OrderRequest(
                    side=Side.BUY if action[2] == 1 else Side.SELL,
                    price=action[3], quantity=action[4],
                    order_type=OrderType.IOC if action[5] == 0 else OrderType.LIMIT)))
            elif action[1] == 1:
                self.cancel_order(self.ids[action[2]])
            else:
                self.modify_order(self.ids[action[2]], action[3])
            index += 1
            if index < len(actions):
                self.next_at[channel] += actions[index][0]
        self.pointers[channel] = index
    def on_order_book_change(self, snapshot, trades):
        self._replay(0, PUBLIC)
    def on_private_order_update(self, event):
        self._replay(1, PRIVATE)
''')
    assert path.stat().st_size <= 1048576, path.stat().st_size


def self_check():
    band, free = 3, 1
    times = np.array([0, 1000, 2000, 3000])
    ops = [(0, TAKER, (0, [(99, 2)], [(101, 2)])),
           (3, MAKER, (1, [(100, 1), (102, 3)], 1)),
           (4, TAKER, (2, [(110, 3)], [(112, 2)]))]
    final = dict(bids=[(110, 100)], asks=[(112, 100)], last_trade=111)
    values = terminal_values(final, band).astype(float)
    for j in range(len(ops) - 1, -1, -1):
        now = times[ops[j][0] // 2]
        end = times[ops[j + 1][0] // 2] if j + 1 < len(ops) else times[-1]
        values -= (np.abs(np.arange(-band, band + 1)) > free) * (end - now) * .01
        out = values.copy()
        _, kind, data = ops[j]
        choices = [(1, data[2]), (-1, data[1])] if kind == TAKER else [(data[0], [(p, q)]) for p, q in data[1]]
        for inv in range(-band, band + 1):
            for sign, levels in choices:
                assert len(levels) == 1
                price, quantity = levels[0]
                for q in range(1, quantity + 1):
                    target = inv + sign * q
                    if -band <= target <= band:
                        out[inv + band] = max(out[inv + band], values[target + band] - sign * price * q)
        values = out
    assert np.array_equal(backward_mixed(ops, final, times, band, free=free)[0], values)
    with tempfile.TemporaryDirectory(prefix='mixed-export-check-') as temporary:
        path = Path(temporary) / 'strategy.py'
        export([[(0, 0, 1, 101, 3, 0), (2, 2, 0, 1), (2, 1, 0)], [(1, 0, -1, 102, 2, 1)]], path)
        policy = load_strategy_from_file(path)
        requests, calls = [], []
        def send(request):
            requests.append(request)
            return len(requests) - 1
        policy._attach_context(StrategyContext(send, lambda oid: calls.append(('cancel', oid)),
            lambda oid, q: calls.append(('modify', oid, q)), lambda: 0))
        policy.on_order_book_change(None, [])
        policy.on_private_order_update(None)
        policy.on_private_order_update(None)
        policy.on_order_book_change(None, [])
        policy.on_order_book_change(None, [])
        assert len(requests) == 2 and requests[1].order_type == OrderType.LIMIT
        assert calls == [('modify', 0, 1), ('cancel', 0)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--phase', required=True)
    parser.add_argument('--band', type=int, default=1000)
    parser.add_argument('--weight', type=float, default=1.)
    parser.add_argument('--iterations', type=int, default=3)
    args = parser.parse_args()
    self_check()
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert sha256(args.data) == DATA_HASH
    assert 1 <= args.band <= 1000 and 0 < args.weight < 100 and 1 <= args.iterations <= 10
    out = Path(__file__).parent / args.phase
    out.mkdir(exist_ok=False)
    (out / 'request.json').write_text(json.dumps(dict(command=sys.argv, config=CONFIG,
        data_sha256=DATA_HASH, attribution=resolve_attribution(ROOT).model_dump(),
        script_sha256=sha256(Path(__file__)), commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        sources={p: sha256(ROOT / p) for p in ('max_gain.py', 'simulator/simulator.py', 'simulator/models.py', 'simulator/strategy.py')}), indent=2) + '\n')
    with CACHE.open('rb') as stream:
        tape = pickle.load(stream)
    caps = {}
    for iteration in range(args.iterations):
        start = time.monotonic()
        target = out / f'iteration-{iteration}'
        target.mkdir()
        try:
            ops = build_ops(tape, caps)
            print('Planning', len(ops), 'operations', 'iteration', iteration, flush=True)
            store = backward_mixed(ops, tape['final'], tape['T'], args.band, args.weight)
            plan, alternatives = forward_plan(ops, store, args.band)
            policy = RecordedOracle(ops, store, tape['T'], args.band, plan, alternatives)
            result = ExchangeSimulator(policy, SimulationConfig(**CONFIG)).run(args.data)
            assert result.inventory == policy.inv
            source = target / 'strategy.py'
            export(policy.actions, source)
            standalone = load_strategy_from_file(source)
            check = ExchangeSimulator(standalone, SimulationConfig(**CONFIG)).run(args.data)
            assert check.model_dump() == result.model_dump(), (check, result)
            shortfall = 0
            for j, (size, filled) in policy.outcome.items():
                if filled < size:
                    key = (j, int(alternatives[j]))
                    caps[key] = min(caps.get(key, size), filled)
                    shortfall += size - filled
            row = dict(iteration=iteration, band=args.band, weight=args.weight,
                planning_value=float(store[0][args.band]), result=result.model_dump(mode='json'),
                stats=dict(policy.stats), actions=[len(x) for x in policy.actions],
                maker_shortfall_lots=shortfall, capped_opportunities=len(caps),
                source_bytes=source.stat().st_size, strategy_sha256=sha256(source),
                standalone_exact_parity=True, elapsed_seconds=time.monotonic() - start)
            (target / 'result.json').write_text(json.dumps(row, indent=2) + '\n')
            print(json.dumps(row), flush=True)
            policy._ctx = standalone._ctx = None
            del policy, standalone, store
            gc.collect()
            if result.pnl >= 2000000:
                print('Target achieved', result.pnl, flush=True)
                break
        except Exception as error:
            (target / 'outcome.json').write_text(json.dumps(dict(error=repr(error), elapsed_seconds=time.monotonic() - start), indent=2) + '\n')
            raise


if __name__ == '__main__':
    main()
