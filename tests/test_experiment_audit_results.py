import json
from pathlib import Path
import tempfile
import unittest

from experiment_tools.audit_results import inventory


class AuditInventory(unittest.TestCase):
    def test_copies_are_not_trials_conflicts_cannot_rank_reserved_outcomes_stay_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            roots = [Path(temp) / name for name in ('one', 'two')]
            request = {'final': False, 'segment': {'name': 'train'}, 'hypothesis': {'id': 'r2-audit'},
                       'candidate': {'candidate': 'c', 'dataset': 'dataset'}, 'evaluation': {'protocol': 'expanding-walk-forward-v1'}}
            for root in roots:
                directory = root / 'experiments/runs/run1'
                directory.mkdir(parents=True)
                (directory / 'request.json').write_text(json.dumps(request))
                (directory / 'outcome.json').write_text(json.dumps({'status': 'unfinished'}))
                reserved = root / 'experiments/runs/reserved'
                reserved.mkdir()
                (reserved / 'request.json').write_text(json.dumps({**request, 'final': True}))
                (reserved / 'outcome.json').write_text('MUST NOT PARSE')
            first = inventory(roots, 'dataset')
            self.assertEqual(first['errors'], [])
            self.assertEqual(len(first['central']), 1)
            self.assertEqual(first['central'][0]['copies'], 2)
            self.assertIsNone(first['central'][0]['cohort'])
            (roots[1] / 'experiments/runs/run1/outcome.json').write_text('{"status":"failed"}')
            second = inventory(roots, 'dataset')
            self.assertEqual(len(second['central']), 2)
            self.assertTrue(all(r['comparison_gap'] == 'conflicting snapshots of same run ID' for r in second['central']))

    def test_manual_files_stay_separate_from_verified_cohorts_and_partial_lines_are_visible(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / 'experiments/r2-demo/results/stage1.jsonl'
            path.parent.mkdir(parents=True)
            path.write_text('{"name":"leader","pnl":999999}\n{"partial":')
            result = inventory([root], 'dataset')
            self.assertEqual(result['coverage']['comparable_rows'], 0)
            self.assertEqual(result['manual'][0]['records'][0]['pnl'], 999999)
            self.assertEqual(len(result['errors']), 1)
            self.assertEqual(result['errors'][0]['line'], 2)


if __name__ == '__main__':
    unittest.main()
