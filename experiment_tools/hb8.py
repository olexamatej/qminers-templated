"""Explicit raw-unit OLS recipe for the audited complete HB8 feature stack."""
from array import array
import ast
import hashlib
from pathlib import Path

import numpy as np

from .hb25 import config, save
from .store import digest, read_json
from .time_splits import LABEL_END

RECIPE = 'hb8-ols-v1'
FLOW_RECIPE = 'hb8-flow-ewma-v1'
WINSOR_RECIPE = 'hb8-winsor-v1'
RECIPES = (RECIPE, FLOW_RECIPE, WINSOR_RECIPE)
SAMPLE_US = 50_000
RCOND = 1e-8
# Hashes cover feature history, market-only extraction and all online feature methods.
METHOD_HASHES = {'__init__': 'adaa47facf888d307c539de2035855545c36ed45f7d96fc345b1efd131d94e7b', '_features': 'c88a0956e35c6c5c8dd451f5bc9cc046502ba8e455fe251de3ee50f7c3df1d99', '_robust': '0da9a2af49549cd411b231e0fb768299f115cdfbab9a1eb629f4e8c2eab4eebb', '_extra': '62ada3af8d68b314bed6922c51bc3e68738d58efb3136d7c6058a41a43b66b79', 'on_order_book_change': '55045f033b11e908e60900aa476d0cf60ed6a7add6330b485fe8e2a56820b136'}
FLOW_METHOD_HASHES = {'__init__': '33c238e6e4999af23449a93c11c851c4aac4453f0241d9cda7e60d131180eaad', '_flow_scale': 'b83d21b56a764e900c528b921a91645dd4a8320c53f068f2b14b09471530608c', '_features': 'd34aa9fda1a0107123f0d6521a8f105fab98491f319178dd023bad41ce1ca5c1', '_robust': '7ed65d80b9ff8e6516f95142f9e9ce9ce7580a5f7fcc444cfc7725a362c19d3b', '_extra': '62ada3af8d68b314bed6922c51bc3e68738d58efb3136d7c6058a41a43b66b79', 'on_order_book_change': '55045f033b11e908e60900aa476d0cf60ed6a7add6330b485fe8e2a56820b136'}
ARTIFACT_FIELDS = ('COEF', 'INTERCEPT', 'U_BASE_COEF', 'U_BASE_INTERCEPT', 'U_COEF',
                   'U_INTERCEPT', 'U_ECOEF', 'U_EINTERCEPT', 'ALT_COEF', 'ALT_COEF_WIDE',
                   'U_MIX', 'U_PREFIX_BASE')


def validate_source(source, recipe=RECIPE):
    if recipe not in RECIPES:
        raise ValueError('Unknown HB8 fit recipe')
    expected = FLOW_METHOD_HASHES if recipe == FLOW_RECIPE else METHOD_HASHES
    tree = ast.parse(source)
    methods = {node.name: hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()
               for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    if any(methods.get(name) != value for name, value in expected.items()):
        raise ValueError('HB8 feature computation changed; explicitly verify a compatible training recipe')


class Recorder:
    """Run the actual online feature methods, disabling order submission only."""
    def __init__(self, strategy):
        if not strategy.USE_U or not strategy.USE_R or len(strategy.U_ECOEF) != 105:
            raise ValueError('HB8 fitter requires the complete enabled R/U stack')
        self.features = array('d')
        self.times, self.spreads = array('q'), array('q')
        self.market_times, self.market_mid = array('q'), array('d')
        self.last_us = -1
        self.next_us = 0
        original = strategy._features

        def capture(now, bid, ask, *args):
            value = original(now, bid, ask, *args)
            self.last_us = now
            mid = (bid + ask) * .5
            if not self.market_mid or mid != self.market_mid[-1]:
                self.market_times.append(now)
                self.market_mid.append(mid)
            if now >= self.next_us:
                row = (strategy.feature_x + strategy.ext
                       + tuple(v for state in strategy.ema_state for v in state) + strategy.robust_values)
                if len(row) != 130:
                    raise ValueError('HB8 feature dimension changed')
                self.features.extend(row)
                self.times.append(now)
                self.spreads.append(ask - bid)
                self.next_us = now + SAMPLE_US
            return value

        strategy._features = capture
        for name in ('_side', '_take', '_unwind', '_cancel_all'):
            setattr(strategy, name, lambda *args: None)

    def save(self, directory, start_us, end_us):
        ts = np.asarray(self.times)
        if not len(ts):
            raise ValueError('No valid HB8 feature observations in training prefix')
        market_ts, mid = np.asarray(self.market_times), np.asarray(self.market_mid)
        end = ts + LABEL_END
        y = mid[np.searchsorted(market_ts, end, side='right') - 1]
        y = y - mid[np.searchsorted(market_ts, ts + 5000, side='right') - 1]
        np.save(directory / 'features.npy', np.asarray(self.features).reshape(-1, 130))
        np.savez(directory / 'labels.npz', ts=ts, spread=np.asarray(self.spreads), y=y,
                 information_start=np.full(len(ts), start_us, dtype=np.int64),
                 information_end=end, label_available=end <= self.last_us)
        save(directory / 'extraction.json', {'rows': len(ts), 'first_us': int(ts[0]),
             'last_us': self.last_us, 'start_us': start_us, 'end_exclusive_us': end_us,
             'feature_dimensions': [25, 52, 18, 35], 'sample_us': SAMPLE_US,
             'history': 'entire allowed prefix; EMA and birth histories have no finite exact lookback',
             'label': 'last valid market-only mid(t+1005000)-mid(t+5000), all same-timestamp updates'})


def prepare(data, cache, start_us, end_us, candidate, recipe=RECIPE):
    from simulator.main import load_strategy_from_file
    from simulator.simulator import ExchangeSimulator
    validate_source(Path(candidate.strategy).read_text(), recipe)
    strategy = load_strategy_from_file(candidate.strategy, parameters=candidate.params)
    recorder = Recorder(strategy)
    result = ExchangeSimulator(strategy, config()).run(data, start_us=start_us, end_us=end_us)
    if result.traded_volume or strategy.orders:
        raise ValueError('HB8 training recorder unexpectedly traded')
    cache.mkdir(parents=True, exist_ok=True)
    recorder.save(cache, start_us, end_us)
    save(cache / 'fallback.json', {name: list(getattr(strategy, name))
                                 for name in ('ALT_COEF', 'ALT_COEF_WIDE')})
    extraction = read_json(cache / 'extraction.json')
    extraction['strategy_sha256'] = digest(Path(candidate.strategy))
    extraction['params'] = candidate.params
    extraction['recipe'] = recipe
    extraction['scale_initialization'] = 'per-instance fixed unit prior; no score/fold carryover' if recipe == FLOW_RECIPE else None
    # Extraction is a disposable cache build, not an immutable published runner record.
    (cache / 'extraction.json').unlink()
    save(cache / 'extraction.json', extraction)


def fit(fold, cache, directory, recipe=RECIPE):
    if recipe not in RECIPES:
        raise ValueError('Unknown HB8 fit recipe')
    if fold.method != 'expanding':
        raise ValueError('HB8 full-prefix feature history supports expanding fits only')
    z = np.load(cache / 'labels.npz')
    mask = fold.training_mask(z['information_start'], z['information_end']) & z['label_available']
    if mask.sum() <= 131:
        raise ValueError('HB8 fit requires at least 132 eligible prefix observations')
    x = np.load(cache / 'features.npy', mmap_mode='r')[mask]
    raw_y = z['y'][mask]
    y = np.clip(raw_y, -4.5, 4.5) if recipe == WINSOR_RECIPE else raw_y
    clipped = int(np.count_nonzero(y != raw_y))
    mean = float(y.mean())
    y = y - mean
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('Nonfinite HB8 training values')
    ranks = {}

    def solve(name, features, target, raw_target):
        beta, _, rank, singular = np.linalg.lstsq(features, target, rcond=RCOND)
        if not np.isfinite(beta).all():
            raise ValueError('Nonfinite HB8 fitted coefficients')
        ranks[name] = {'rank': int(rank), 'columns': features.shape[1], 'rows': len(target),
                       'singular_values': singular.tolist(), 'fallback': False,
                       'mse_fit_centered_target': float(np.mean((features @ beta - target) ** 2)),
                       'mse_unclipped_target': float(np.mean((features @ beta - raw_target) ** 2))}
        return beta

    base = solve('base', np.column_stack((np.ones(len(x)), x[:, :25])), y, raw_y)
    rich = solve('u', np.column_stack((np.ones(len(x)), x)), y, raw_y)
    weights = {'COEF': base[1:].tolist(), 'INTERCEPT': float(base[0]),
               'U_BASE_COEF': base[1:].tolist(), 'U_BASE_INTERCEPT': float(base[0]),
               'U_COEF': rich[1:26].tolist(), 'U_INTERCEPT': float(rich[0]),
               'U_ECOEF': rich[26:].tolist(), 'U_EINTERCEPT': 0.,
               'U_MIX': .5, 'U_PREFIX_BASE': True}
    spread = z['spread'][mask]
    for name, selected in [('ALT_COEF', spread == 1), ('ALT_COEF_WIDE', spread > 1)]:
        if selected.sum() > 25:
            weights[name] = solve(name, x[selected, :25], y[selected], raw_y[selected]).tolist()
        else:
            weights[name] = read_json(cache / 'fallback.json')[name]
            ranks[name] = {'rows': int(selected.sum()), 'fallback': True,
                           'reason': 'at most 25 eligible rows; retain frozen historical R vector'}
    result = {'mode': recipe, 'weights': weights, 'solvers': ranks, 'rcond': RCOND,
              'target_mean_removed': mean, 'raw_target_mean': float(raw_y.mean()),
              'label_clip_ticks': 4.5 if recipe == WINSOR_RECIPE else None, 'clipped_labels': clipped,
              'target_metrics_definition': 'Predictions in deployed units vs raw target and centered fit target; no score-label clipping', 'training_rows': int(mask.sum()),
              'mask_sha256': hashlib.sha256(np.packbits(mask).tobytes()).hexdigest(),
              'first_training_us': int(z['ts'][mask].min()), 'last_training_us': int(z['ts'][mask].max()),
              'information_start_us': int(z['information_start'][mask].min()),
              'information_end_us': int(z['information_end'][mask].max()),
              'information_intervals_contained': True, 'label_end_us': LABEL_END,
              'fold': fold.to_dict(), 'extraction': read_json(cache / 'extraction.json')}
    save(directory / 'fit.json', result)
    return result


def apply(strategy, fitted):
    weights = fitted['weights']
    if fitted['mode'] not in RECIPES or set(weights) != set(ARTIFACT_FIELDS):
        raise ValueError('Incomplete HB8 fitted artifact')
    for name in ('COEF', 'U_BASE_COEF', 'U_COEF', 'ALT_COEF', 'ALT_COEF_WIDE', 'U_ECOEF'):
        if len(weights[name]) != (105 if name == 'U_ECOEF' else 25):
            raise ValueError('HB8 fitted artifact dimension mismatch')
    for name, value in weights.items():
        setattr(strategy, name, tuple(value) if isinstance(value, list) else value)
