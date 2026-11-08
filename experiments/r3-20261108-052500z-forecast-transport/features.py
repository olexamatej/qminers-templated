from pathlib import Path
import numpy as np


def features(f):
    path=Path(__file__).with_name('observations.npz')
    with np.load(path) as d:
        index=np.searchsorted(d['timestamp_us'], np.asarray(f['timestamp_us']), side='right')-1
        parent=np.where(index>=0,d['parent'][np.maximum(index,0)],np.nan)
        delta=np.where(index>=0,d['delta'][np.maximum(index,0)],np.nan)
    return {'parent':parent,'raw':parent+delta,'mirror':parent-delta}
