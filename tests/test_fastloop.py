"""One-step `try`, paired block statistics and the replay explainer on a tiny tape."""
import shutil
import unittest

from experiment_tools.iteration import idea
from experiment_tools.paired import paired
from experiment_tools.store import read_json
import test_evaluation
import test_experiments as fixtures

PARAMETRIC = ("from simulator.strategy import BaseStrategy\n"
              "from simulator.models import OrderRequest, Side, OrderType\n"
              "class Strategy(BaseStrategy):\n"
              " def __init__(self, BUY=0):\n  super().__init__()\n  self.BUY=BUY\n  self.sent=False\n"
              " def on_order_book_change(self,snapshot,trades):\n"
              "  if self.BUY and snapshot.asks and not self.sent:\n"
              "   self.sent=True\n"
              "   self._take()\n"
              " def _take(self):\n"
              "  self.send_order(OrderRequest(side=Side.BUY,price=101,quantity=2,order_type=OrderType.IOC))\n")


class FastLoop(unittest.TestCase):
    setUp = fixtures.Experiments.setUp
    register = fixtures.Experiments.register
    outcome = fixtures.Experiments.outcome
    ready = test_evaluation.Evaluation.ready
    evaluate = test_evaluation.Evaluation.evaluate

    def prepare(self):
        shutil.copytree(fixtures.PROJECT / 'tools', self.root / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        (self.root / 'experiments/TEMPLATE.md').parent.mkdir(parents=True, exist_ok=True)
        self.ready(PARAMETRIC)
        self.baseline = self.evaluate()
        self.assertEqual(self.outcome(self.baseline)['status'], 'completed')
        idea(self.store, 'X1', self.baseline, 'Buying once changes PnL', 'One IOC buy at the ask',
             'BUY=0 reproduces the baseline', fixtures.ATTRIBUTION)

    def test_try_registers_runs_reuses_and_checks_controls(self):
        from tools.fastloop import run_try
        self.prepare()
        result = run_try(self.store, 'X1', variants=[('off', {'BUY': 0}), ('on', {'BUY': 1})],
                         attribution=fixtures.ATTRIBUTION, write_catalog=False)
        rows = {row['variant']: row for row in result['rows']}
        self.assertTrue(result['hypothesis_published'])
        self.assertEqual(result['baseline'], self.baseline)
        self.assertTrue(rows['off']['control_parity'])
        self.assertEqual(rows['off']['assessed']['delta_pnl'], 0)
        self.assertNotIn('control_parity', rows['on'])
        self.assertEqual(rows['on']['candidate'], 'X1-on')
        self.assertTrue((self.root / result['evidence']).is_file())
        self.assertTrue((self.store.base / 'hypotheses/X1/r1.json').is_file())
        # Same inputs again: nothing new is registered or measured.
        again = run_try(self.store, 'X1', variants=[('off', {'BUY': 0}), ('on', {'BUY': 1})],
                        attribution=fixtures.ATTRIBUTION, write_catalog=False)
        self.assertEqual({r['measured'] for r in again['rows']}, {'reused'})
        self.assertEqual({r['run'] for r in again['rows']}, {r['run'] for r in result['rows']})
        # A source edit gets a fresh candidate ID instead of an unrunnable stale one.
        strategy = self.store.base / 'X1/strategy.py'
        strategy.write_text(strategy.read_text() + '# edited\n')
        edited = run_try(self.store, 'X1', variants=[('on', {'BUY': 1})], attribution=fixtures.ATTRIBUTION,
                         write_catalog=False)
        self.assertEqual(edited['rows'][0]['candidate'], 'X1-on-v2')
        self.assertEqual(edited['rows'][0]['measured'], 'new')

    def test_try_rejects_unknown_parameters_and_edited_hypotheses(self):
        from tools.fastloop import parse_variant, run_try
        self.prepare()
        self.assertEqual(parse_variant('big:BUY=1,NAME=x,W=0.5'), ('big', {'BUY': 1, 'NAME': 'x', 'W': 0.5}))
        with self.assertRaisesRegex(ValueError, 'does not accept TYPO'):
            run_try(self.store, 'X1', variants=[('bad', {'TYPO': 1})], attribution=fixtures.ATTRIBUTION,
                    write_catalog=False)
        run_try(self.store, 'X1', variants=[('off', {'BUY': 0})], attribution=fixtures.ATTRIBUTION, write_catalog=False)
        draft = self.store.base / 'X1/hypothesis.json'
        draft.write_text(draft.read_text().replace('Buying once changes PnL', 'Something else'))
        with self.assertRaisesRegex(ValueError, 'revision 2'):
            run_try(self.store, 'X1', variants=[('off', {'BUY': 0})], attribution=fixtures.ATTRIBUTION,
                    write_catalog=False)

    def test_paired_statistics_and_explain_replay_match_the_record(self):
        from tools.explain_run import diff, explain
        from tools.fastloop import run_try
        self.prepare()
        result = run_try(self.store, 'X1', variants=[('on', {'BUY': 1})], attribution=fixtures.ATTRIBUTION,
                         write_catalog=False)
        run = result['rows'][0]['run']
        stats = paired(self.store, run, self.baseline, regimes=False)
        folds = read_json(self.store.run_dir(run) / 'outcome.json')['folds']
        base = read_json(self.store.run_dir(self.baseline) / 'outcome.json')['folds']
        self.assertAlmostEqual(stats['delta_pnl'], sum(f['metrics']['pnl'] - b['metrics']['pnl'] for f, b in zip(folds, base)))
        report = explain(self.store, run)
        self.assertTrue(report['totals']['replay_matches'], report['folds'])
        sites = report['totals']['tags']
        self.assertIn('_take', sites)
        decomposition = report['totals']['decomposition']
        self.assertAlmostEqual(decomposition['unexplained'], 0, places=6)
        comparison = diff(report, explain(self.store, self.baseline))
        self.assertEqual(comparison['first_divergence'] is None, report['totals']['tags'] == {})


if __name__ == '__main__':
    unittest.main()
