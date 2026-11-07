"""Counterfactual passive-fill labels from the tape's FIFO order ids (decision-targeted labels).

    uv run python <this> logs/hdecision/trades.npz logs/hdecision/cf.npz

For every callback t a marginal (1-lot) limit order lands at tau = t + 5 ms at price
P = touch - side*off (off = 0 touch, 1 / 2 ticks back; buy: bid - off, sell: ask + off).
Everything resting at tau is ahead of it, i.e. all market orders with id <= c(tau), the largest
id inserted strictly before tau (ids increase with insertion time). FIFO then gives an exact
fill rule for a marginal order: it is filled by the first trade at or after tau on its book side
that either trades through P or trades at P against a maker younger than the cutoff
(maker id > c). Lexicographic key r = (side-signed price, maker id) turns this into
"first trade j >= j0 with r_j > R", answered with a range-max sparse table + binary lifting.

Output (rows = callbacks, same order as observe_rich / observe_trades): delay_{b,a}{off} (us from
tau to the fill, -1 = never), fpx (fill price = P), mid at callbacks for markouts.
"""
import sys

import numpy as np
import pandas as pd

DATA = '/Users/Matyas.Krejza/Documents/hackathons/qminers-templated/data/snapshots/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.csv'
LAT = 5000
BIG = 10 ** 8


def first_above(r, j0, R):
    """Smallest j >= j0 with r[j] > R (len(r) if none), vectorized over (j0, R)."""
    n = len(r)
    tabs = [r]
    k = 1
    while (1 << k) <= n:
        prev = tabs[-1]
        h = 1 << (k - 1)
        tabs.append(np.maximum(prev[:-h], prev[h:]))
        k += 1
    pos = j0.copy()
    for k in range(len(tabs) - 1, -1, -1):
        t = tabs[k]
        ok = pos < len(t)
        sel = np.nonzero(ok)[0]
        skip = t[pos[sel]] <= R[sel]
        pos[sel[skip]] += 1 << k
    # remaining single elements past the last full block
    while True:
        ok = (pos < n)
        sel = np.nonzero(ok)[0]
        if not len(sel):
            break
        skip = r[pos[sel]] <= R[sel]
        if not skip.any():
            break
        pos[sel[skip]] += 1
    return pos


def main():
    z = np.load(sys.argv[1])
    cb, tr = z['cb'], z['tr']
    ts, bid, ask = cb[:, 0], cb[:, 1], cb[:, 2]
    csv = pd.read_csv(DATA, usecols=['Time', 'Operation', 'OrderId'])
    ins = csv[csv.Operation == 'Insert']
    it = np.round(ins.Time.to_numpy() * 1e6).astype(np.int64)
    iid = ins.OrderId.to_numpy().astype(np.int64)
    assert (np.diff(iid) > 0).all() and (np.diff(it) >= 0).all()
    tau = ts + LAT
    k = np.searchsorted(it, tau, side='left') - 1
    cut = np.where(k >= 0, iid[np.maximum(k, 0)], 0)
    out = {'ts': ts, 'bid': bid, 'ask': ask}
    for side, name, touch in ((-1, 'b', bid), (1, 'a', ask)):
        m = tr[:, 5] == side
        tt, tp, tm = tr[m, 1], tr[m, 2], tr[m, 4]
        r = side * tp * BIG + tm            # sell side: price up is "through"; buy side: price down
        j0 = np.searchsorted(tt, tau, side='left')
        for off in (0, 1, 2):
            P = touch + side * off
            R = side * P * BIG + cut
            j = first_above(r, j0, R)
            hit = (j < len(tt)) & (touch > 0)
            d = np.full(len(ts), -1, dtype=np.int64)
            d[hit] = tt[j[hit]] - tau[hit]
            out[f'delay_{name}{off}'] = d
            print(name, off, 'fill within 1s %.3f  5s %.3f' % (((d >= 0) & (d <= 1e6)).mean(),
                                                            ((d >= 0) & (d <= 5e6)).mean()), flush=True)
    np.savez_compressed(sys.argv[2], **out)


if __name__ == '__main__':
    main()
