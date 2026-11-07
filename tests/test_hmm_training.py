"""Observable numerical and causal invariants of the contracted HMM trainer."""
import importlib.util
import itertools
from pathlib import Path
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'experiments/r2-20261107-225600z-hmm-regimes'
spec = importlib.util.spec_from_file_location('hmm_training_test_target', HERE / 'training.py')
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)


class HMMTrainingTests(unittest.TestCase):
    def test_forward_likelihood_matches_path_enumeration(self):
        x = np.array([[-1.], [.2], [2.]])
        means, variances = np.array([[-1.], [1.]]), np.array([[.5], [2.]])
        a, prior = np.array([[.9, .1], [.3, .7]]), np.array([.5, .5])
        posterior, ll, _, _ = t.forward_filter(x, means, variances, a, prior)
        emissions = np.exp(t.emission_logprob(x, means, variances))
        total = 0
        for states in itertools.product(range(2), repeat=3):
            probability = prior[states[0]] * emissions[0, states[0]]
            for i in range(1, 3):
                probability *= a[states[i-1], states[i]] * emissions[i, states[i]]
            total += probability
        self.assertAlmostEqual(ll, np.log(total), places=12)
        np.testing.assert_allclose(posterior.sum(axis=1), 1)

    def test_k1_closed_form_and_determinism(self):
        x = np.random.default_rng(12).normal(size=(300, 3))
        model, evidence = t.fit_hmm(x, 1)
        np.testing.assert_allclose(model['means'][0], x.mean(axis=0), atol=1e-12)
        np.testing.assert_allclose(model['vars'][0], x.var(axis=0), atol=1e-12)
        expected = -.5 * np.sum(np.log(2*np.pi*x.var(axis=0)) + (x-x.mean(axis=0))**2/x.var(axis=0))
        self.assertAlmostEqual(evidence['loglikelihood'][-1], expected, places=9)
        first, _ = t.fit_hmm(x, 3, max_iter=3)
        second, _ = t.fit_hmm(x, 3, max_iter=3)
        for key in first:
            np.testing.assert_array_equal(first[key], second[key])

    def test_finite_extremes_and_causal_forward_prefix(self):
        rng = np.random.default_rng(8)
        model, _ = t.fit_hmm(rng.normal(size=(400, 6)), 3, max_iter=3)
        x = rng.uniform(-8, 8, (500, 6))
        def run(x):
            return t.forward_filter(x, model['means'], model['vars'], model['transition'], model['prior'])[0]
        posterior = run(x)
        self.assertTrue(np.isfinite(posterior).all())
        self.assertTrue(np.all(posterior >= 0))
        np.testing.assert_allclose(posterior.sum(axis=1), 1, atol=1e-14)
        np.testing.assert_array_equal(posterior[:200], run(x[:200]))

    def test_label_cutoff_and_suffix_cannot_change_fit(self):
        rec = np.zeros((7, 20))
        rec[:, 0] = [67, 60e6, 90e6, 1348e6, 1349e6, 1349.5e6, 1350e6]
        rec[:, 1:5] = [100, 2, 10, 20]
        rec[:, 15] = np.arange(7)
        mids = np.array([[67, 100], [90.5e6, 102], [1349.5e6, 103], [1350e6, -900]])
        constants = t.baseline_constants((HERE/'baseline.py').read_bytes())
        first = t.prepare_data(rec, mids, constants)
        rec[-1, 1:] = 1e100
        mids[-1, 1] = 1e100
        second = t.prepare_data(np.vstack([rec, [2e9]+[1e100]*19]), mids, constants)
        self.assertTrue(np.all(first['label_ends'] < 1349.5e6))
        np.testing.assert_array_equal(first['labels'], [0, 2, 2])
        for key in first:
            np.testing.assert_array_equal(first[key], second[key])
        m1, _ = t.fit_hmm(first['z'][first['fit_mask']], 2, max_iter=2)
        m2, _ = t.fit_hmm(second['z'][second['fit_mask']], 2, max_iter=2)
        for key in m1:
            np.testing.assert_array_equal(m1[key], m2[key])

    def test_calibration_mass_constraints_and_ridge(self):
        pred = np.tile([-1., 1.], 200)
        labels = .2 + 1.3 * pred
        weights = np.column_stack([np.full(400, .499), np.full(400, .501)])
        a, b, mass = t.calibrate(pred, labels, weights)
        self.assertEqual((a[0], b[0]), (0., 1.))
        self.assertAlmostEqual(a[1], .2/1.01)
        self.assertAlmostEqual(b[1], 1.31/1.01)
        a, b, _ = t.calibrate(pred, labels, weights, 'no_intercept')
        np.testing.assert_array_equal(a, 0)
        a, b, _ = t.calibrate(pred, labels, weights, 'no_gain')
        np.testing.assert_array_equal(b, 1)
        a, b, _ = t.calibrate(pred, np.full(400, 100.), np.ones((400, 1)))
        self.assertEqual(a[0], .5)

    def test_emission_order_and_frozen_constants(self):
        source = (HERE/'baseline.py').read_bytes()
        self.assertEqual(t.sha256(source), t.BASELINE_SHA)
        rec = np.ones((1,20))
        rec[0, 13] = -5
        rec[0, 15:18] = [-2, -3, -4]
        np.testing.assert_allclose(t.raw_emissions(rec)[0], [np.log(3), np.log(4), np.log(5), np.log(2), 5, np.log(3)])


if __name__ == '__main__':
    unittest.main()
