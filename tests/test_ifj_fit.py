"""Causal IFJ adapter checks; generated inputs and synthetic replay only."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

import numpy as np

from experiment_tools import ifj
from experiment_tools.evaluation import EvaluationSpec, resolve_fit
from experiment_tools.store import json_bytes, read_json
from experiment_tools.time_splits import Fold
from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, Side

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'experiments/r2-20261107-205200z-insert-fair-jump-mm/submission/ifj_submit_r2.py'
SOURCE_SHA = 'e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b'


def marked(source):
    return source.replace('class InsertFairMM(BaseStrategy):',
                          "class InsertFairMM(BaseStrategy):\n    FIT_RECIPE = 'ifj-ols-v1'", 1)


def callback(strategy, now, bid, sequence):
    snapshot = OrderBookSnapshot(timestamp_us=now,
        bids=[BookOrderView(order_id=str(4 * sequence + 1), side=Side.BUY,
                            price=bid, quantity=70 + sequence, owner='market')],
        asks=[BookOrderView(order_id=str(4 * sequence + 2), side=Side.SELL,
                            price=bid + 1, quantity=50 + sequence, owner='market')])
    strategy.on_order_book_change(snapshot, [SimpleNamespace(
        taker_owner='market', book_side='ask', quantity=sequence + 1)])


class IFJFit(unittest.TestCase):
    def test_fixed_control_and_opt_in_refit_are_distinct(self):
        source = SOURCE.read_text()
        self.assertEqual(hashlib.sha256(SOURCE.read_bytes()).hexdigest(), SOURCE_SHA)
        prepared = ROOT / 'experiments/r2-20261107-214500z-ifj-prefix-fit/refit.py'
        self.assertEqual(prepared.read_text().replace("    FIT_RECIPE = 'ifj-ols-v1'\n", '', 1), source)
        receipt = read_json(prepared.with_name('source-contract.json'))
        self.assertEqual(receipt['refit_sha256'], hashlib.sha256(prepared.read_bytes()).hexdigest())
        self.assertEqual(resolve_fit(source, EvaluationSpec()), 'fixed')
        self.assertEqual(resolve_fit(source, EvaluationSpec(fit=ifj.RECIPE)), ifj.RECIPE)
        self.assertEqual(resolve_fit(marked(source), EvaluationSpec()), ifj.RECIPE)
        changed_policy = marked(source).replace('    EDGE1 = 0.15', '    EDGE1 = 0.2')
        self.assertEqual(resolve_fit(changed_policy, EvaluationSpec()), ifj.RECIPE)

    def test_marked_or_explicit_unsupported_contract_never_falls_back(self):
        source = SOURCE.read_text()
        for changed in [marked(source).replace("'ifj-ols-v1'", "'unknown-fit'"),
                        marked(source).replace('FIT_RECIPE =', 'FIT_RECIPE: str ='),
                        marked(source).replace('self.TYP_ALPHA', '0.123'),
                        marked(source).replace('INS_W1 = 100_000', 'INS_W1 = 90_000'),
                        marked(source).replace('COEF_T = None', 'COEF_T = (1,)'),
                        marked(source) + '\nclass Extra: pass\n',
                        marked(source) + '\nInsertFairMM._features = lambda *args: (0,) * 15\n',
                        source + "\nFIT_RECIPE = 'ifj-ols-v1'\n",
                        marked(source).replace("'ib1', 'ia1'", "'ia1', 'ib1'"),
                        marked(source).replace('    REC_GAP_US = 50_000', '    FSET = 2\n    REC_GAP_US = 50_000')]:
            with self.subTest(changed=changed[-40:]), self.assertRaises(ValueError):
                resolve_fit(changed, EvaluationSpec())
        for method in ['rolling-walk-forward-v1', 'purged-kfold-v1']:
            with self.assertRaisesRegex(ValueError, 'expanding'):
                resolve_fit(source, EvaluationSpec(fit=ifj.RECIPE, protocol=method))
        with self.assertRaisesRegex(ValueError, 'conflicts'):
            resolve_fit(marked(source), EvaluationSpec(fit='fixed'))
        for key in ifj.LEARNED_PARAMETERS:
            with self.assertRaisesRegex(ValueError, 'coefficient'):
                ifj.validate_parameters({key: 1})

    def test_recorder_matches_uninstrumented_source_and_preserves_prefix(self):
        original = load_strategy_from_file(SOURCE)
        original.QUOTE = original.TAKE_TH = original.SNIPE = 0
        original.start_recording()
        observed = load_strategy_from_file(SOURCE)
        recorder = ifj.Recorder(observed)
        for index, (now, bid) in enumerate([(67, 100), (50067, 101), (100067, 102),
                                          (100067, 99), (150067, 100), (250067, 103)]):
            callback(original, now, bid, index)
            callback(observed, now, bid, index)
        self.assertEqual(original.rec, observed.rec)
        self.assertEqual(original.rec_mid, observed.rec_mid)
        self.assertAlmostEqual(observed.rec[0][5 + ifj.FEATURES.index('qi')], 20 / 120)
        before = tuple(observed.rec)
        callback(observed, 700067, 130, 7)
        self.assertEqual(tuple(observed.rec[:len(before)]), before)
        self.assertEqual(recorder.last_us, 700067)
        with self.assertRaisesRegex(ValueError, 'attempted an order'):
            observed.send_order(None)

    def test_original_label_duplicate_endpoint_and_unchanged_mid_availability(self):
        strategy = load_strategy_from_file(SOURCE)
        recorder = ifj.Recorder(strategy)
        for index, (now, bid) in enumerate([(67, 100), (5067, 110), (500067, 120),
                                          (500067, 121), (1000067, 121)]):
            callback(strategy, now, bid, index)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            recorder.save(root, 67, 1100000, SOURCE_SHA, {})
            z = np.load(root / 'labels.npz')
            self.assertEqual(z['y'][0], 21)  # t-origin; a +5ms origin would give 11.
            self.assertEqual(list(z['label_available']), [True, True, False])
            self.assertTrue(np.all(z['information_start'] == 67))
            self.assertEqual(read_json(root / 'extraction.json')['last_valid_callback_us'], 1000067)

    def training_cache(self, root):
        rng = np.random.default_rng(314159)
        x = rng.normal(size=(220, len(ifj.FEATURES)))
        ts = 59_500_000 + np.arange(len(x), dtype=np.int64) * 50_000
        target = x @ np.arange(1, 16) / 10 + 2.75
        z = dict(ts=ts, y=target, information_start=np.full(len(ts), 67, dtype=np.int64),
                 information_end=ts + 500_000, label_available=np.ones(len(ts), dtype=bool))
        z['information_start'][20] = 66
        z['information_end'][21] = 65_000_000
        z['label_available'][22] = False
        np.save(root / 'features.npy', x)
        np.savez(root / 'labels.npz', **z)
        (root / 'extraction.json').write_bytes(json_bytes(
            {'start_us': 67, 'label': ifj.LABEL, 'source_sha256': SOURCE_SHA,
             'recipe': ifj.RECIPE, 'feature_names': ifj.FEATURES,
             'feature_parameters': ifj.FEATURE_PARAMETERS}))
        return x, z

    def test_strict_purge_warmup_and_plain_ols_match_independent_oracle(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            x, z = self.training_cache(root)
            fold = Fold('expanding', 1, ((67, 65_000_000),), (65_001_000, 70_000_000))
            result = ifj.fit(fold, root, root / 'fit')
            # Independent scalar eligibility oracle includes equality and embargo cases.
            rows = [i for i, t in enumerate(z['ts']) if t >= 60_000_000
                    and int(z['information_start'][i]) >= 67
                    and int(z['information_end'][i]) < 65_000_000
                    and bool(z['label_available'][i])]
            expected = np.linalg.lstsq(np.column_stack((x[rows], np.ones(len(rows)))),
                                       z['y'][rows], rcond=None)[0]
            np.testing.assert_array_equal(result['coef'], expected[:-1])
            self.assertEqual(result['intercept'], expected[-1])
            self.assertEqual(result['target_mean_removed'], 0)
            self.assertLess(result['information_end_us'], fold.training[0][1])
            strategy = load_strategy_from_file(SOURCE)
            before = strategy.__dict__.copy()
            ifj.apply(strategy, result)
            self.assertEqual(strategy.COEF, tuple(expected[:-1]))
            for key, value in before.items():
                self.assertEqual(strategy.__dict__[key], value)

    def test_future_perturbation_does_not_change_prefix_fit(self):
        rng = np.random.default_rng(271828)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            x, z = self.training_cache(root)
            for case, end in enumerate(rng.integers(63_000_000, 67_000_000, size=20)):
                end = int(end)
                fold = Fold('expanding', case + 1, ((67, end),), (end + 5000, 71_000_000))
                np.save(root / 'features.npy', x)
                np.savez(root / 'labels.npz', **z)
                original = ifj.fit(fold, root, root / f'before-{case}')
                outside = z['information_end'] >= end
                changed_x, changed_y = x.copy(), z['y'].copy()
                changed_x[outside] = rng.normal(100000, 1000, changed_x[outside].shape)
                changed_y[outside] = rng.normal(100000, 1000, outside.sum())
                np.save(root / 'features.npy', changed_x)
                np.savez(root / 'labels.npz', **{**z, 'y': changed_y})
                after = ifj.fit(fold, root, root / f'after-{case}')
                self.assertEqual(original['coef'], after['coef'])
                self.assertEqual(original['intercept'], after['intercept'])
                self.assertEqual(original['mask_sha256'], after['mask_sha256'])

    def test_wrong_history_origin_and_invalid_artifact_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.training_cache(root)
            with self.assertRaisesRegex(ValueError, 'prefix'):
                ifj.fit(Fold('expanding', 1, ((68, 65_000_000),), (65_000_000, 70_000_000)),
                        root, root / 'bad')
            result = ifj.fit(Fold('expanding', 1, ((67, 65_000_000),), (65_000_000, 70_000_000)),
                             root, root / 'good')
            for changed in [{**result, 'coef': [0.]},
                            {**result, 'coef': [float('nan')] * 15},
                            {**result, 'label': {**ifj.LABEL, 'start_us': 5000}}]:
                with self.assertRaises(ValueError):
                    ifj.apply(load_strategy_from_file(SOURCE), changed)

    def test_captured_copy_can_extract_without_archive_runtime_dependency(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            captured = root / 'upload.py'
            captured.write_text(marked(SOURCE.read_text()))
            tape = root / 'tape.csv'
            tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                            '0.000067,Insert,1,B,200,99,G\n'
                            '0.001,Insert,2,A,150,100,G\n'
                            '0.1,Insert,3,B,10,98,G\n'
                            '0.1,Cancel,2,,,,\n'
                            '0.1,Insert,4,A,150,103,G\n'
                            '0.6,Insert,5,B,10,101,G\n'
                            '0.6,Cancel,5,,,,\n'
                            '0.600001,Insert,6,B,10,100,G\n')
            ifj.prepare(tape, root / 'training', 67, 700000,
                        SimpleNamespace(strategy=str(captured), params={}))
            receipt = read_json(root / 'training/extraction.json')
            self.assertEqual(receipt['source_sha256'], hashlib.sha256(captured.read_bytes()).hexdigest())
            self.assertEqual(receipt['label']['start_us'], 0)
            self.assertGreater(receipt['rows'], 0)
            from simulator.native import available
            if available():
                code = ('from pathlib import Path; from types import SimpleNamespace; import sys; '
                        'from experiment_tools.ifj import prepare; '
                        'from simulator.simulator import ExchangeSimulator; '
                        "assert ExchangeSimulator.__module__ == 'simulator.simulator'; "
                        'prepare(Path(sys.argv[1]),Path(sys.argv[2]),67,700000,'
                        'SimpleNamespace(strategy=sys.argv[3],params={}))')
                probe = subprocess.run([sys.executable, '-c', code, str(tape),
                                        str(root / 'reference'), str(captured)],
                                       cwd=ROOT, env={**os.environ, 'QMINERS_PYTHON': '1'},
                                       capture_output=True, text=True)
                self.assertEqual(probe.returncode, 0, probe.stderr)
                np.testing.assert_array_equal(np.load(root / 'training/features.npy'),
                                              np.load(root / 'reference/features.npy'))
                for key, value in np.load(root / 'training/labels.npz').items():
                    np.testing.assert_array_equal(value, np.load(root / 'reference/labels.npz')[key])
