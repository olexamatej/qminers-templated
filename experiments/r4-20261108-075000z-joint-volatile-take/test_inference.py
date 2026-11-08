"""Check the fitted model through the actual strategy feature computation."""
import importlib.util
import json
from pathlib import Path
import random
from types import SimpleNamespace
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.HybridTakeReplace


class InferenceTests(unittest.TestCase):
    def test_actual_feature_pipeline_matches_fitted_design(self):
        # Instrument our frozen parent to expose the vector actually used by it.
        source = (HERE / "baseline.py").read_text()
        marker = "        return p, qi\n"
        self.assertEqual(source.count(marker), 1)
        namespace = {}
        exec(compile(source.replace(marker, "        self.last_x = x\n" + marker),
                     str(HERE / "baseline.py"), "exec"), namespace)
        recorder_class = namespace["HybridTakeReplace"]
        candidate_class = load(HERE / "on.py", "joint_candidate")
        original, candidate = recorder_class(), candidate_class()
        beta = np.array(json.loads((HERE / "fit.json").read_text())["beta"])
        rng = random.Random(75000)
        bid = 10000
        for i in range(1200):
            now = 1 + i * 40000
            bid += rng.choice((-2, -1, 0, 0, 0, 1, 2))
            ask = bid + rng.choice((1, 1, 1, 2, 5))
            quantities = [rng.randrange(1, 1500) for _ in range(4)]
            counts = [rng.randrange(1, 15) for _ in range(2)]
            trades = [SimpleNamespace(taker_owner="market", quantity=rng.randrange(1, 120),
                                      book_side=rng.choice(("bid", "ask")))] if i % 3 else []
            args = (now, bid, ask, *quantities, *counts, trades)
            old_result = original._features(*args)
            new_result = candidate._features(*args)
            self.assertEqual(old_result, new_result)
            self.assertAlmostEqual(candidate.pred2, beta[0] + beta[1:26] @ original.last_x, places=10)
            # The inference adds each side signal once, with its jointly fitted weight.
            r3, fv = rng.uniform(-3, 3), rng.uniform(-3, 3)
            runtime = candidate.VT_JOINT_SCALE * (candidate.pred2 + candidate.VT_JOINT_R3 * r3
                                                + candidate.VT_JOINT_FV * fv)
            oracle = candidate.VT_JOINT_SCALE * (np.r_[1, original.last_x, r3, fv] @ beta)
            self.assertAlmostEqual(runtime, oracle, places=10)

if __name__ == "__main__":
    unittest.main()
