"""PnL of continuous replays per window (default: initial 1350 s + the five WF fold windows) and top-second concentration."""
import sys, pandas as pd, numpy as np
edges = [0, 1350, 1800, 2250, 2700, 3150, 3600]
for dr in sys.argv[1:]:
    p = pd.read_csv(f'{dr}/pnl.csv').set_index('elapsed_s').pnl
    w = [p[(p.index <= b)].iloc[-1] - (p[(p.index <= a)].iloc[-1] if a else 0) for a, b in zip(edges[:-1], edges[1:])]
    d = p.diff().dropna(); top = d.abs().sort_values(ascending=False).index[:5]
    print(f'{dr.split("/")[-1]:14s} total {p.iloc[-1]:>8.0f} | ' + ' '.join(f'[{a},{b}) {x:>7.0f}' for a, b, x in zip(edges[:-1], edges[1:], w))
          + f' | top-5 seconds {d[top].sum():+.0f}; without them {p.iloc[-1] - d[top].sum():+.0f}')
