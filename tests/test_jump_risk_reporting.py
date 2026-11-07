"""Full-tape reporting must never reuse a reset-fold sum as continuous PnL."""
import importlib.util
from pathlib import Path
import unittest

PATH=Path(__file__).resolve().parents[1]/'research/r2_jump_risk_20261107/report_economics.py'
spec=importlib.util.spec_from_file_location('jump_reporting',PATH)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class JumpRiskReportingTest(unittest.TestCase):
    def summary(self,aggregate=4):
        return module.summarize('gate',{'upload_sha256':'code','run':'run'},
            {'folds':[{'fold':1,'validation':[10,20],'metrics':{'pnl':7}},
                      {'fold':2,'validation':[20,30],'metrics':{'pnl':-3}}],
             'metrics':{'pnl':aggregate}},
            {'id':'data','first_us':1,'last_us':99},
            {'planned_full_replay_fit':{'recipe':'hb25-ols-v1','fit_interval_us':[1,30]}})

    def test_full_tape_stays_unavailable_when_only_folds_exist(self):
        r=self.summary()
        self.assertIsNone(r['full_tape']['pnl'])
        self.assertEqual(r['full_tape']['status'],'unavailable')
        self.assertEqual(r['measured_segment']['aggregate_pnl'],4)
        self.assertFalse(r['measured_segment']['aggregate_is_continuous_pnl'])

    def test_intervals_account_resets_and_identities_are_explicit(self):
        r=self.summary()
        self.assertEqual(r['full_tape']['interval_us'],[1,100])
        self.assertEqual(r['full_tape']['account_mode'],'one-continuous-replay')
        self.assertEqual(r['measured_segment']['interval_us'],[10,30])
        self.assertEqual([f['interval_us'] for f in r['measured_segment']['folds']],[[10,20],[20,30]])
        self.assertTrue(all(f['account_mode']=='independent-reset-replay' for f in r['measured_segment']['folds']))
        self.assertEqual((r['dataset_sha256'],r['strategy_upload_sha256']),('data','code'))
        self.assertEqual(r['comparison_baseline'],'baseline')
        self.assertFalse(r['full_tape']['independent_holdout'])

    def test_inconsistent_aggregate_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'aggregate'):
            self.summary(aggregate=400)


if __name__=='__main__':
    unittest.main()
