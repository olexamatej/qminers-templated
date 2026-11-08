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
