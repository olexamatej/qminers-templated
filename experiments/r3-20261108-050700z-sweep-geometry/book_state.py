"""Public visible liquidity curves, with censored missing depth."""
from math import nan


def sweep(orders, sign, size):
    touch = orders[0].price
    left, cost = size, 0
    for order in orders:
        quantity = min(left, order.quantity)
        cost += quantity * sign * (order.price - touch)
        left -= quantity
        if left == 0:
            break
    return (cost + 20 * left) / size, left / size


def geometry(snapshot):
    bids = [o for o in snapshot.bids if o.owner == 'market']
    asks = [o for o in snapshot.asks if o.owner == 'market']
    if not bids or not asks or bids[0].price >= asks[0].price:
        return (nan,) * 4
    bc, bm = sweep(bids, -1, 1000)
    ac, am = sweep(asks, 1, 1000)
    small = sweep(asks, 1, 100)[0] - sweep(bids, -1, 100)[0]
    bdeep = sum(o.quantity for o in bids if o.price < bids[0].price - 1)
    adeep = sum(o.quantity for o in asks if o.price > asks[0].price + 1)
    return ac - bc, small, am - bm, (bdeep - adeep) / max(1, bdeep + adeep)
