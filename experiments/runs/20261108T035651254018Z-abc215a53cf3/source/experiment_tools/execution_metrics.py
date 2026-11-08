"""Read-only HB execution observer. Future marks never enter policy state."""
from collections import deque
import resource


class ExecutionObserver:
    def __init__(self, strategy):
        self.strategy = strategy
        self.sleeves = getattr(strategy, 'EXECUTION_SLEEVES', {8: 'take', 9: 'unwind'})
        self.groups = {}
        self.pending = deque()
        self.mid = None
        self.spread = 0
        self.requested_take_lots = 0
        self.take_orders = 0
        self.take_filled_orders = set()
        self.fills = 0
        self.max_pending_marks = 0
        self.original_public = strategy.on_order_book_change
        self.original_private = strategy.on_private_order_update
        strategy.on_order_book_change = self.public
        strategy.on_private_order_update = self.private
        self.seen_takes = set()

    def public(self, snapshot, trades):
        bid = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
        ask = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
        if bid is not None and ask is not None:
            self.mid = (bid + ask) / 2
            self.spread = ask - bid
            while self.pending and self.pending[0][0] <= snapshot.timestamp_us:
                due, group, sign, price, quantity = self.pending.popleft()
                row = self.groups[group]
                row['markout_1s_sum'] += quantity * sign * (self.mid - price)
                row['markout_1s_lots'] += quantity
        self.original_public(snapshot, trades)
        for oid, order in self.strategy.orders.items():
            if self.sleeves.get(order[4]) in ('take', 'jump', 'stale') and oid not in self.seen_takes:
                self.seen_takes.add(oid)
                self.requested_take_lots += order[2]
                self.take_orders += 1

    def private(self, event):
        order = self.strategy.orders.get(event.order_id)
        if order is not None and event.filled_quantity:
            sign, _, _, state, kind = order
            sleeve = self.sleeves.get(kind, 'maker')
            bucket = 's1' if self.spread == 1 else ('s2' if self.spread == 2 else 's3plus')
            group = sleeve + '_' + bucket + ('_cancel_inflight' if state == 2 else '_normal')
            row = self.groups.setdefault(group, dict(cash=0.0, inventory=0, volume=0,
                matches=0, markout_1s_sum=0.0, markout_1s_lots=0))
            quantity = event.filled_quantity
            row['cash'] -= sign * quantity * event.fill_price
            row['inventory'] += sign * quantity
            row['volume'] += quantity
            row['matches'] += 1
            self.fills += 1
            self.pending.append((event.timestamp_us + 1000000, group, sign, event.fill_price, quantity))
            self.max_pending_marks = max(self.max_pending_marks, len(self.pending))
            if sleeve in ('take', 'jump', 'stale'):
                self.take_filled_orders.add(event.order_id)
        self.original_private(event)

    def finish(self, engine, result):
        from simulator.models import Side
        bid = next((o.price for o in engine.book.iter_levels(Side.BUY) if o.owner == 'market'), None)
        ask = next((o.price for o in engine.book.iter_levels(Side.SELL) if o.owner == 'market'), None)
        terminal_mid = (bid + ask) / 2 if bid is not None and ask is not None else None
        for row in self.groups.values():
            row['terminal_mark_pnl'] = row['cash'] + row['inventory'] * result.mark_price
            row['markout_1s_per_lot'] = row['markout_1s_sum'] / row['markout_1s_lots'] if row['markout_1s_lots'] else None
        return dict(groups=self.groups, requested_take_lots=self.requested_take_lots,
            take_orders=self.take_orders, take_filled_orders=len(self.take_filled_orders),
            take_order_fill_rate=len(self.take_filled_orders)/self.take_orders if self.take_orders else None,
            own_fill_events=self.fills, unmarked_eof_lots=sum(x[4] for x in self.pending),
            max_pending_marks=self.max_pending_marks,
            terminal_mid=terminal_mid, terminal_sweep_cost=result.inventory*(terminal_mid-result.mark_price) if terminal_mid is not None else None,
            attribution_residual=result.pnl+result.breach_penalty-sum(x['terminal_mark_pnl'] for x in self.groups.values()),
            penalty_seconds=result.breach_penalty/10000,
            peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
            strategy_stats=self.strategy.stats())
