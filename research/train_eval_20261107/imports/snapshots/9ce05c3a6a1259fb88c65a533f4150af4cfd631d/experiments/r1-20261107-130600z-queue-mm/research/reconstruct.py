"""Reconstruct the market-only book from a tape and dump per-event top-of-book features.

Usage: python reconstruct.py <tape.csv> <out.npz>
Market-only replay (no user orders), price-time matching identical to the engine.
"""
import csv
import sys
from collections import OrderedDict, deque

import numpy as np


def main(path, out):
    bids = {}  # price -> OrderedDict(order_id -> qty)
    asks = {}
    where = {}  # order_id -> (side, price)
    T = []; BB = []; BA = []; BQ = []; AQ = []; TRQ = []; TRS = []; TRP = []; OP = []
    bb = None; ba = None

    def best_bid():
        return max(bids) if bids else None

    def best_ask():
        return min(asks) if asks else None

    with open(path) as fh:
        r = csv.reader(fh)
        next(r)
        for row in r:
            t = float(row[0]); op = row[1]; oid = row[2]
            trade_q = 0; trade_sign = 0; trade_px = 0.0
            if op == 'Insert':
                side = row[3]; vol = int(row[4]); px = int(row[5]); ioc = row[6] == 'F'
                if side == 'B':
                    while vol > 0 and asks:
                        a = min(asks)
                        if a > px:
                            break
                        lvl = asks[a]
                        while vol > 0 and lvl:
                            k, q = next(iter(lvl.items()))
                            x = min(q, vol)
                            vol -= x; trade_q += x; trade_px += x * a
                            if x == q:
                                del lvl[k]; del where[k]
                            else:
                                lvl[k] = q - x
                        if not lvl:
                            del asks[a]
                    trade_sign = 1 if trade_q else 0
                    if vol > 0 and not ioc:
                        bids.setdefault(px, OrderedDict())[oid] = vol; where[oid] = ('B', px)
                else:
                    while vol > 0 and bids:
                        b = max(bids)
                        if b < px:
                            break
                        lvl = bids[b]
                        while vol > 0 and lvl:
                            k, q = next(iter(lvl.items()))
                            x = min(q, vol)
                            vol -= x; trade_q += x; trade_px += x * b
                            if x == q:
                                del lvl[k]; del where[k]
                            else:
                                lvl[k] = q - x
                        if not lvl:
                            del bids[b]
                    trade_sign = -1 if trade_q else 0
                    if vol > 0 and not ioc:
                        asks.setdefault(px, OrderedDict())[oid] = vol; where[oid] = ('A', px)
                opc = (1 if side == 'B' else 2) * (10 if ioc else 1)
            else:
                w = where.pop(oid, None)
                if w is not None:
                    s, px = w
                    book = bids if s == 'B' else asks
                    lvl = book[px]
                    del lvl[oid]
                    if not lvl:
                        del book[px]
                opc = 0
            b = max(bids) if bids else 0
            a = min(asks) if asks else 0
            T.append(t); BB.append(b); BA.append(a)
            BQ.append(sum(bids[b].values()) if b else 0)
            AQ.append(sum(asks[a].values()) if a else 0)
            TRQ.append(trade_q); TRS.append(trade_sign); TRP.append(trade_px / trade_q if trade_q else 0.0); OP.append(opc)
    np.savez_compressed(out, t=np.array(T), bb=np.array(BB), ba=np.array(BA), bq=np.array(BQ), aq=np.array(AQ),
                        trq=np.array(TRQ), trs=np.array(TRS), trp=np.array(TRP), op=np.array(OP))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
