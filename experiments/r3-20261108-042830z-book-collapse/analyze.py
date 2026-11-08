"""Inspect the three worst/best 30 s C003 train blocks; no holdout access."""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = '20261108T032151840118Z-b932d9b73848'

rows = []
for fold in range(1, 6):
    curve = pd.read_csv(ROOT / f'experiments/runs/{BASE}/folds/{fold}/pnl.csv')
    assert curve.timestamp_us.max() <= 3_600_000_000
    curve['delta'] = curve.pnl.diff().fillna(0)
    curve['start'] = curve.timestamp_us // 30_000_000 * 30
    for start, pnl in curve.groupby('start').delta.sum().items():
        rows.append({'fold': fold, 'start': int(start), 'pnl': float(pnl)})
rows.sort(key=lambda row: row['pnl'])
chosen = rows[:3] + rows[-3:]
(HERE / 'blocks.json').write_text(json.dumps(chosen, indent=2) + '\n')
columns = ['timestamp_us', 'bid', 'ask', 'bid_q', 'ask_q', 'bid_visible',
           'ask_visible', 'signed_trade_lots', 'spread']
features = pd.read_csv(ROOT / 'data/tape_toolbox/round3-train-v1/features.csv.gz', usecols=columns)
assert features.timestamp_us.max() < 3_600_000_000
seconds = []
for row in chosen:
    start = row['start']
    window = features[(features.timestamp_us >= start * 1e6)
                      & (features.timestamp_us < (start + 30) * 1e6)].copy()
    window['second'] = window.timestamp_us // 1_000_000
    summary = window.groupby('second').agg(
        bid_start=('bid', 'first'), bid_end=('bid', 'last'), ask_end=('ask', 'last'),
        bid_visible_mean=('bid_visible', 'mean'), ask_visible_mean=('ask_visible', 'mean'),
        signed_trade_lots=('signed_trade_lots', 'sum'), spread_max=('spread', 'max'))
    summary['block_pnl'] = row['pnl']
    seconds.append(summary)
pd.concat(seconds).to_csv(HERE / 'book_seconds.csv')
print(json.dumps(chosen, indent=2))
