from pathlib import Path
import numpy as np


def features(f):
    here = Path(__file__).resolve().parent
    time = np.asarray(f['timestamp_us'], dtype=np.int64)
    out = {}
    sources = [(here/'observations.npz', None),
               (here.parent/'r3-20261108-050000z-live-quote-value/observations.npz',
                ('parent_pred', 'parent_fv', 'parent_r3'))]
    for path, columns in sources:
        with np.load(path) as data:
            index = np.searchsorted(data['timestamp_us'], time, side='right') - 1
            for key in columns or [k for k in data.files if k != 'timestamp_us']:
                out[key] = np.where(index >= 0, data[key][np.maximum(index, 0)], np.nan)
    return out
