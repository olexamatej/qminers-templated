"""Read-only local observer replay; verifies complete official result parity."""
from collections import Counter
import heapq
import json
from pathlib import Path
import time
from simulator.main import load_strategy_from_file
from simulator.models import Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from harness import SETTINGS, dump


class Observer(ExchangeSimulator):
    def __init__(self, strategy, config, start_us):
        super().__init__(strategy, config)
        self.start_us = start_us
        self.counts = Counter()
        self.volume = Counter()
        self.side_volume = Counter()
        self.side_cash = Counter()
        self.waits = []
        self.pending_marks = []
        self.markouts = {h: [] for h in (5000, 50000, 250000)}
        self.serial = 0
        self.area = self.duration = self.long_us = self.short_us = 0
        self.max_abs_inventory = 0
        self.ledger_checks = 0
        self.mid = self.anchor = None

    def _advance_time(self, timestamp_us):
        before = self.current_ts_us
        inv = self._inventory
        super()._advance_time(timestamp_us)
        dt = max(0, timestamp_us - max(before, self.start_us))
        self.area += dt * abs(inv)
        self.duration += dt
        self.long_us += dt if inv > 0 else 0
        self.short_us += dt if inv < 0 else 0

    def score(self):
        return dict(internal_us=self.current_ts_us, cash=self._cash, inventory=self._inventory,
                    sweep=self._mark_out_value(), pnl=self._mark_to_market_pnl())

    def _activate_pending_orders_up_to(self, timestamp_us):
        if timestamp_us is None:
            self.before_drain = self.score()
        super()._activate_pending_orders_up_to(timestamp_us)
        if timestamp_us is None:
            self.after_drain = self.score()

    def _notify_fill(self, order, quantity, price):
        trade = self._trades[-1]
        role = 'maker' if trade.maker_order_id == order.order_id else 'taker'
        self.counts['matches_' + role] += 1
        self.volume[role] += quantity
        side = order.side.value
        sign = 1 if order.side == Side.BUY else -1
        self.side_volume[side] += quantity
        self.side_cash[side] -= sign * quantity * price
        self.waits.append(self.current_ts_us - (order.created_at_us - 5000))
        for horizon in self.markouts:
            self.serial += 1
            heapq.heappush(self.pending_marks, (self.current_ts_us + horizon, self.serial,
                                              horizon, sign, price, quantity, side))
        super()._notify_fill(order, quantity, price)

    def _private_notify(self, event):
        self.counts[event.status.value] += 1
        super()._private_notify(event)
        if hasattr(self.strategy, 'inventory'):
            assert self.strategy.inventory == self._inventory, 'private inventory mismatch'
            assert self.strategy.cash == self._cash, 'private cash mismatch'
            self.ledger_checks += 1
        self.max_abs_inventory = max(self.max_abs_inventory, abs(self._inventory))

    def _emit_public_snapshot(self):
        super()._emit_public_snapshot()
        bids = [o for o in self._visible_orders(Side.BUY) if o.owner == 'market']
        asks = [o for o in self._visible_orders(Side.SELL) if o.owner == 'market']
        self.mid = (bids[0].price + asks[0].price)/2 if bids and asks and bids[0].price < asks[0].price else None
        if self.current_ts_us >= self.start_us and self.anchor is None:
            self.anchor = self.mid
        while self.pending_marks and self.pending_marks[0][0] <= self.current_ts_us:
            target, _, h, sign, price, quantity, side = heapq.heappop(self.pending_marks)
            if self.mid is not None:
                self.markouts[h].append((sign*(self.mid-price), quantity,
                                         self.current_ts_us-target, side))
        if hasattr(self.strategy, 'orders'):
            for side in (Side.BUY, Side.SELL):
                records = [r for r in self.strategy.orders.values() if r['side'] == side]
                assert len(records) <= 1, 'more than one side slot'
                sign = 1 if side == Side.BUY else -1
                assert sign*self._inventory + sum(r['remaining'] for r in records) <= 90


def observe(run_dir):
    run_dir = Path(run_dir)
    provenance = json.loads((run_dir/'provenance.json').read_text())
    strategy = load_strategy_from_file(run_dir/'strategy.py')
    begin = time.monotonic()
    sim = Observer(strategy, SimulationConfig(**SETTINGS), provenance['window']['start_us'])
    actual = sim.run(Path(provenance['logs'])/'prefix.csv').model_dump(mode='json')
    expected = json.loads((run_dir/'result.json').read_text())
    assert actual == expected, 'observer diverged from official CLI result'
    markouts = []
    total_matches = sum(sim.volume.values())  # q1 here; coverage also explicit below
    for h, rows in sim.markouts.items():
        count = len(rows)
        markouts.append(dict(horizon_us=h, covered_matches=count,
                            total_matches=sum(sim.counts[k] for k in ('matches_maker','matches_taker')),
                            censored_or_missing_mid=sum(sim.counts[k] for k in ('matches_maker','matches_taker'))-count,
                            mean_ticks=sum(v for v,_,_,_ in rows)/count if count else None,
                            quantity_weighted_ticks=sum(v*q for v,q,_,_ in rows)/sum(q for _,q,_,_ in rows) if rows else None,
                            max_observation_delay_us=max((d for _,_,d,_ in rows),default=None),
                            buy_mean_ticks=sum(v for v,_,_,s in rows if s=='B')/sum(s=='B' for _,_,_,s in rows) if any(s=='B' for _,_,_,s in rows) else None,
                            sell_mean_ticks=sum(v for v,_,_,s in rows if s=='A')/sum(s=='A' for _,_,_,s in rows) if any(s=='A' for _,_,_,s in rows) else None))
    waits = sorted(sim.waits)
    sweep = sim._mark_out_value()
    output = dict(official_cli_result_parity=True, observer_runtime_s=time.monotonic()-begin,
                  ledger_private_checks=sim.ledger_checks, lifecycle_and_matches=dict(sim.counts),
                  role_volume=dict(sim.volume), side_volume=dict(sim.side_volume),side_cash=dict(sim.side_cash),
                  fill_wait_us=dict(count=len(waits),mean=sum(waits)/len(waits) if waits else None,
                                    q95=waits[min(len(waits)-1,int(.95*len(waits)))] if waits else None),
                  markouts=markouts,markout_reference='first valid market-only visible midpoint callback at/after fill+h; missing mid censored; not executable PnL',
                  time_weighted_abs_inventory=sim.area/sim.duration if sim.duration else 0,
                  active_duration_us=sim.duration,long_duration_us=sim.long_us,short_duration_us=sim.short_us,
                  max_abs_inventory=sim.max_abs_inventory,terminal_sweep=sweep,
                  before_drain=sim.before_drain,after_drain=sim.after_drain,
                  eof_delta_pnl=sim.after_drain['pnl']-sim.before_drain['pnl'],
                  anchor_mid=sim.anchor,terminal_visible_market_mid=sim.mid,
                  inventory_drift_contribution=actual['inventory']*(sim.mid-sim.anchor) if sim.mid is not None and sim.anchor is not None else None,
                  cash_plus_inventory_at_anchor=actual['cash']+actual['inventory']*sim.anchor if sim.anchor is not None else None,
                  sweep_minus_terminal_mid=sweep-actual['inventory']*sim.mid if sim.mid is not None else None)
    dump(run_dir/'diagnostics.json', output)
    return output
