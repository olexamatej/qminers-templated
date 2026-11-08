"""Native, read-only market and instrumented-joint6 observations for scouting.

The account observer only records state around the frozen parent's callbacks. It
never adds, changes or suppresses an action. Large event arrays stay in ignored
scratch; compact, auditable 1 s/25 s observations go under this experiment.
"""
from __future__ import annotations

import argparse
import csv
from array import array
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import time

import numpy as np

from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

EXPECTED_TAPE = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
EXPECTED_JOINT6 = '1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780'
EXPECTED_PNL = 495302.83
END_US = 6_000_000_000
MARKET_COLUMNS = ('t', 'bid', 'ask', 'bq', 'aq', 'bn', 'an', 'b5', 'a5', 'b20', 'a20',
                  'buy', 'sell', 'matches')
ACCOUNT_COLUMNS = ('t', 'inventory', 'cash', 'own_buy', 'own_sell', 'open_orders')


def digest(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def config() -> SimulationConfig:
    return SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                            position_breach_penalty_per_second=10000., order_accept_delay_ms=5)


def asof(times: np.ndarray, queries: np.ndarray) -> np.ndarray:
    return np.searchsorted(times, queries, side='right') - 1


class MarketObserver(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = array('q')

    def on_order_book_change(self, snapshot, trades):
        bid = snapshot.bids[0].price if snapshot.bids else 0
        ask = snapshot.asks[0].price if snapshot.asks else 0
        bq = aq = bn = an = b5 = a5 = b20 = a20 = 0
        for order in snapshot.bids:
            b20 += order.quantity
            if bid - order.price < 5:
                b5 += order.quantity
            if order.price == bid:
                bq += order.quantity
                bn += 1
        for order in snapshot.asks:
            a20 += order.quantity
            if order.price - ask < 5:
                a5 += order.quantity
            if order.price == ask:
                aq += order.quantity
                an += 1
        buy = sell = 0
        for trade in trades:
            if trade.book_side == 'ask':
                buy += trade.quantity
            else:
                sell += trade.quantity
        self.rows.extend((snapshot.timestamp_us, bid, ask, bq, aq, bn, an, b5, a5, b20, a20,
                          buy, sell, len(trades)))

    def on_private_order_update(self, event):
        raise AssertionError('A no-action market observer cannot receive private events')


def instrumented_class(parent):
    class AccountObserver(parent):
        def __init__(self):
            super().__init__()
            self.account_rows = array('q')
            self.account_cash = 0
            self.own_buy = 0
            self.own_sell = 0
            self.private_fill_matches = 0
            self.inventory_check_matches = 0

        def on_private_order_update(self, event):
            order = self.orders.get(event.order_id)
            sign = order[0] if order is not None else 0
            kind = order[4] if order is not None else -1
            super().on_private_order_update(event)
            quantity = event.filled_quantity
            if quantity:
                if not sign or event.fill_price is None:
                    raise AssertionError('A fill lacks a parent side or executable price')
                self.account_cash -= sign * quantity * event.fill_price
                if sign > 0:
                    self.own_buy += quantity
                else:
                    self.own_sell += quantity
                self.private_fill_matches += 1
                # Parent fills are applied exactly once before this accounting check.
                if not hasattr(self, '_observed_inventory'):
                    self._observed_inventory = 0
                self._observed_inventory += sign * quantity
                if self._observed_inventory != self.inv:
                    raise AssertionError('Parent and observer inventory diverged')
                self.inventory_check_matches += 1
            # Include private-only updates, including pending actions drained at EOF.
            self.account_rows.extend((event.timestamp_us, self.inv, self.account_cash,
                                      self.own_buy, self.own_sell, len(self.orders)))

        def on_order_book_change(self, snapshot, trades):
            super().on_order_book_change(snapshot, trades)
            self.account_rows.extend((snapshot.timestamp_us, self.inv, self.account_cash,
                                      self.own_buy, self.own_sell, len(self.orders)))

    return AccountObserver


def write_market_grid(rows: np.ndarray, output: Path) -> None:
    t = rows[:, 0]
    grid = np.arange(0, END_US + 1, 25_000_000, dtype=np.int64)
    indices = asof(t, grid)
    fields = ('t_s', 'source_t_us', 'source_age_ms', 'bid', 'ask', 'mid', 'spread', 'bq', 'aq',
              'bn', 'an', 'b5', 'a5', 'b20', 'a20', 'buy_lots', 'sell_lots', 'event_count', 'matches')
    with output.open('w', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(fields)
        cumulative_buy = np.cumsum(rows[:, 11])
        cumulative_sell = np.cumsum(rows[:, 12])
        cumulative_matches = np.cumsum(rows[:, 13])
        for position, (target, index) in enumerate(zip(grid, indices)):
            if index < 0:
                writer.writerow([target / 1e6, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', ''])
                continue
            row = rows[index]
            previous = indices[position - 1] if position else -1
            buy = int(cumulative_buy[index] - (cumulative_buy[previous] if previous >= 0 else 0))
            sell = int(cumulative_sell[index] - (cumulative_sell[previous] if previous >= 0 else 0))
            matches = int(cumulative_matches[index] - (cumulative_matches[previous] if previous >= 0 else 0))
            count = int(index - previous)
            two_sided = row[1] > 0 and row[2] > row[1]
            writer.writerow([target / 1e6, int(row[0]), (target - row[0]) / 1000,
                             int(row[1]), int(row[2]), (row[1] + row[2]) / 2 if two_sided else '',
                             int(row[2] - row[1]) if two_sided else '', *map(int, row[3:11]),
                             buy, sell, count, matches])


def write_account_grid(rows: np.ndarray, pnl_points: list[tuple[int, float]], output: Path) -> None:
    t = rows[:, 0]
    pnl_t = np.asarray([point[0] for point in pnl_points], dtype=np.int64)
    pnl_v = np.asarray([point[1] for point in pnl_points], dtype=float)
    pnl_indices = asof(pnl_t, np.arange(0, END_US + 1, 1_000_000, dtype=np.int64))
    indices = asof(t, np.arange(0, END_US + 1, 1_000_000, dtype=np.int64))
    with output.open('w', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(('t_s', 'source_t_us', 'inventory', 'cash', 'own_buy', 'own_sell',
                         'open_orders', 'pnl'))
        for second, (index, pnl_index) in enumerate(zip(indices, pnl_indices)):
            if index < 0:
                writer.writerow([second, '', 0, 0, 0, 0, 0, 0])
            else:
                row = rows[index]
                writer.writerow([second, int(row[0]), *map(int, row[1:]),
                                 pnl_v[pnl_index] if pnl_index >= 0 else 0])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--joint6', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--scratch', type=Path, required=True)
    args = parser.parse_args()
    if digest(args.data) != EXPECTED_TAPE:
        raise ValueError('Wrong Round 2 tape')
    if digest(args.joint6) != EXPECTED_JOINT6:
        raise ValueError('Wrong joint6 baseline identity')
    if ExchangeSimulator.__module__ != 'simulator._engine_native':
        raise ValueError('Native engine is required')
    args.out.mkdir(parents=True, exist_ok=True)
    args.scratch.mkdir(parents=True, exist_ok=True)
    started = time.time()

    market = MarketObserver()
    market_sim = ExchangeSimulator(market, config())
    market_result = market_sim.run(args.data, end_us=END_US)
    if market_result.traded_volume != 0 or market_result.pnl != 0:
        raise AssertionError('No-action market replay has a nonzero account')
    market_rows = np.frombuffer(market.rows, dtype=np.int64).reshape(-1, len(MARKET_COLUMNS)).copy()
    np.save(args.scratch / 'market-events.npy', market_rows)
    write_market_grid(market_rows, args.out / 'market-25s.csv')

    spec = importlib.util.spec_from_file_location('frozen_joint6_for_scouting', args.joint6)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    account = instrumented_class(module.InsertFairMM)()
    account_sim = ExchangeSimulator(account, config())
    result = account_sim.run(args.data, end_us=END_US)
    if abs(result.pnl - EXPECTED_PNL) > 0.011:
        raise AssertionError(f'Instrumented baseline changed PnL: {result.pnl} != {EXPECTED_PNL}')
    account_rows = np.frombuffer(account.account_rows, dtype=np.int64).reshape(-1, len(ACCOUNT_COLUMNS)).copy()
    if not len(account_rows) or account_rows[-1, 1] != result.inventory or account_rows[-1, 2] != result.cash:
        raise AssertionError('Final observer account does not match engine result')
    if int(account_rows[-1, 4] + account_rows[-1, 3]) != result.traded_volume:
        raise AssertionError('Observer fill volume does not match engine result')
    pnl_points = account_sim.pnl_curve(result.pnl)
    np.save(args.scratch / 'joint6-account-events.npy', account_rows)
    write_account_grid(account_rows, pnl_points, args.out / 'joint6-account-1s.csv')
    (args.out / 'joint6-result.json').write_text(json.dumps(result.model_dump(mode='json'), indent=2) + '\n')
    (args.out / 'joint6-stats.json').write_text(json.dumps(account.stats(), indent=2) + '\n')
    receipt = {
        'backend': ExchangeSimulator.__module__,
        'dataset_sha256': EXPECTED_TAPE,
        'joint6_sha256': EXPECTED_JOINT6,
        'recorder_sha256': digest(Path(__file__).resolve()),
        'python': platform.python_version(),
        'numpy': np.__version__,
        'config': config().model_dump(mode='json'),
        'event_window_us': [67, END_US],
        'market_callbacks': len(market_rows),
        'account_callbacks': len(account_rows),
        'private_fill_matches': account.private_fill_matches,
        'inventory_checks': account.inventory_check_matches,
        'market_scratch_sha256': digest(args.scratch / 'market-events.npy'),
        'account_scratch_sha256': digest(args.scratch / 'joint6-account-events.npy'),
        'market_25s_sha256': digest(args.out / 'market-25s.csv'),
        'account_1s_sha256': digest(args.out / 'joint6-account-1s.csv'),
        'expected_frozen_full_pnl': EXPECTED_PNL,
        'observed_frozen_full_pnl': result.pnl,
        'elapsed_seconds': time.time() - started,
        'attribution': {'member': 'LufyCZ', 'model': 'kimi', 'reasoning_effort': 'xhigh'},
    }
    (args.out / 'replay-verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))
    print(json.dumps(result.model_dump(mode='json'), indent=2))


if __name__ == '__main__':
    main()
