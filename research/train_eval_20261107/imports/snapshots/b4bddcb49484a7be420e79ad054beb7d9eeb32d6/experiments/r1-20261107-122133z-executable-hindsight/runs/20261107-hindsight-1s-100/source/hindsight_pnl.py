"""Measure an executable hindsight PnL lower bound using the real simulator.

This does not solve for the exact maximum. Future reference quotes guide a fixed
IOC policy; the engine applies all actual fills, latency, risk and final marks.
"""

import argparse
from array import array
from bisect import bisect_left, bisect_right
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import time

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy


CONFIG = dict(order_accept_delay_ms=5, public_depth=20, max_position=100,
              max_potential_position=1000, position_breach_penalty_per_second=10000)
TERMINAL = {OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED}


class QuoteTape(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.times, self.bids, self.asks = array('q'), array('q'), array('q')
        self.end_us = None

    def on_order_book_change(self, snapshot, trades):
        bid = snapshot.bids[0].price if snapshot.bids else 0
        ask = snapshot.asks[0].price if snapshot.asks else 0
        if not self.times or bid != self.bids[-1] or ask != self.asks[-1]:
            self.times.append(snapshot.timestamp_us)
            self.bids.append(bid)
            self.asks.append(ask)
        self.end_us = snapshot.timestamp_us


class HindsightIOC(BaseStrategy):
    def __init__(self, quotes, horizon_us=1000000, position=100):
        super().__init__()
        if horizon_us <= 0 or not 1 <= position <= CONFIG['max_potential_position']:
            raise ValueError('Require a positive horizon and position in [1, 1000]')
        self.quotes, self.horizon_us, self.position = quotes, horizon_us, position
        self.inventory = self.max_abs_inventory = self.requests = self.rejected = 0
        self.inflight = None
        self.sign = 0
        self.first_fill_us = None

    def on_order_book_change(self, snapshot, trades):
        if self.inflight is not None:
            return
        ready_us = snapshot.timestamp_us + 5000
        close_us = ready_us + self.horizon_us
        reference = self.quotes
        target, buy_price, sell_price = self.inventory, 0, 0
        if close_us > reference.end_us:
            target = 0
            buy_price = snapshot.asks[0].price if snapshot.asks else 0
            sell_price = snapshot.bids[0].price if snapshot.bids else 0
        else:
            # Due actions precede market events at their activation timestamp.
            arrival = bisect_left(reference.times, ready_us) - 1
            future = bisect_right(reference.times, close_us) - 1
            if arrival < 0 or future < 0:
                return
            buy_price, sell_price = reference.asks[arrival], reference.bids[arrival]
            future_bid, future_ask = reference.bids[future], reference.asks[future]
            long_gain = future_bid - buy_price if buy_price and future_bid else 0
            short_gain = sell_price - future_ask if sell_price and future_ask else 0
            if long_gain > 0 and long_gain >= short_gain:
                target = self.position
            elif short_gain > 0:
                target = -self.position
        delta = target - self.inventory
        price = buy_price if delta > 0 else sell_price
        if not delta or not price:
            return
        self.sign = 1 if delta > 0 else -1
        self.inflight = self.send_order(OrderRequest(side=Side.BUY if delta > 0 else Side.SELL,
            price=price, quantity=abs(delta), order_type=OrderType.IOC))
        self.requests += 1

    def on_private_order_update(self, event):
        if event.order_id != self.inflight:
            raise RuntimeError('Unexpected private order ID')
        if event.filled_quantity:
            self.inventory += self.sign * event.filled_quantity
            self.max_abs_inventory = max(self.max_abs_inventory, abs(self.inventory))
            if self.first_fill_us is None:
                self.first_fill_us = event.timestamp_us
            if abs(self.inventory) > self.position:
                raise RuntimeError('Policy inventory exceeded its configured target')
        self.rejected += event.status == OrderStatus.REJECTED
        if event.status in TERMINAL:
            self.inflight = None


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def replay(path, horizon_us=1000000, position=100, engine_class=ExchangeSimulator):
    started = time.monotonic()
    csv_hash = digest(path)
    reference = QuoteTape()
    config = SimulationConfig(**CONFIG)
    baseline = engine_class(reference, config).run(Path(path))
    if reference.end_us is None:
        raise ValueError('Tape contains no events')
    policy = HindsightIOC(reference, horizon_us, position)
    engine = engine_class(policy, config)
    result = engine.run(Path(path))
    if result.inventory != policy.inventory or policy.inflight is not None:
        raise RuntimeError('Policy state does not reconcile with the simulator')
    if digest(path) != csv_hash:
        raise RuntimeError('Input tape changed during replay')
    import simulator.simulator as simulator_module
    source_root = Path(simulator_module.__file__).resolve().parent.parent
    files = ['simulator/simulator.py', 'simulator/models.py', 'simulator/strategy.py',
             'simulator/native.py', 'simulator/_native_manifest.py']
    return {
        'kind': 'simulator_validated_hindsight_lower_bound',
        'exact_maximum_pnl': None,
        'proven_feasible_pnl': max(baseline.pnl, result.pnl),
        'hindsight_result': result.model_dump(mode='json'),
        'baseline_result': baseline.model_dump(mode='json'),
        'config': config.model_dump(mode='json'),
        'policy': {'horizon_us': horizon_us, 'position': position, 'requests': policy.requests,
                   'rejected_orders': policy.rejected, 'max_abs_inventory': policy.max_abs_inventory,
                   'first_fill_us': policy.first_fill_us},
        'reference_quote_changes': len(reference.times),
        'last_market_event_us': reference.end_us,
        'csv_sha256': csv_hash,
        'script_sha256': digest(__file__),
        'engine_module': engine_class.__module__,
        'engine_source_root': str(source_root),
        'engine_source_hashes': {name: digest(source_root / name) for name in files if (source_root / name).exists()},
        'elapsed_seconds': time.monotonic() - started,
        'limitations': [
            'All actual execution, latency, risk, liquidity, FIFO and terminal markout use the real simulator.',
            'This fixed IOC policy is not a global optimizer; no optimality certificate is available.',
            'Reference prices ignore our impact only when choosing orders; actual fills use the mutated book.',
            'Full future knowledge is deliberately used; this is not a deployable competition strategy.',
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path, help='Market CSV or CSV.gz')
    parser.add_argument('--horizon-ms', type=int, default=1000)
    parser.add_argument('--position', type=int, default=100, help='Policy target, 1..1000; engine risk limits stay fixed')
    parser.add_argument('--output', type=Path, help='Exclusively create a JSON result file')
    args = parser.parse_args()
    if args.horizon_ms <= 0 or not 1 <= args.position <= 1000:
        parser.error('Require horizon-ms > 0 and position in [1, 1000]')
    if ExchangeSimulator.__module__ != 'simulator._engine_native':
        parser.error('Build the native backend first: uv run --extra native python build_native.py')
    if args.output and args.output.exists():
        parser.error('--output already exists; use a new evidence path')
    with tempfile.TemporaryDirectory(prefix='hindsight-pnl-') as directory:
        data = args.data
        if data.suffix == '.gz':
            data = Path(directory) / 'tape.csv'
            with gzip.open(args.data, 'rb') as source, data.open('wb') as target:
                shutil.copyfileobj(source, target)
        result = replay(data, args.horizon_ms * 1000, args.position)
    result['input'] = str(args.data.resolve())
    text = json.dumps(result, indent=2) + '\n'
    if args.output:
        with args.output.open('x') as stream:
            stream.write(text)
    print(text, end='')


if __name__ == '__main__':
    main()
