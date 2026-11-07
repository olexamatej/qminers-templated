"""Markout tables from diag.py output.

    uv run python <this> logs/hbexec/diag_base_f0.npz [...]

Markout of a fill at horizon h (per lot, ticks) = sign * (market mid at fill_ts + h - fill price).
`edge` = h = 0 using the last market mid before the fill. Groups: order kind (touch / behind / improve /
unwind), reducing vs increasing |inventory|, inventory before the fill, fill size, forecast in our
favour, spread, order age.
"""
import sys

import numpy as np
import pandas as pd

H = (0, 0.1, 1, 5, 30, 120)


def load(path):
    z = np.load(path)
    b = z['book']
    b = b[(b[:, 1] > 0) & (b[:, 2] > b[:, 1])]
    f = z['fills']
    ts = b[:, 0]
    mid = (b[:, 1] + b[:, 2]) / 2.0
    d = pd.DataFrame(f, columns=['ts', 'sign', 'price', 'qty', 'kind', 'inv', 'pred', 'ahead', 'b1', 'a1',
                                 'sent', 'rem', 'oqty'])
    t = d.ts.values.astype(np.int64)
    pre = np.searchsorted(ts, t, side='left') - 1
    for h in H:
        idx = pre if h == 0 else np.searchsorted(ts, t + int(h * 1e6), side='right') - 1
        d[f'mo{h}'] = d.sign * (mid[idx] - d.price) * d.qty
    d['spread'] = (b[:, 2] - b[:, 1])[pre]
    d['red'] = np.where(d.sign * d.inv < 0, 'red', np.where(d.inv == 0, 'zero', 'inc'))
    d['absinv'] = pd.cut(d.inv.abs(), [-1, 0, 50, 90, 99, 100, 1000])
    d['qbin'] = pd.cut(d.qty, [0, 10, 50, 100, 150, 200, 1000])
    d['pfav'] = pd.cut(d.sign * d.pred, [-9, -0.5, -0.2, 0, 0.2, 0.5, 9])
    d['age_ms'] = pd.cut((d.ts - d.sent) / 1000, [-1e9, 10, 50, 200, 1000, 5000, 1e12])
    d['kind'] = d.kind.astype(int)
    d['fold'] = path
    return d


def table(d, by):
    g = d.groupby(by, observed=True)
    out = g.agg(n=('qty', 'size'), vol=('qty', 'sum'), **{f'mo{h}': (f'mo{h}', 'sum') for h in H})
    for h in H:
        out[f'pl{h}'] = (out[f'mo{h}'] / out.vol).round(3)
    out['vol%'] = (100 * out.vol / out.vol.sum()).round(1)
    cols = ['n', 'vol', 'vol%'] + [f'pl{h}' for h in H] + ['mo120']
    return out[cols]


def main():
    d = pd.concat([load(p) for p in sys.argv[1:]], ignore_index=True)
    pd.set_option('display.width', 220)
    pd.set_option('display.max_columns', 30)
    print('fills', len(d), 'vol', d.qty.sum(), 'sum mo120', round(d.mo120.sum()))
    for by in (['kind'], ['red'], ['kind', 'red'], ['absinv'], ['qbin'], ['pfav'], ['spread'], ['age_ms'],
               ['red', 'pfav']):
        print('\n== by', by)
        print(table(d, by))


if __name__ == '__main__':
    main()
