"""Behavioral checks for complete causal fitting; synthetic data only."""
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace

import numpy as np

from experiment_tools import hb8
from experiment_tools.evaluation import EvaluationSpec, resolve_fit
from experiment_tools.time_splits import Fold
from simulator.main import load_strategy_from_file
from test_forecast_observer import features

PATH = Path(__file__).resolve().parents[1] / 'strategies/hybrid_mm_hb8.py'


class HB8Fit(unittest.TestCase):
    def test_explicit_recipe_rejects_changed_features_and_noncausal_plan(self):
        source = PATH.read_text()
        self.assertEqual(resolve_fit(source, EvaluationSpec(fit=hb8.RECIPE)), hb8.RECIPE)
        with self.assertRaisesRegex(ValueError, 'computation changed'):
            resolve_fit(source.replace('log1p(vol1s)', 'log1p(vol1s + 1)'), EvaluationSpec(fit=hb8.RECIPE))
        with self.assertRaisesRegex(ValueError, 'expanding'):
            resolve_fit(source, EvaluationSpec(fit=hb8.RECIPE, protocol='purged-kfold-v1'))
        with self.assertRaisesRegex(ValueError, 'HB25 feature computation changed'):
            resolve_fit(source, EvaluationSpec())

    def test_online_recording_matches_all_130_inputs_and_is_prefix_causal(self):
        online, offline = (load_strategy_from_file(PATH) for _ in range(2))
        recorder = hb8.Recorder(offline)
        for i in range(40):
            now, bid = 67 + i * 50000, 100 + i % 3
            expected = features(online, now, bid)
            self.assertEqual(features(offline, now, bid), expected)
            vector = (online.feature_x + online.ext
                      + tuple(v for row in online.ema_state for v in row) + online.robust_values)
            self.assertEqual(tuple(recorder.features[-130:]), vector)
        before = tuple(recorder.features)
        features(offline, 3000000, 1000)
        self.assertEqual(tuple(recorder.features[:len(before)]), before)
        fresh = hb8.Recorder(load_strategy_from_file(PATH))
        self.assertEqual(len(fresh.features), 0)

    def test_same_timestamp_endpoint_and_eof_labels(self):
        strategy = load_strategy_from_file(PATH)
        recorder = hb8.Recorder(strategy)
        for now, bid in [(67,100), (5067,110), (1005067,120), (1005067,121)]:
            features(strategy, now, bid)
        with tempfile.TemporaryDirectory() as tmp:
            recorder.save(Path(tmp), 67, 1100000)
            z = np.load(Path(tmp)/'labels.npz')
            self.assertEqual(z['y'][0], 11)
            self.assertTrue(z['label_available'][0])
            self.assertFalse(z['label_available'][1])
            self.assertTrue(np.all(z['information_start'] == 67))

    def test_fit_excludes_cross_boundary_history_labels_and_future_changes(self):
        rng = np.random.default_rng(31)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            x = rng.normal(size=(400,130))
            y = x[:,0]*.3 - x[:,100]*.2
            ts = 67 + np.arange(400)*50000
            start = np.full(400, 67); start[10] = 0
            end = ts + 1005000
            end[11] = 15000067
            available = np.ones(400, dtype=bool); available[12] = False
            spread = np.ones(400, dtype=int); spread[:20] = 2
            fold = Fold('expanding',1,((67,15000067),),(15000067,20000067))
            def write():
                np.save(root/'features.npy', x)
                np.savez(root/'labels.npz', ts=ts, y=y, spread=spread, information_start=start,
                         information_end=end, label_available=available)
            frozen = load_strategy_from_file(PATH)
            hb8.save(root/'fallback.json', {'ALT_COEF':list(frozen.ALT_COEF),
                                           'ALT_COEF_WIDE':list(frozen.ALT_COEF_WIDE)})
            hb8.save(root/'extraction.json', {'synthetic':True})
            write()
            one = hb8.fit(fold, root, root/'one')
            mask = (start >= 67) & (end < 15000067) & available
            self.assertEqual(one['training_rows'], int(mask.sum()))
            self.assertLess(one['information_end_us'], fold.validation[0])
            self.assertTrue(one['solvers']['ALT_COEF_WIDE']['fallback'])
            self.assertEqual(one['weights']['ALT_COEF_WIDE'], list(frozen.ALT_COEF_WIDE))
            x[~mask] = 1e8; y[~mask] = -1e9
            write()
            two = hb8.fit(fold, root, root/'two')
            self.assertEqual(one, two)
            hb8.apply(frozen, one)
            self.assertEqual(len(frozen.U_ECOEF), 105)
            for name in hb8.ARTIFACT_FIELDS:
                expected = one['weights'][name]
                self.assertEqual(getattr(frozen,name), tuple(expected) if isinstance(expected,list) else expected)
            invalid = {**one, 'weights':{k:v for k,v in one['weights'].items() if k!='U_ECOEF'}}
            with self.assertRaisesRegex(ValueError, 'Incomplete'):
                hb8.apply(frozen, invalid)
            with self.assertRaisesRegex(ValueError, 'expanding'):
                hb8.fit(Fold('rolling',1,fold.training,fold.validation), root, root/'bad')

    def test_winsorization_uses_only_eligible_labels_and_keeps_raw_targets(self):
        rng = np.random.default_rng(88)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            x = rng.normal(size=(400,130))
            y = rng.normal(size=400)*8
            ts = 67 + np.arange(400)*50000
            end = ts + 1005000
            fold = Fold('expanding',1,((67,15000067),),(15000067,20000067))
            mask = end < 15000067
            np.save(root/'features.npy',x)
            def labels():
                np.savez(root/'labels.npz',ts=ts,y=y,spread=np.ones(400),
                    information_start=np.full(400,67),information_end=end,label_available=np.ones(400,dtype=bool))
            labels()
            frozen = load_strategy_from_file(PATH)
            hb8.save(root/'fallback.json',{'ALT_COEF':list(frozen.ALT_COEF),'ALT_COEF_WIDE':list(frozen.ALT_COEF_WIDE)})
            hb8.save(root/'extraction.json',{'synthetic':True})
            before = (root/'labels.npz').read_bytes()
            fitted = hb8.fit(fold,root,root/'fit',hb8.WINSOR_RECIPE)
            self.assertEqual((root/'labels.npz').read_bytes(),before)
            clipped=np.clip(y[mask],-4.5,4.5)
            self.assertEqual(fitted['clipped_labels'],int(np.sum(abs(y[mask])>4.5)))
            self.assertEqual(fitted['target_mean_removed'],float(clipped.mean()))
            design=np.column_stack((np.ones(mask.sum()),x[mask,:25]))
            expected=np.linalg.lstsq(design,clipped-clipped.mean(),rcond=1e-8)[0]
            np.testing.assert_allclose([fitted['weights']['INTERCEPT'],*fitted['weights']['COEF']],expected)
            self.assertAlmostEqual(fitted['solvers']['base']['mse_unclipped_target'],float(np.mean((design@expected-y[mask])**2)))
            y[~mask]=1e9;labels()
            self.assertEqual(hb8.fit(fold,root,root/'again',hb8.WINSOR_RECIPE),fitted)

    def test_native_prefix_extraction_never_places_orders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tape = root/'tape.csv'
            tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                            '0,Insert,b,B,200,99,G\n0.000067,Insert,a,A,150,100,G\n'
                            '0.05,Insert,b2,B,200,98,G\n1.01,Insert,a2,A,100,101,G\n'
                            '2,Insert,a3,A,100,102,G\n')
            hb8.prepare(tape, root/'cache', 67, 1500000,
                        SimpleNamespace(strategy=str(PATH), params={}))
            z = np.load(root/'cache/labels.npz')
            self.assertTrue(np.all(z['ts'] < 1500000))
            self.assertEqual(np.load(root/'cache/features.npy').shape[1], 130)
            self.assertTrue(np.isfinite(z['y']).all())


if __name__ == '__main__':
    unittest.main()
