import tempfile
import unittest
from pathlib import Path
import numpy as np
from experiment_tools.hb25_history import pooled, fit
from experiment_tools.time_splits import Fold


class HistoricalFitTests(unittest.TestCase):
    def test_qr_pool_matches_raw_ols_with_joint_demeaning(self):
        rng = np.random.default_rng(721)
        a, b = rng.normal(size=(300, 26)), rng.normal(size=(200, 26))
        a[:, 0] = b[:, 0] = 1
        ya, yb = rng.normal(size=300) + 10, rng.normal(size=200) - 3
        q, r = np.linalg.qr(a, mode='reduced')
        h = dict(r=r, qty=q.T @ ya, qt1=q.sum(axis=0), target_sum=ya.sum(), rows=300)
        beta, mean = pooled(b, yb, h)
        y = np.r_[ya, yb]
        expected = np.linalg.lstsq(np.r_[a, b], y-y.mean(), rcond=None)[0]
        np.testing.assert_allclose(beta, expected, atol=1e-12)
        self.assertAlmostEqual(mean, y.mean())

    def test_current_prefix_excludes_cross_boundary_features_and_labels(self):
        rng = np.random.default_rng(2)
        x = rng.normal(size=(100, 26)); x[:, 0] = 1
        y = rng.normal(size=100)
        q, r = np.linalg.qr(x[:40], mode='reduced')
        h = dict(r=r, qty=q.T @ y[:40], qt1=q.sum(axis=0), target_sum=y[:40].sum(),
                 rows=40, dataset='historical', training=[0, 40])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); cache = root/'cache'; cache.mkdir()
            np.save(cache/'features.npy', x)
            np.savez(cache/'labels.npz', y=y, ts=np.arange(100),
                information_start=np.arange(100)-5, information_end=np.arange(100)+3,
                label_available=np.ones(100, dtype=bool))
            out=root/'out'; out.mkdir()
            result=fit(Fold('expanding', 1, ((0, 70),), (70, 100)), cache, out, h)
            self.assertEqual(result['current_training_rows'], 62)  # rows 5 through 66
            beta, _ = pooled(x[5:67], y[5:67], h)
            np.testing.assert_allclose([result['intercept'], *result['coef']], beta)
