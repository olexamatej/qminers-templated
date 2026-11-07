"""Timestamp-based CV and training information-interval containment (microseconds)."""
from dataclasses import dataclass, asdict

US = 1_000_000
DEVELOPMENT_END = 9600 * US
LOOKBACK = 60 * US
LABEL_END = 1_005_000  # 5 ms landing + 1 s forecast
EMBARGO = 5_000

@dataclass(frozen=True)
class Fold:
    method: str
    fold: int
    training: tuple[tuple[int, int], ...]
    validation: tuple[int, int]

    def to_dict(self):
        return asdict(self)

    def training_mask(self, information_start, information_end):
        import numpy as np
        mask = np.zeros(len(information_start), dtype=bool)
        for lo, hi in self.training:
            mask |= (information_start >= lo) & (information_end < hi)
        return mask


def folds():
    result = []
    for k in range(5):
        lo, hi = k * 1920 * US, (k + 1) * 1920 * US
        train = tuple((a, b) for a, b in ((0, max(0, lo - EMBARGO)),
                                         (min(DEVELOPMENT_END, hi + EMBARGO), DEVELOPMENT_END)) if b > a)
        result.append(Fold('purged_kfold', k + 1, train, (lo, hi)))
    for method in ('expanding', 'rolling'):
        for k in range(5):
            end = (3600 + 1200 * k) * US
            start = 0 if method == 'expanding' else 1200 * k * US
            result.append(Fold(method, k + 1, ((start, end),), (end, end + 1200 * US)))
    return result


def make_folds(method, *, start_us, end_us, count=5, initial_train_fraction=0.375,
               training_window_us=None, embargo_us=0):
    """Reusable train-scope schedules; callers supply the locked train boundaries.

    Purge feature/label overlap separately with Fold.training_mask and actual
    information intervals. Embargo is an additional time gap, not a lookback.
    """
    import math
    if method not in ('expanding', 'rolling', 'purged_kfold'):
        raise ValueError('Unknown training method')
    for value in (start_us, end_us, count, embargo_us):
        if type(value) is not int:
            raise ValueError('Boundaries, fold count and embargo must be integer microseconds')
    if start_us < 0 or end_us <= start_us or count < 1 or embargo_us < 0:
        raise ValueError('Invalid training interval, fold count or embargo')
    if not math.isfinite(initial_train_fraction) or not 0 < initial_train_fraction < 1:
        raise ValueError('Initial training fraction must be between zero and one')
    if training_window_us is not None and (type(training_window_us) is not int or training_window_us <= 0):
        raise ValueError('Rolling training window must be positive integer microseconds')
    if training_window_us is not None and method != 'rolling':
        raise ValueError('A training window is only applicable to rolling')
    if method == 'purged_kfold':
        if count < 2 or end_us - start_us < count:
            raise ValueError('Purged K-Fold needs at least two nonempty validation blocks')
        bounds = [start_us + (end_us-start_us)*k//count for k in range(count+1)]
        result = []
        for k in range(count):
            lo, hi = bounds[k:k+2]
            train = tuple((a, b) for a, b in ((start_us, max(start_us, lo-embargo_us)),
                                             (min(end_us, hi+embargo_us), end_us)) if a < b)
            if not train:
                raise ValueError('Embargo leaves no training observations')
            result.append(Fold(method, k+1, train, (lo, hi)))
        return result
    first = start_us + int((end_us-start_us)*initial_train_fraction)
    if first-start_us <= embargo_us or end_us-first < count:
        raise ValueError('Training segment too short for the requested walk-forward schedule')
    bounds = [first + (end_us-first)*k//count for k in range(count+1)]
    width = training_window_us or first-start_us-embargo_us
    if method == 'rolling' and width > first-start_us-embargo_us:
        raise ValueError('Rolling training window exceeds the history available for the first fold')
    return [Fold(method, k+1, ((start_us if method == 'expanding' else bounds[k]-embargo_us-width,
                               bounds[k]-embargo_us),), (bounds[k], bounds[k+1])) for k in range(count)]
