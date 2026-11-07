"""Extract market trades + row times from data/round2.csv into sweep/trades.npz.

Book replay keeps per-price FIFO so cancels of (partially) filled orders remove
the right remaining volume. Total traded volume per aggressor side then matches
what the simulator reports in the public `trades` list for market-vs-market
matches (book_side 'ask' = aggressive buy, 'bid' = aggressive sell). Research
sanity check of the intensity-gate fire counts only — no simulator backtest.
"""
import csv
import heapq
import sys
from collections import deque

import numpy as np


def main(csv_path, out_path):
    # level: price -> [total_qty, deque of [order_id, remaining]]
    levels = {True: {}, False: {}}       # keyed by is_buy (the resting side)
    heaps = {True: [], False: []}        # bids: negated price (max-heap), asks: min-heap
    orders = {}                          # order_id -> [is_buy, price, remaining] or None if consumed
    row_ts = []
    t_ts, t_ask, t_qty, t_row = [], [], [], []
    with open(csv_path, newline='') as f:
        rd = csv.DictReader(f)
        for idx, row in enumerate(rd):
            ts = round(float(row['Time']) * 1_000_000)
            row_ts.append(ts)
            if row['Operation'] == 'Cancel':
                o = orders.pop(row['OrderId'], None)
                if o is not None:
                    is_buy, price, rem = o
                    lv = levels[is_buy].get(price)
                    if lv is not None and rem:
                        lv[0] -= rem
                    # the FIFO entry lingers with a stale id; consumption skips ids
                    # no longer present in `orders`.
                continue
            is_buy = row['Side'] == 'B'
            vol = int(row['Volume'])
            price = int(row['Price'])
            opp = not is_buy                       # resting side being taken
            heap = heaps[opp]
            take_side_book = 1 if is_buy else 0    # aggressive buy hits the ask book
            while vol and heap:
                p = -heap[0] if opp else heap[0]   # bids heap stores negated prices
                lv = levels[opp].get(p)
                if lv is None or lv[0] <= 0:
                    heapq.heappop(heap)
                    levels[opp].pop(p, None)
                    continue
                if (take_side_book and p > price) or (not take_side_book and p < price):
                    break
                dq = lv[1]
                while dq and dq[0][0] not in orders:   # drop already-filled entries
                    dq.popleft()
                take = vol if vol < lv[0] else lv[0]
                need = take
                while need and dq:
                    oid, orem = dq[0]
                    m = need if need < orem else orem
                    o = orders.get(oid)
                    if o is None:
                        dq.popleft()
                        continue
                    if m == orem:
                        dq.popleft()
                        del orders[oid]
                    else:
                        dq[0][1] = orem - m
                        o[2] = orem - m
                    lv[0] -= m
                    need -= m
                    t_ts.append(ts)
                    t_ask.append(take_side_book)
                    t_qty.append(m)
                    t_row.append(idx)
                vol -= take
            if row['Lifespan'] == 'G' and vol:
                lv = levels[is_buy].get(price)
                if lv is None:
                    lv = [0, deque()]
                    levels[is_buy][price] = lv
                    heapq.heappush(heaps[is_buy], -price if is_buy else price)
                lv[0] += vol
                lv[1].append([row['OrderId'], vol])
                orders[row['OrderId']] = [is_buy, price, vol]
    np.savez(out_path, row_ts=np.array(row_ts, dtype=np.int64),
             t_ts=np.array(t_ts, dtype=np.int64), t_ask=np.array(t_ask, dtype=np.int8),
             t_qty=np.array(t_qty, dtype=np.int64), t_row=np.array(t_row, dtype=np.int64))
    print('rows', len(row_ts), 'trades', len(t_ts), 'vol', sum(t_qty))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
