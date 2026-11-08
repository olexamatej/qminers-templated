"""Deterministic polynomial data for native accelerator tests; no fitted models."""

from itertools import combinations_with_replacement
from pathlib import Path

import numpy as np

from simulator.main import load_strategy_from_file

TIERS = ('linear', 'quadratic', 'cubic', 'quartic', 'quintic')


def native_strategy(tier='quadratic'):
    strategy = load_strategy_from_file(Path(__file__).parent / 'fixtures' / 'native_callbacks.py')
    powers = []
    for degree in range(TIERS.index(tier) + 2):
        for indices in combinations_with_replacement(range(5), degree):
            row = [0] * 5
            for index in indices:
                row[index] += 1
            powers.append(row)
    namespace = strategy.on_order_book_change.__globals__
    namespace['POWERS'] = np.array(powers, dtype=np.int64)
    namespace['COEFFICIENTS'] = np.linspace(-2, 2, len(powers))
    return strategy
