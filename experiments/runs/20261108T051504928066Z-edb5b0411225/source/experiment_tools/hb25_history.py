"""Explicit historical R2 QR artifact + prefix-only R3 HB25 OLS.

QR preserves least-squares coefficients while bounding the captured artifact to
26 rows. Historical raw targets are demeaned jointly with each current prefix.
No synthetic cross-round price/feature transitions are introduced.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
from . import hb25
from .store import digest

RECIPE = 'hb25-r2r3-ols-v1'
R2 = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'


# The merge preserves the exact signed-flow recipe and adds disk-backed storage.
EXTRACTION_COMPATIBILITY = {('59ae8c4460f8bfde770c7691e9de8aee9bb3b0e051dc84eb0f588888bfd892dc', 'd65320e6acfcdd79eb6d08b478cdafdcec15939fe30e34fb9ecf42c175caeb99')}

def history(candidate):
    paths = [p for p in candidate.artifacts if p.endswith('/r2-hb25-history.json')]
    if len(paths) != 1:
        raise ValueError('Historical HB25 fit requires one frozen r2-hb25-history.json artifact')
    path = Path(paths[0])
    if digest(path) != candidate.source_sha256[paths[0]]:
        raise ValueError('Historical artifact hash mismatch')
    value = json.loads(path.read_text())
    if (value['schema'] != 'hb25-historical-qr-v1' or value['dataset'] != R2
            or value['training'] != [67, 5999996014]
            or value['flow_contract'] != 'all-trades-original-timestamps-v1'
            or tuple(value['feature_order']) != hb25.FEATURES
            or (value['source_sha256'] != hashlib.sha256(Path(hb25.__file__).read_bytes()).hexdigest()
                and (value['source_sha256'], hashlib.sha256(Path(hb25.__file__).read_bytes()).hexdigest())
                not in EXTRACTION_COMPATIBILITY)):
        raise ValueError('Unsupported historical data or extraction contract')
    r, qty, qt1 = (np.asarray(value[k], dtype=float) for k in ('r', 'qty', 'qt1'))
    if r.shape != (26, 26) or qty.shape != (26,) or qt1.shape != (26,):
        raise ValueError('Historical QR dimension mismatch')
    if not all(np.isfinite(a).all() for a in (r, qty, qt1)) or value['rows'] <= 26:
        raise ValueError('Invalid historical QR statistics')
    return value


def pooled(x, y, h):
    mean = (y.sum() + h['target_sum']) / (len(y) + h['rows'])
    design = np.concatenate((np.asarray(h['r']), x))
    target = np.concatenate((np.asarray(h['qty']) - mean * np.asarray(h['qt1']), y - mean))
    beta, _, rank, _ = np.linalg.lstsq(design, target, rcond=None)
    if rank != 26 or not np.isfinite(beta).all():
        raise ValueError('Historical pooled fit is rank deficient or nonfinite')
    return beta, float(mean)


def fit(fold, cache, directory, h):
    z = np.load(cache / 'labels.npz')
    mask = fold.training_mask(z['information_start'], z['information_end']) & z['label_available']
    if mask.sum() <= 26:
        raise ValueError('Too few current training observations')
    lo, hi = fold.validation
    if np.any(mask & (z['information_end'] >= lo) & (z['information_start'] < hi)):
        raise ValueError('Current training information overlaps validation')
    x = np.load(cache / 'features.npy', mmap_mode='r')[mask]
    beta, mean = pooled(x, z['y'][mask], h)
    result = {'mode': RECIPE, 'intercept': float(beta[0]), 'coef': beta[1:].tolist(),
        'training_rows': int(mask.sum()) + h['rows'], 'current_training_rows': int(mask.sum()),
        'historical_training_rows': h['rows'], 'historical_dataset': h['dataset'],
        'historical_training': h['training'], 'target_mean_removed': mean,
        'fold': fold.to_dict(), 'information_intervals_contained': True,
        'mask_sha256': hashlib.sha256(np.packbits(mask).tobytes()).hexdigest(),
        'scope': 'Historical R2 + current R3 prefix; FV/R3 residual coefficients inherited fixed.'}
    hb25.save(directory / 'fit.json', result)
    return result
