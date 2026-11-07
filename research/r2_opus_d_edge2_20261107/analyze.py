"""Fill-bucket analysis of refit replay logs (diagnostic, not a benchmark).

Usage: analyze.py <out.json> <variant>=<logprefix> ...   (logprefix + '-f{k}' holds book.csv/fills.csv/summary.json)
Per fold and bucket (spread class at fill x order kind) reports fills, lots, edge0 = sign*(mid_before - price)*qty,
jump = sign*(first mid after fill - mid_before)*qty, markouts sign*(mid(t+h) - price)*qty for h in HORIZONS,
inventory MTM is not attributed. Spread/mid come from the strategy's last public callback before the fill
(fills.csv b1/a1); mid paths from book.csv (post-callback state). Markout != PnL.
"""
import csv, json, sys
from pathlib import Path
import numpy as np

HORIZONS = (0, 100_000, 1_000_000, 5_000_000, 30_000_000)


def load(prefix, k):
    d = Path(f'{prefix}-f{k}')
    b = np.loadtxt(d / 'book.csv', delimiter=',', skiprows=1, dtype=np.int64)
    f = np.loadtxt(d / 'fills.csv', delimiter=',', skiprows=1, ndmin=2)
    s = json.loads((d / 'summary.json').read_text())
    return b, f, s


def spread_time(b, lo, hi):
    t = b[:, 0]; sp = b[:, 2] - b[:, 1]
    ok = (b[:, 1] > 0) & (b[:, 2] > b[:, 1])
    dt = np.diff(np.append(t, hi)).astype(float)
    tot = dt[ok].sum()
    return {'s1': float(dt[ok & (sp == 1)].sum() / tot), 's2': float(dt[ok & (sp == 2)].sum() / tot),
            's3p': float(dt[ok & (sp >= 3)].sum() / tot)}


def bucket_of(sp, kind):
    sc = 's1' if sp <= 1 else ('s2' if sp == 2 else 's3p')
    if kind == 8:
        kc = 'take'
    elif kind == 9:
        kc = 'unwind'
    elif kind >= 1:
        kc = 'improve'
    elif kind == 0:
        kc = 'touch'
    else:
        kc = 'behind'
    return sc, kc


def analyse(prefix, k):
    b, f, s = load(prefix, k)
    lo, hi = s['window']
    t = b[:, 0]
    ok = (b[:, 1] > 0) & (b[:, 2] > b[:, 1])
    tb = t[ok]; mid = (b[ok, 1] + b[ok, 2]) * 0.5
    out = {'pnl': s['pnl'], 'time': spread_time(b, lo, hi), 'decomp': s['decomp'], 'churn': s['churn'],
           'buckets': {}}
    final_mid = mid[-1]
    for row in f:
        ts, sign, price, qty, kind, invb, pred, b1, a1 = row
        sp = int(a1 - b1); m0 = (a1 + b1) * 0.5
        key = '%s|%s' % bucket_of(sp, int(kind))
        e = out['buckets'].setdefault(key, {'n': 0, 'lots': 0.0, 'edge0': 0.0, 'jump': 0.0,
                                            **{f'mo_{h // 1000}ms': 0.0 for h in HORIZONS}, 'mo_end': 0.0})
        e['n'] += 1; e['lots'] += qty
        e['edge0'] += sign * (m0 - price) * qty
        i = np.searchsorted(tb, ts, side='right')  # first callback strictly after the fill timestamp
        # jump: first mid after the fill that differs from mid_before (or end)
        j = i
        while j < len(mid) and mid[j] == m0 and j - i < 200000:
            j += 1
        mj = mid[j] if j < len(mid) else final_mid
        e['jump'] += sign * (mj - m0) * qty
        for h in HORIZONS:
            ih = np.searchsorted(tb, ts + h, side='right') - 1
            mh = mid[ih] if ih >= 0 else m0
            if h == 0:
                ih = i - 1 if i - 1 >= 0 else 0
                mh = mid[min(i, len(mid) - 1)]  # mid right after the fill's own book update
            e[f'mo_{h // 1000}ms'] += sign * (mh - price) * qty
        e['mo_end'] += sign * (final_mid - price) * qty
    return out


def main():
    outp = sys.argv[1]
    res = {}
    for arg in sys.argv[2:]:
        name, prefix = arg.split('=', 1)
        res[name] = {k: analyse(prefix, k) for k in range(1, 6)}
    Path(outp).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
