"""Paired 30 s block comparison of two continuous full-tape replays (preregistered in PREREGISTRATION.md).

    uv run python experiments/r3-20261108-042502z-gap-armed-takes/full-tape/compare.py \
        <candidate pnl.csv> <baseline pnl.csv>
"""

import json
import sys

import numpy as np
import pandas as pd

SEGMENTS = {'train (in-sample)': (0, 3600), 'validation': (3600, 4800), 'test': (4800, 6000),
            'unseen [3600, end)': (3600, 6000), 'whole tape': (0, 6000)}
BLOCK = 30


def curve(path):
    df = pd.read_csv(path)
    return df.set_index('elapsed_s')['pnl']


def at(c, t):
    """PnL at the last curve point at or before t."""
    i = c.index.searchsorted(t, side='right') - 1
    return float(c.iloc[max(i, 0)])


def main():
    cand, base = curve(sys.argv[1]), curve(sys.argv[2])
    end = min(cand.index[-1], base.index[-1])
    out = {}
    for name, (a, b) in SEGMENTS.items():
        b = min(b, end)
        edges = np.arange(a, b, BLOCK).tolist() + [b]
        d = np.array([(at(cand, e1) - at(cand, e0)) - (at(base, e1) - at(base, e0))
                      for e0, e1 in zip(edges[:-1], edges[1:])])
        n = len(d)
        t = d.mean() / (d.std(ddof=1) / np.sqrt(n)) if n > 1 and d.std(ddof=1) > 0 else float('nan')
        top3 = np.sort(d)[::-1][:3].sum()
        out[name] = {
            'candidate': round(at(cand, b) - at(cand, a), 2), 'baseline': round(at(base, b) - at(base, a), 2),
            'delta': round(float(d.sum()), 2), 'blocks': n, 'paired_t': round(float(t), 3),
            'positive_blocks': int((d > 0).sum()), 'negative_blocks': int((d < 0).sum()),
            'best_block': round(float(d.max()), 2), 'worst_block': round(float(d.min()), 2),
            'top3_share': round(float(top3 / d.sum()), 3) if d.sum() > 0 else None,
        }
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
