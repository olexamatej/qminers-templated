"""Offline basket coordinator using the canonical native fill engine.

This is NOT an official single-instrument strategy.  It merges ordinary native
backtest CSV event streams by causal timestamp.  Every leg gets its own
ExchangeSimulator, therefore queue priority, the 5ms accept/cancel delay,
private per-match fills, penetration and terminal mark-out all come from the
native engine.  No synthetic fill is applied by this module.
"""
from __future__ import annotations

import csv
import heapq
import json
import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import median, pstdev

import numpy as np

from simulator.models import OrderRequest, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy


@dataclass(frozen=True)
class Leg:
    symbol: str
    csv_path: Path
    tick: int = 1
    max_inventory: int = 12


@dataclass
class OffsetModel:
    """Ridge hedge weights and one-law residual dynamics; fit train only."""
    target: str
    hedge_ids: tuple[str, ...]
    target_mean: float
    hedge_means: list[float]
    beta: list[float]
    phi: float
    fitted: bool = False

    @classmethod
    def fit(cls, target: str, streams: dict[str, dict[int, float]], ridge: float = 10.0) -> "OffsetModel":
        times = sorted(set(streams[target]).intersection(*(set(v) for k, v in streams.items() if k != target)))
        model = cls(target, tuple(k for k in streams if k != target), 0.0, [], [], 0.0)
        if len(times) < 20:
            return model
        y = np.array([streams[target][t] for t in times], dtype=float)
        x = np.array([[streams[k][t] for k in model.hedge_ids] for t in times], dtype=float)
        model.target_mean = float(np.mean(y[:-1]))
        model.hedge_means = np.mean(x[:-1], axis=0).tolist()
        design = np.column_stack([np.ones(len(x) - 1), x[:-1] - np.mean(x[:-1], axis=0)])
        model.beta = np.linalg.solve(design.T @ design + ridge * np.eye(design.shape[1]), design.T @ (y[:-1] - y[:-1].mean()))[1:].tolist()
        model.beta = [float(np.clip(v, -5.0, 5.0)) for v in model.beta]
        residual = y[1:] - np.array(x[1:]) @ model.beta
        denominator = float(residual[:-1] @ residual[:-1])
        model.phi = float(np.clip(residual[1:] @ residual[:-1] / denominator, -.98, .98)) if denominator > 1e-12 else 0.0
        model.fitted = True
        return model

    def forecast(self, mids: dict[str, float]) -> float:
        if not self.fitted or any(k not in mids for k in (self.target, *self.hedge_ids)):
            return mids[self.target]
        fitted = self.target_mean + sum(b * (mids[k] - m) for k, b, m in zip(self.hedge_ids, self.beta, self.hedge_means))
        return mids[self.target] + self.phi * (fitted - mids[self.target])


class LegCallbacks(BaseStrategy):
    """A callback adapter; exchange accounting remains in ExchangeSimulator."""
    def __init__(self, coordinator: "NativeBasket", symbol: str):
        super().__init__()
        self.coordinator = coordinator
        self.symbol = symbol

    def on_order_book_change(self, snapshot, trades):
        self.coordinator.on_public(self.symbol, snapshot.timestamp_us)

    def on_private_order_update(self, event):
        self.coordinator.on_private(self.symbol, event)


@dataclass
class LiveQuote:
    order_id: str
    side: Side
    price: int
    quantity: int = 1
    cancel_pending: bool = False


class NativeBasket:
    """Coordinate passive target/hedge quotations through real native venues."""
    def __init__(self, legs: list[Leg], model: OffsetModel, *, use_forecast: bool = True, requote_us: int = 100_000):
        if not legs or model.target not in [leg.symbol for leg in legs]:
            raise ValueError("Target must be one of the legs")
        self.legs = legs
        self.model = model
        self.use_forecast = use_forecast
        self.requote_us = requote_us
        self.simulators: dict[str, ExchangeSimulator] = {}
        self.adapters: dict[str, LegCallbacks] = {}
        self.mids: dict[str, float] = {}
        self.live: dict[str, dict[str, LiveQuote]] = {l.symbol: {} for l in legs}
        self.pending: dict[str, set[str]] = {l.symbol: set() for l in legs}
        self.last_requote = {l.symbol: -10**30 for l in legs}
        self.updated_us = 0
        config = SimulationConfig(strategy_file='offline-basket', log_level='error', public_depth=20)
        self.positions = {l.symbol: 0 for l in legs}
        self.cash = {l.symbol: 0.0 for l in legs}
        self.fill_count = {l.symbol: 0 for l in legs}
        for leg in legs:
            adapter = LegCallbacks(self, leg.symbol)
            self.adapters[leg.symbol] = adapter
            self.simulators[leg.symbol] = ExchangeSimulator(adapter, config)

    # Thin synchronization layer copied from ExchangeSimulator.run(), with the
    # same activation/event/publication order.  Other accounting stays native.
    def advance(self, symbol: str, event) -> None:
        sim = self.simulators[symbol]
        sim._last_event_us = event.timestamp_us
        if sim._pending:
            sim._activate_pending_orders_up_to(event.timestamp_us)
        sim._advance_time(event.timestamp_us)
        sim._process_market_event(event)
        sim._emit_public_snapshot()

    def on_private(self, symbol: str, event) -> None:
        quote = self.live[symbol].get(event.order_id)
        if event.status.value in ('filled', 'partially_filled'):
            sign = 1 if quote is not None and quote.side is Side.BUY else -1
            signed = event.filled_quantity * sign
            self.positions[symbol] += signed
            self.cash[symbol] -= signed * event.fill_price
            self.fill_count[symbol] += 1
        if event.status.value == 'accepted':
            self.pending[symbol].discard(event.order_id)
        elif event.status.value in ('filled', 'canceled', 'rejected'):
            self.pending[symbol].discard(event.order_id)
            self.live[symbol].pop(event.order_id, None)

    def on_public(self, symbol: str, now_us: int) -> None:
        sim = self.simulators[symbol]
        bids = [o for o in sim._visible_orders(Side.BUY) if o.owner == 'market']
        asks = [o for o in sim._visible_orders(Side.SELL) if o.owner == 'market']
        if bids and asks:
            self.mids[symbol] = (bids[0].price + asks[0].price) / 2
        if self.model.target not in self.mids:
            return
        # Direct fair/fit/quote actions use only currently observed books;
        # stale, not-yet-observed hedge timestamps cannot supply future prices.
        fair = self.model.forecast(self.mids) if self.use_forecast else self.mids[self.model.target]
        for leg in self.legs:
            self._quote_leg(leg, fair, now_us)

    def _quote_leg(self, leg: Leg, fair: float, now_us: int) -> None:
        sim = self.simulators[leg.symbol]
        if any(q.cancel_pending for q in self.live[leg.symbol].values()):
            return
        if now_us - self.last_requote[leg.symbol] < self.requote_us:
            return
        position = self.positions[leg.symbol]
        if leg.symbol == self.model.target:
            price = fair
        else:
            # Discrete beta cannot fabricate fractional lots.  It only shifts
            # target fair; native leg inventories remain explicitly observed.
            price = self.mids.get(leg.symbol)
            if price is None:
                return
        position = max(-leg.max_inventory, min(leg.max_inventory, position))
        if leg.symbol not in self.mids:
            return
        self.last_requote[leg.symbol] = now_us
        # A zero initial occupied boundary makes the first row observable;
        # quotes respect actual private positions and all reserved orders.
        old = list(self.live[leg.symbol].values())
        bid_exists = any(q.side is Side.BUY for q in old)
        ask_exists = any(q.side is Side.SELL for q in old)
        desired = {}
        if position < leg.max_inventory:
            desired['B'] = max(leg.tick, int(math.floor(price - leg.tick)))
        if position > -leg.max_inventory:
            desired['A'] = max(2 * leg.tick, int(math.ceil(price + leg.tick)))
        for side in ('B', 'A'):
            q = next((x for x in old if x.side.value == side), None)
            if q is not None and (side not in desired or q.price != desired[side]):
                sim.cancel_order(q.order_id)
                q.cancel_pending = True
        for side, price_int in desired.items():
            exists = next((q for q in old if q.side.value == side and q.price == price_int), None)
            if exists is not None:
                continue
            if ((side == 'B' and bid_exists and not desired.get('is_replacement')) or (side == 'A' and ask_exists and not desired.get('is_replacement'))):
                continue
            request = OrderRequest(side=Side(side), price=price_int, quantity=1, order_type=OrderType.LIMIT, client_order_id=None)
            order_id = sim.submit_order(request)
            self.pending[leg.symbol].add(order_id)
            self.live[leg.symbol][order_id] = LiveQuote(order_id, Side(side), price_int, 1)

    def _result(self):
        records = {}
        for leg in self.legs:
            sim = self.simulators[leg.symbol]
            sim._activate_pending_orders_up_to(None)
            records[leg.symbol] = dict(cash=sim._cash, inventory=sim._inventory,
                mark_price=sim._mark_price(), pnl=sim._mark_to_market_pnl(),
                breach_penalty=sim._breach_penalty, volume=sim._user_traded_volume,
                fills=len(sim._filled_order_ids), max_inventory=leg.max_inventory)
        records['total_pnl'] = sum(r['pnl'] for r in records.values())
        records['total_volume'] = sum(r['volume'] for r in records.values() if isinstance(r, dict))
        records['total_penalty'] = sum(r['breach_penalty'] for r in records.values() if isinstance(r, dict))
        return records




def _leg_events(leg_index: int, leg: Leg):
    """Eagerly bind the index; a generator expression over outer ``i`` would use its final value for every stream."""
    for sequence, event in enumerate(ExchangeSimulator.iter_backtest(leg.csv_path)):
        yield event.timestamp_us, leg_index, sequence, event.order_id, event


def run_basket(legs: list[Leg], model: OffsetModel, *, use_forecast: bool = True) -> dict:
    basket = NativeBasket(legs, model, use_forecast=use_forecast)
    iterators = [_leg_events(i, leg) for i, leg in enumerate(legs)]
    for _, i, _, _, event in heapq.merge(*iterators):
        basket.advance(legs[i].symbol, event)
    result = basket._result()
    result['model'] = asdict(model)
    return result


def synthetic_tapes(path: Path, seed: int, steps: int = 500) -> list[Leg]:
    """Deterministic synthetic development tapes; train-only beta/phi labels."""
    rng = random.Random(seed)
    path.mkdir(parents=True, exist_ok=True)
    target_base = 100.0
    h1_base, h2_base = 150.0, 80.0
    legs = [Leg(f'S{i}', path / f'seed-{seed}-S{i}.csv') for i in range(3)]
    handles = [leg.csv_path.open('w', newline='') for leg in legs]
    writers = [csv.writer(h) for h in handles]
    for writer in writers:
        writer.writerow(['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'])
    mids = [target_base, h1_base, h2_base]
    path.mkdir(parents=True, exist_ok=True)
    for t in range(steps):
        old = mids.copy()
        target_base += rng.gauss(0, .7)
        h1_base = 150 + .9 * (target_base - 100) + rng.gauss(0, .9)
        h2_base = 80 - .35 * (target_base - 100) + rng.gauss(0, .65)
        mids = [round(v * 2) / 2 for v in (target_base, h1_base, h2_base)]
        for leg_index, mid in enumerate(mids):
            writer = writers[leg_index]
            for side in ('B', 'A'):
                for level in (1, 2, 3, 4):
                    price = max(1, int(math.floor(mid * 2 + (-level if side == 'B' else level))))
                    writer.writerow([f'{t * .5:.6f}', 'Insert', f'{t}-{leg_index}-{side}-{level}', side, 3, price, 'G'])
            # Canonical IOC market trade, one per time; enough to expose a
            # newly placed quote only after its real accepted activation.
            side = 'B' if t % 2 else 'A'
            touch = max(1, int(math.floor(mid * 2 + (1 if side == 'B' else -1))))
            writer.writerow([f'{t * .5 + .01:.6f}', 'Insert', f'{t}-{leg_index}-IOC', side, 4, touch, 'F'])
        old.clear()
    for handle in handles:
        handle.close()
    return legs


def observed_mids(legs: list[Leg]) -> dict[str, dict[int, float]]:
    books = {leg.symbol: {} for leg in legs}
    mids = {leg.symbol: {} for leg in legs}
    for leg in legs:
        for event in ExchangeSimulator.iter_backtest(leg.csv_path):
            if event.operation.value == 'Cancel':
                books[leg.symbol].pop(event.order_id, None)
            elif event.order_type is OrderType.IOC:
                continue
            else:
                books[leg.symbol][event.order_id] = (event.price, event.side)
            bids = [p for p, side in books[leg.symbol].values() if side is Side.BUY]
            asks = [p for p, side in books[leg.symbol].values() if side is Side.SELL]
            if bids and asks:
                mids[leg.symbol][event.timestamp_us] = (max(bids) + min(asks)) / 2
    return mids


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='explicit synthetic artifact output directory')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    train_streams = [observed_mids(synthetic_tapes(args.out / 'train', seed, steps=300)) for seed in range(8)]
    vals = [synthetic_tapes(args.out / 'development-validation', seed, steps=300) for seed in range(100, 104)]
    training_view = {symbol: {(seed, time): price for seed, stream in enumerate(train_streams) for time, price in stream[symbol].items()} for symbol in train_streams[0]}
    model = OffsetModel.fit('S0', training_view)
    output = {'model': asdict(model), 'train_seeds': list(range(8)), 'validation_seeds': list(range(100, 104)), 'runs': []}
    for legs in vals:
        stream = observed_mids(legs)
        for use_forecast in (False, True):
            result = run_basket(legs, model, use_forecast=use_forecast)
            output['runs'].append({'seed': legs[0].csv_path.stem.split('-', 2)[1], 'use_forecast': use_forecast, 'result': result})
    (args.out / 'results.json').write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps({'model': asdict(model), 'runs': [(r['seed'], r['use_forecast'], r['result']['total_pnl']) for r in output['runs']]}, indent=2))


if __name__ == '__main__':
    main()
