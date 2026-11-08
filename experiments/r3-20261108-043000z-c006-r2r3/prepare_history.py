"""Explicit user-authorized use of the fully explored Round 2 archive."""
from pathlib import Path
import hashlib
import json
import numpy as np
from experiment_tools import hb25
from experiment_tools.time_splits import Fold
from experiment_tools.attribution import resolve_attribution

ROOT = Path.cwd()
OUT = ROOT / 'experiments/r3-20261108-043000z-c006-r2r3'
SHA = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
DATA = ROOT / f'data/snapshots/{SHA}.csv'
assert hashlib.sha256(DATA.read_bytes()).hexdigest() == SHA
CACHE = ROOT / 'logs/c006-r2r3-training/r2'
hb25.prepare(DATA, CACHE, 5999996014, all_trades=True)
z = np.load(CACHE / 'labels.npz')
f = Fold('historical', 0, ((67, 5999996014),), (6000000000, 6000000001))
m = f.training_mask(z['information_start'], z['information_end']) & z['label_available']
x = np.load(CACHE / 'features.npy', mmap_mode='r')[m]
y = z['y'][m]
# QR compression is an exact sufficient representation for stable pooled OLS;
# retain raw targets here and demean globally when appending each R3 prefix.
q, r = np.linalg.qr(x, mode='reduced')
artifact = {'schema': 'hb25-historical-qr-v1', 'dataset': SHA,
 'flow_contract': 'all-trades-original-timestamps-v1', 'feature_order': list(hb25.FEATURES),
 'training': [67, 5999996014], 'rows': int(m.sum()),
 'r': r.tolist(), 'qty': (q.T @ y).tolist(), 'qt1': q.sum(axis=0).tolist(),
 'target_sum': float(y.sum()), 'source_sha256': hashlib.sha256(Path(hb25.__file__).read_bytes()).hexdigest(),
 'attribution': resolve_attribution(ROOT).model_dump(),
 'authorization': 'User explicitly requested historical R2 + R3 training, 2026-11-08.'}
(OUT / 'r2-hb25-history.json').write_text(json.dumps(artifact, indent=2)+'\n')
print('Historical rows:', int(m.sum()), flush=True)
