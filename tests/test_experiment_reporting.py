"""Score semantics and denominator regressions from the R2 reporting audit."""

import copy
import itertools
import unittest

from experiment_tools.reporting import score_context, context_cells, full_tape_cell, fold_scores_cell


class ScoreReporting(unittest.TestCase):
    def records(self):
        values = [29014, 25885, 13601, 13091, 15542]
        folds = [{'fold': i + 1, 'validation': [1350000000 + i * 450000000, 1800000000 + i * 450000000],
                  'metrics': {'pnl': v}} for i, v in enumerate(values)]
        request = {'evaluation': {'protocol': 'expanding-walk-forward-v1', 'fit': 'hb25-ols-v1',
                                 'folds': folds}, 'segment': {'start_us': 0, 'end_us': 3600000000}}
        return request, {'status': 'completed', 'folds': folds, 'metrics': {'pnl': sum(values)}}

    def test_actual_97133_is_sum_over_37_5_minutes_not_train_60(self):
        request, outcome = self.records()
        context = score_context(request, outcome)
        self.assertEqual(context['pnl_mean_fold'], 19426.6)
        self.assertEqual(context['scored_seconds'], 2250)
        self.assertAlmostEqual(context['pnl_per_minute'], 97133 / 37.5)
        self.assertEqual(context['issues'], [])

    def test_permutation_preserves_total_duration_and_mean(self):
        request, outcome = self.records()
        expected = score_context(request, outcome)
        for folds in itertools.permutations(outcome['folds']):
            result = score_context(request, {**outcome, 'folds': list(folds)})
            for field in ('scored_seconds', 'pnl_mean_fold', 'pnl_per_minute', 'issues'):
                self.assertEqual(result[field], expected[field])

    def test_duration_scaling_changes_rate_not_mean(self):
        request, outcome = self.records()
        for scale in (0.5, 2, 10):
            scaled = copy.deepcopy(outcome)
            for f in scaled['folds']:
                f['validation'] = [v * scale for v in f['validation']]
            result = score_context(request, scaled)
            self.assertEqual(result['pnl_mean_fold'], 19426.6)
            self.assertAlmostEqual(result['pnl_per_minute'], 97133 / (37.5 * scale))

    def test_purged_and_fixed_labels_are_not_expanding(self):
        request, outcome = self.records()
        request['evaluation'].update(protocol='purged-kfold-v1', fit='fixed')
        cells = context_cells(request, outcome)
        self.assertIn('purged-kfold-v1 / fit=fixed', cells[0])
        self.assertNotIn('expanding', cells[0])

    def test_inconsistent_or_partial_results_have_no_derived_rank_metrics(self):
        request, outcome = self.records()
        for broken in ({**outcome, 'folds': outcome['folds'][:4]},
                       {**outcome, 'metrics': {'pnl': 999999}},
                       {**outcome, 'status': 'failed'},
                       {**outcome, 'validation_seconds': 3600}):
            result = score_context(request, broken)
            self.assertIsNone(result['pnl_mean_fold'])
            self.assertIsNone(result['pnl_per_minute'])

    def test_missing_intervals_are_unknown_not_whole_train(self):
        request, outcome = self.records()
        request['evaluation'].pop('folds')
        for f in outcome['folds']:
            f.pop('validation')
        result = score_context(request, outcome)
        self.assertIsNone(result['scored_seconds'])
        self.assertIsNone(result['pnl_per_minute'])
        self.assertIn('missing scored intervals', result['issues'])

    def test_continuous_account_has_no_fold_average(self):
        request = {'segment': {'start_us': 0, 'end_us': 6000000000}}
        result = score_context(request, {'status': 'completed', 'metrics': {'pnl': 232308.75}})
        self.assertEqual(result['aggregation'], 'single account PnL')
        self.assertEqual(result['scored_seconds'], 6000)
        self.assertIsNone(result['pnl_mean_fold'])

    def test_full_tape_requires_whole_dataset_single_account_not_fold_sum(self):
        request, outcome = self.records()
        self.assertIn('unavailable', full_tape_cell(request, outcome))
        request = {'dataset': {'first_us': 67, 'last_us': 5999996013},
                   'segment': {'start_us': 67, 'end_us': 5999996014}}
        self.assertIn('unavailable', full_tape_cell(request, outcome))
        outcome = {'status': 'completed', 'metrics': {'pnl': 97133}}
        self.assertIn('97133; 1 continuous account', full_tape_cell(request, outcome))
        request['segment']['end_us'] = 3600000000
        self.assertIn('unavailable', full_tape_cell(request, outcome))
        request['segment']['end_us'] = 5999996014
        self.assertIn('unavailable', full_tape_cell(request, {**outcome, 'status': 'failed'}))

    def test_each_fold_is_reported_and_incomplete_runs_are_pending(self):
        request, outcome = self.records()
        self.assertEqual(fold_scores_cell(request, outcome),
                         'F1: 29014; F2: 25885; F3: 13601; F4: 13091; F5: 15542')
        self.assertIn('pending', fold_scores_cell(request, {**outcome, 'status': 'running'}))


if __name__ == '__main__':
    unittest.main()
