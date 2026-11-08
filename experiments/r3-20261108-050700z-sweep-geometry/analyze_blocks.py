"""Retrospective geometry of the parent's largest train PnL blocks."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = '20261108T043535009620Z-774ef3edce7c'
rows = []
for fold in range(1, 6):
    curve = pd.read_csv(ROOT/f'experiments/runs/{RUN}/folds/{fold}/pnl.csv')
    assert curve.timestamp_us.max() <= 3_600_000_000
    curve['delta'] = curve.pnl.diff().fillna(0)
    curve['block'] = curve.timestamp_us // 30_000_000 * 30
    for block, pnl in curve.groupby('block').delta.sum().items():
        rows.append({'fold':fold, 'start_s':int(block), 'pnl':float(pnl)})
rows.sort(key=lambda r:r['pnl'])
data = np.load(HERE/'observations.npz')
parent = np.load(HERE.parent/'r3-20261108-050000z-live-quote-value/observations.npz')
assert np.array_equal(data['timestamp_us'], parent['timestamp_us'])
selected = rows[:3] + rows[-3:]
for row in selected:
    mask = (data['timestamp_us'] >= row['start_s']*1e6) & (data['timestamp_us'] < (row['start_s']+30)*1e6)
    for key in data.files:
        if key != 'timestamp_us':
            row[key+'_mean'] = float(np.nanmean(data[key][mask]))
    row['parent_pred_mean'] = float(np.mean(parent['parent_pred'][mask]))
    row['sweep_sign_agreement'] = float(np.mean(data['sweep1000'][mask]*parent['parent_pred'][mask] > 0))
(HERE/'blocks.json').write_text(json.dumps(selected,indent=2)+'\n')
print(json.dumps(selected,indent=2))
