"""Audit the inferred Round 4 generator; never write or synthesize market data.

Run with `uv run python round4_forensics.py` after decompressing the public tape.
Uses the native matching engine with an inactive strategy and disabled logging.
"""

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import ndtr

from simulator.models import MarketOperation, OrderType, Side
from simulator.simulator import ExchangeSimulator
from simulator.strategy import BaseStrategy


def find_chains(times, sides, eligible, delay, prices=None):
    """Find exact same-side clocks, optionally walking one tick outward per step."""
    lookup = {int(times[j]): int(j) for j in np.flatnonzero(eligible)}
    following = {}
    for time, j in lookup.items():
        k = lookup.get(time + delay)
        if k is None or sides[j] != sides[k]:
            continue
        if prices is not None and prices[k] - prices[j] != (-1 if sides[j] == 'B' else 1):
            continue
        following[j] = k
    chains = []
    for start in sorted(following.keys() - set(following.values())):
        chain = [start]
        while chain[-1] in following:
            chain.append(following[chain[-1]])
        chains.append(chain)
    return chains


def size_cdf_error(values, mu, sigma):
    """Maximum discrete CDF discrepancy for max(1, round(lognormal(mu, sigma)))."""
    quantities, counts = np.unique(values, return_counts=True)
    empirical = counts.cumsum() / counts.sum()
    upper = ndtr((np.log(quantities + 0.5) - mu) / sigma)
    lower = np.where(quantities == 1, 0, ndtr((np.log(quantities - 0.5) - mu) / sigma))
    return float(max(np.max(abs(empirical - upper)),
                     np.max(abs(empirical - counts / counts.sum() - lower))))


def fit_sizes(values):
    quantities, counts = np.unique(values, return_counts=True)

    def loss(parameters):
        mu, sigma = parameters
        upper = ndtr((np.log(quantities + 0.5) - mu) / sigma)
        lower = np.where(quantities == 1, 0, ndtr((np.log(quantities - 0.5) - mu) / sigma))
        return -float(counts @ np.log(np.maximum(upper - lower, 1e-300)))

    result = minimize(loss, [np.log(60), 1.4], bounds=[(0, 10), (0.1, 4)])
    if not result.success:
        raise RuntimeError(f'Size fit failed: {result.message}')
    mu, sigma = result.x
    return {'log_mean': float(mu), 'log_std': float(sigma),
            'unrounded_median': float(np.exp(mu)),
            'candidate_cdf_error': size_cdf_error(values, np.log(60), 1.4)}


class ReplayProbe(ExchangeSimulator):
    """Observe the existing engine; keep its matching and cancellation semantics."""

    def __init__(self):
        super().__init__(BaseStrategy())
        self.quotes = []
        self.dead_cancels = 0
        self.resting_crosses = 0
        self.ioc_with_fills = 0

    def _process_market_event(self, event):
        if event.operation == MarketOperation.CANCEL:
            self.dead_cancels += self.book.get(event.order_id) is None
            super()._process_market_event(event)
            return
        bid = self.book.best_opposite_order(Side.SELL)
        ask = self.book.best_opposite_order(Side.BUY)
        self.quotes.append((bid.price if bid else np.nan, ask.price if ask else np.nan))
        previous_trades = len(self._trades)
        super()._process_market_event(event)
        if len(self._trades) > previous_trades:
            if event.order_type == OrderType.LIMIT:
                self.resting_crosses += 1
            else:
                self.ioc_with_fills += 1


def self_check():
    # Interleaved events must not break a clock; a side/price change must break it.
    times = np.array([0, 500, 2000, 4000, 6000, 8000])
    sides = np.array(['B', 'A', 'B', 'B', 'A', 'B'])
    eligible = np.ones(6, dtype=bool)
    prices = np.array([100, 100, 99, 98, 97, 96])
    assert find_chains(times, sides, eligible, 2000, prices) == [[0, 2, 3]]
    assert find_chains(times, sides, eligible, 2000) == [[0, 2, 3]]
    prices[3] = 97
    assert find_chains(times, sides, eligible, 2000, prices) == [[0, 2]]
    # Check the discrete CDF calculation against every integer on a small support.
    values = np.array([1, 1, 3, 5])
    grid = np.arange(1, 6)
    expected = max(abs(np.array([(values <= q).mean() for q in grid])
                       - ndtr(np.log(grid + 0.5))))
    assert abs(size_cdf_error(values, 0, 1) - expected) < 1e-12


def main():
    self_check()
    path = Path(__file__).parent / 'data/round4_public.csv'
    tape = pd.read_csv(path)
    times = np.rint(tape.Time.to_numpy() * 1_000_000).astype(np.int64)
    if not np.all(np.diff(times) > 0):
        raise ValueError('Expected strictly increasing microsecond timestamps')
    inserts = tape[tape.Operation.eq('Insert')].copy().reset_index(drop=True)
    cancels = tape[tape.Operation.eq('Cancel')]
    if inserts.OrderId.duplicated().any() or cancels.OrderId.duplicated().any():
        raise ValueError('Repeated order IDs within an event type')
    if not cancels.OrderId.isin(inserts.OrderId).all():
        raise ValueError('Cancellation without an earlier insertion')
    inserts['cancel_time'] = inserts.OrderId.map(cancels.set_index('OrderId').Time)
    inserts['life'] = inserts.cancel_time - inserts.Time
    if (inserts.life.dropna() <= 0).any():
        raise ValueError('Nonpositive lifetime')
    us = np.rint(inserts.Time.to_numpy() * 1_000_000).astype(np.int64)
    sides = inserts.Side.to_numpy()
    ioc = inserts.Lifespan.eq('F').to_numpy()
    runs = [chain for chain in find_chains(us, sides, ioc & inserts.Volume.eq(160),
                                          500_000) if len(chain) >= 3]
    ladders = [chain for chain in find_chains(us, sides, ~ioc, 2_000,
                                             inserts.Price.to_numpy()) if len(chain) >= 3]
    meta = np.zeros(len(inserts), dtype=bool)
    ladder = np.zeros(len(inserts), dtype=bool)
    for chain in runs:
        meta[chain] = True
        # Reconstruct the clock from three parameters, then compare all events.
        expected = us[chain[0]] + np.arange(len(chain)) * 500_000
        assert np.array_equal(us[chain], expected)
        assert np.all(inserts.Volume.to_numpy()[chain] == 160)
        assert np.all(sides[chain] == sides[chain[0]])
    for chain in ladders:
        ladder[chain] = True

    normal_ioc = ioc & ~meta
    result = {
        'rows': len(tape), 'inserts': len(inserts), 'cancels': len(cancels),
        'last_time_seconds': float(tape.Time.iloc[-1]),
        'consecutive_insert_ids': bool(np.all(np.diff(inserts.OrderId) == 1)),
        'types': inserts.Lifespan.value_counts().to_dict(),
        'uncancelled_limits': int(inserts.loc[~ioc, 'cancel_time'].isna().sum()),
        'microsecond_gap_counts': {str(k): int((np.diff(times) == k).sum()) for k in range(1, 7)},
        'metaorders': {
            'runs': len(runs), 'orders': int(meta.sum()),
            'length_counts': dict(sorted(Counter(map(len, runs)).items())),
            'next_clock_hits_after_three': sum(len(chain) - 3 for chain in runs),
            'next_clock_misses_at_termination': len(runs),
            'episodes': [{'start': float(inserts.Time.iloc[c[0]]), 'side': str(sides[c[0]]),
                          'orders': len(c)} for c in runs],
        },
        'ladders': {'runs': len(ladders), 'orders': int(ladder.sum()),
                    'length_counts': dict(sorted(Counter(map(len, ladders)).items())),
                    'median_size': float(inserts.Volume[ladder].median())},
        'ordinary_ioc_size_fit': fit_sizes(inserts.Volume[normal_ioc]),
        'time_window_checks': {},
    }
    for label, window in [('first_3000s', inserts.Time < 3000),
                          ('last_3000s', inserts.Time >= 3000)]:
        result['time_window_checks'][label] = {
            'ordinary_ioc_orders': int((normal_ioc & window).sum()),
            'candidate_size_cdf_error': size_cdf_error(inserts.Volume[normal_ioc & window],
                                                       np.log(60), 1.4),
            'ladder_orders': int((ladder & window).sum()),
            'metaorders': int((meta & window).sum()),
        }

    probe = ReplayProbe()
    probe.run(path)
    quotes = np.array(probe.quotes)
    if len(quotes) != len(inserts):
        raise RuntimeError('Native replay and pandas insertion counts disagree')
    spread = quotes[:, 1] - quotes[:, 0]
    mid = quotes.mean(axis=1)
    valid = np.isfinite(mid)
    sample_times = np.arange(1, 6000)
    sampled = mid[valid][np.searchsorted(inserts.Time.to_numpy()[valid], sample_times,
                                       side='right') - 1]
    returns = np.diff(sampled)
    first = np.array([chain[0] for chain in ladders])
    same_side_quote = np.where(sides == 'B', quotes[:, 0], quotes[:, 1])
    depth = np.where(sides == 'B', 1, -1) * (same_side_quote - inserts.Price.to_numpy())
    result['native_replay'] = {
        'dead_cancels': probe.dead_cancels,
        'dead_cancel_fraction': probe.dead_cancels / len(cancels),
        'limit_orders_that_cross': probe.resting_crosses,
        'ioc_orders_with_fills': probe.ioc_with_fills,
        'one_tick_spread_fraction_at_inserts': float((spread[valid] == 1).mean()),
        'ladder_start_two_ticks_behind_touch_fraction': float((depth[first] == 2).mean()),
        'one_second_preinsert_midpoint_proxy_return_lag1_correlation':
            float(np.corrcoef(returns[:-1], returns[1:])[0, 1]),
    }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
