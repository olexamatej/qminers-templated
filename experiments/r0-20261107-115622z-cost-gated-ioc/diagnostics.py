"""Offline IOC observer. Public executable markouts are sampled, never guaranteed exits."""
from simulator.models import OrderStatus, Side


def executable(orders, quantity):
    remaining, value = quantity, 0
    for order in orders:
        if order.owner != 'market':
            continue
        take = min(remaining, order.quantity)
        value += take * order.price
        remaining -= take
        if not remaining:
            return value / quantity
    return None  # No invented depth outside the visible feed.


class Diagnostics:
    def __init__(self, strategy, engine):
        self.strategy, self.engine = strategy, engine
        self.requests, self.matches, self.round_trips = {}, [], []
        self.pending_markouts = []
        self.round_cash = None
        self.round_open_us = None
        public, private, submit = strategy.on_order_book_change, strategy.on_private_order_update, strategy.submit

        def check():
            assert (strategy.inventory, strategy.cash) == (engine._inventory, engine._cash)
            assert len(strategy.orders) <= 1
            assert strategy.inventory + strategy.reserved(Side.BUY) <= strategy.hard_limit
            assert strategy.inventory - strategy.reserved(Side.SELL) >= -strategy.hard_limit

        def on_submit(side, price, quantity, purpose, decision_best=None):
            oid = submit(side, price, quantity, purpose, decision_best)
            if oid is not None:
                self.requests[oid] = dict(sent_us=strategy.now_us(), purpose=purpose,
                    requested_quantity=strategy.orders[oid]['remaining'], limit_price=price,
                    decision_best=price if decision_best is None else decision_best,
                    filled_quantity=0, terminal=None)
            return oid

        def on_private(event):
            rec = strategy.orders.get(event.order_id)
            row = self.requests.get(event.order_id)
            before, cash = strategy.inventory, strategy.cash
            if row is not None:
                if event.status in (OrderStatus.FILLED, OrderStatus.PARTIALLY_FILLED):
                    sign = 1 if rec['side'] == Side.BUY else -1
                    match = dict(timestamp_us=event.timestamp_us, order_id=event.order_id,
                        purpose=rec['purpose'], sign=sign, quantity=event.filled_quantity,
                        price=event.fill_price, decision_best=row['decision_best'],
                        adverse_entry_drift_ticks=sign*(event.fill_price-row['decision_best']),
                        wait_us=event.timestamp_us-row['sent_us'], executable_markout_ticks=None,
                        markout_observed_us=None)
                    self.matches.append(match)
                    self.pending_markouts.append(match)
                    row['filled_quantity'] += event.filled_quantity
                    if before == 0:
                        self.round_cash, self.round_open_us = cash, event.timestamp_us
                if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
                    row['terminal'] = event.status.value
                    row['terminal_us'] = event.timestamp_us
            private(event)
            if before != 0 and strategy.inventory == 0:
                self.round_trips.append(dict(pnl=strategy.cash-self.round_cash,
                    holding_us=event.timestamp_us-self.round_open_us))
                self.round_cash = self.round_open_us = None
            check()

        def on_public(snapshot, trades):
            waiting = []
            for match in self.pending_markouts:
                if snapshot.timestamp_us >= match['timestamp_us'] + strategy.horizon_us:
                    price = executable(snapshot.bids if match['sign'] == 1 else snapshot.asks, match['quantity'])
                    if price is not None:
                        match['executable_markout_ticks'] = match['sign']*(price-match['price'])
                        match['markout_observed_us'] = snapshot.timestamp_us
                        continue
                waiting.append(match)
            self.pending_markouts = waiting
            public(snapshot, trades)
            check()

        strategy.submit = on_submit
        strategy.on_private_order_update = on_private
        strategy.on_order_book_change = on_public

    def finish(self, result):
        entries = [r for r in self.requests.values() if r['purpose']=='entry']
        measured = [m for m in self.matches if m['purpose']=='entry' and m['executable_markout_ticks'] is not None]
        quantity = sum(m['quantity'] for m in measured)
        return dict(counts=self.strategy.stats, requests=self.requests, matches=self.matches,
            round_trips=self.round_trips,
            entry_order_fill_probability=sum(r['filled_quantity']>0 for r in entries)/len(entries) if entries else None,
            entry_quantity_fill_ratio=sum(r['filled_quantity'] for r in entries)/sum(r['requested_quantity'] for r in entries) if entries else None,
            entry_executable_markout_hit_rate=sum(m['executable_markout_ticks']>0 for m in measured)/len(measured) if measured else None,
            mean_entry_executable_markout_ticks=sum(m['quantity']*m['executable_markout_ticks'] for m in measured)/quantity if quantity else None,
            markout_missing=len(self.pending_markouts),
            completed_round_trip_hit_rate=sum(r['pnl']>0 for r in self.round_trips)/len(self.round_trips) if self.round_trips else None,
            notional_turnover=sum(m['price']*m['quantity'] for m in self.matches),
            maker_quantity=0,taker_quantity=sum(m['quantity'] for m in self.matches),
            inventory=result.inventory,penalty=result.breach_penalty,ledger_parity=True,
            terminal_open_round_trip=self.round_cash is not None,
            interpretation='IOC-only private matches include EOF. Executable markouts use first valid visible market-side public book in/after fill+250ms; observed timestamp retained. These are counterfactual markouts, separate from actual cash round trips. Missing depth/EOF censored.')
