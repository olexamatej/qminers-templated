"""Boundary and frozen-fit checks for the bounded TRAIN/EVAL adapters."""
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
import market_diagnostics as diagnostic


class TargetChecks(unittest.TestCase):
    def inputs(self, times, sources=None):
        ctx = object.__new__(diagnostic.Inputs)
        ctx.edges = [7200000000, 9600000000]
        ctx.grid = pd.DataFrame({'timestamp_us': times, 'source_timestamp_us': sources or times,
                                 'mid': np.arange(len(times), dtype=float)})
        return ctx

    def test_nominal_boundary_is_purged_even_when_source_is_stale(self):
        ctx = self.inputs([9599800000,9599900000], [9599800000]*2)
        result = ctx.targets()[100000]
        self.assertEqual(result['valid'].tolist(), [True,False])

    def test_missing_exact_target_is_not_replaced_by_next_grid_row(self):
        ctx = self.inputs([7200000000,7200200000,7200300000])
        result = ctx.targets()[100000]
        self.assertEqual(result['valid'].tolist(), [False,True,False])

    def test_block_boundary_is_purged_before_split_end(self):
        ctx = self.inputs([2399800000,2399900000,2400000000,2400100000])
        ctx.edges = [8661,2400000000,4800000000,7200000000]
        self.assertEqual(ctx.targets()[100000]['valid'].tolist(), [True,False,True,False])


class FrozenFitChecks(unittest.TestCase):
    def test_eval_labels_change_errors_but_never_training_coefficients(self):
        train, evaluation = SimpleNamespace(split='train'), SimpleNamespace(split='eval')
        module = SimpleNamespace(_design=lambda row, augmented: [1.,row['x'],row['x']**2] if augmented else [1.,row['x']])
        training = {h:[{'x':x,'target':2.+3.*x} for x in range(5)] for h in diagnostic.HORIZONS}
        measured = {h:[{'x':x,'target':2.+3.*x} for x in range(3)] for h in diagnostic.HORIZONS}
        def samples(ctx):
            return module, training if ctx is train else measured
        with patch.object(diagnostic,'Inputs',return_value=train), patch.object(diagnostic,'flow_samples',side_effect=samples):
            first = diagnostic.s15(evaluation)
            for rows in measured.values():
                for row in rows:
                    row['target'] += 1000
            second = diagnostic.s15(evaluation)
        self.assertEqual(first['models'],second['models'])
        self.assertGreater(second['rows'][0]['baseline_mse'],first['rows'][0]['baseline_mse']+999999)

    def test_actual_receipts_use_identical_train_fit(self):
        root = Path(__file__).parent/'market-diagnostics-attempt1'
        read = lambda name: json.loads((root/name).read_text())['metrics']
        self.assertEqual(read('s15-train.json')['models'],read('s15-eval.json')['models'])
        self.assertEqual(read('s16-train.json')['frozen_volatility_threshold'],read('s16-eval.json')['frozen_volatility_threshold'])


class ArtifactChecks(unittest.TestCase):
    def test_complete_receipts_match_index_hashes_and_split(self):
        root = Path(__file__).resolve().parents[2]
        count = 0
        for directory in ['market-diagnostics-attempt1','existing-cohort-train-diagnostics','existing-cohort-eval-diagnostics']:
            index = json.loads((root/'research/train_eval_20261107'/directory/'index.json').read_text())
            self.assertTrue(index['all_completed'])
            self.assertEqual(len(index['results']),32 if directory.startswith('market') else 25)
            for row in index['results']:
                path = root/row['path']
                self.assertEqual(diagnostic.digest(path),row['sha256'])
                receipt = json.loads(path.read_text())
                self.assertEqual(receipt['status'],'completed')
                self.assertEqual(receipt['dataset'],diagnostic.DATASET)
                count += 1
        self.assertEqual(count,82)


if __name__ == '__main__':
    unittest.main()
