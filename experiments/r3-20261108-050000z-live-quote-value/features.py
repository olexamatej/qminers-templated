from pathlib import Path
import numpy as np


def features(f):
    data = np.load(Path(__file__).with_name('observations.npz'))
    time = np.asarray(f['timestamp_us'], dtype=np.int64)
    index = np.searchsorted(data['timestamp_us'], time, side='right') - 1
    return {key:np.where(index >= 0, data[key][np.maximum(index, 0)], np.nan)
            for key in data.files if key != 'timestamp_us'}
