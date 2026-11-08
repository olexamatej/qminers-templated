from pathlib import Path
import numpy as np


def book_state(f):
    t = np.asarray(f['timestamp_us'], dtype=np.int64)
    valid = np.asarray(f['valid_book']) > 0
    segment = np.asarray(f['segment_id'])
    depth = np.asarray(f['bid_visible']) + np.asarray(f['ask_visible'])
    lag = np.searchsorted(t, t - 1_000_000, side='right') - 1
    previous = np.maximum(lag, 0)
    keep = valid & (lag >= 0) & valid[previous] & (segment == segment[previous]) & (depth > 0)
    multiplier = np.where(keep, 2*depth[previous]/np.maximum(1, depth+depth[previous]), np.nan)
    dm = np.asarray(f['delta_mid_ticks'], dtype=float)
    variance = np.r_[0., np.cumsum(np.where(valid & np.isfinite(dm), dm*dm, 0.))]
    start = np.searchsorted(t, t - 5_000_000, side='right')
    vol = np.sqrt(np.maximum(0., variance[1:] - variance[start])/5.)
    return multiplier, depth, vol


def features(f):
    path = Path(__file__).resolve().parent.parent/'r3-20261108-050000z-live-quote-value/observations.npz'
    t = np.asarray(f['timestamp_us'], dtype=np.int64)
    with np.load(path) as data:
        index = np.searchsorted(data['timestamp_us'], t, side='right') - 1
        out = {key:np.where(index >= 0, data[key][np.maximum(index, 0)], np.nan)
               for key in ('parent_pred', 'parent_fv', 'parent_r3')}
    multiplier, depth, vol = book_state(f)
    out['pred_vol'] = out['parent_pred'] * vol
    out['depletion_pred'] = out['parent_pred'] * multiplier
    out['depletion_fv'] = out['parent_fv'] * multiplier
    out['thin_pred'] = np.where(np.isfinite(multiplier), out['parent_pred']*np.log1p(200/np.maximum(1,depth)), np.nan)
    return out
