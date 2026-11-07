"""Causal market-only features, embedded verbatim in runtime exports."""
import math


class Features:
    def __init__(self, levels=1):
        self.levels = levels
        self.previous = None
        self.last_us = None
        self.ofi = 0.0
        self.flow = 0.0
        self.value = [0.0] * (3 + 6*(levels-1))

    def update(self, snapshot, trades):
        books = []
        for orders in (snapshot.bids, snapshot.asks):
            book = {}
            for order in orders:
                if order.owner == 'market':
                    book[order.price] = book.get(order.price, 0) + order.quantity
            books.append(book)
        bids, asks = books
        now = snapshot.timestamp_us
        dt = 0 if self.last_us is None else now-self.last_us
        if dt < 0:
            raise ValueError('Nonchronological snapshot')
        decay = math.exp(-dt/250000)
        self.last_us = now
        self.ofi *= decay
        self.flow *= decay
        self.flow += sum((1 if t.book_side == 'ask' else -1)*t.quantity for t in trades
                         if t.maker_owner == 'market' and t.taker_owner == 'market')
        if not bids or not asks or max(bids) >= min(asks):
            self.previous = None
            self.ofi = 0.0
            self.flow = 0.0
            self.value = [0.0] * (3+6*(self.levels-1))
            return None
        b, a = max(bids), min(asks)
        B, A = bids[b], asks[a]
        if self.previous is not None:
            pb, pa = self.previous
            b0, a0 = max(pb), min(pa)
            self.ofi += (B if b > b0 else -pb[b0] if b < b0 else B-pb[b0])
            self.ofi += (pa[a0] if a > a0 else -A if a < a0 else pa[a0]-A)
        depth = max(1, (B+A)/2)
        value = [(B-A)/(B+A), self.ofi/depth, self.flow/depth]
        # Occupied-price rank, price-aligned increments only on common visibility.
        # Missing/new/cutoff prices reset: disappearance is never an inferred cancel.
        for index, book in enumerate(books):
            ranked = sorted(book, reverse=index == 0)
            old = None if self.previous is None else self.previous[index]
            for rank in range(1, self.levels):
                p = ranked[rank] if len(ranked) > rank else None
                valid = p is not None and old is not None and p in old
                delta = (book[p]-old[p])*(1 if index == 0 else -1) if valid else 0
                offset = abs(p-ranked[0]) if p is not None else 0
                value.extend([delta/depth, float(valid), offset])
        self.previous = (bids, asks)
        self.value = value
        return value
