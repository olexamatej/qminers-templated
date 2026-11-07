"""Reset-fold sums must never become continuous full-tape PnL."""
import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / 'research/r2_information_first_20261107/report_pnl.py'
SPEC = importlib.util.spec_from_file_location('if_pnl', PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class InformationFirstPnlReportingTest(unittest.TestCase):
    def view(self, aggregate=4, status='completed'):
        return MODULE.summarize(
            {'id': 'run', 'dataset': {'id': 'data', 'first_us': 1, 'last_us': 99},
             'candidate': {'candidate': 'policy', 'strategy': 'policy.py',
                           'source_sha256': {'policy.py': 'code'}},
             'evaluation': {'protocol': 'expanding-walk-forward-v1', 'fit': 'hb25-ols-v1',
                            'folds': [{}, {}]}},
            {'status': status, 'metrics': {'pnl': aggregate},
             'folds': [{'fold': 1, 'validation': [10, 20], 'metrics': {'pnl': 7}},
                       {'fold': 2, 'validation': [20, 30], 'metrics': {'pnl': -3}}]},
            ['baseline'])

    def test_fold_sum_is_separate_from_unmeasured_continuous_pnl(self):
        result = self.view()
        self.assertIsNone(result['full_tape']['pnl'])
        self.assertEqual(result['full_tape']['status'], 'unavailable')
        self.assertEqual(result['full_tape']['interval_us'], [1, 100])
        self.assertEqual(result['measured_segment']['aggregate_pnl'], 4)
        self.assertFalse(result['measured_segment']['aggregate_is_continuous_pnl'])
        self.assertEqual([f['interval_us'] for f in result['measured_segment']['folds']],
                         [[10, 20], [20, 30]])
        self.assertEqual(result['strategy_source_sha256'], 'code')
        self.assertEqual(result['comparison_baseline_runs'], ['baseline'])

    def test_inconsistent_aggregate_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'aggregate'):
            self.view(aggregate=400)

    def test_failed_run_does_not_report_a_completed_aggregate(self):
        self.assertIsNone(self.view(status='failed')['measured_segment']['aggregate_pnl'])
