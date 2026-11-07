import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from research.round1_overview_20261107.analyze import BLOCK, DATASET, END, START, feature_arrays, labels, stats, validate_input


class OverviewTests(unittest.TestCase):
    def test_missing_transition_even_between_grid_points_invalidates_ofi(self):
        t=np.arange(1,13)*100000
        g=pd.DataFrame(dict(timestamp_us=t,bid_qty=np.ones(12)*3,ask_qty=np.ones(12),
            bid=np.ones(12)*99,ask=np.ones(12)*101,ofi_cumulative=np.arange(1,13),ofi_valid_transitions=np.arange(1,13)))
        imbalance,ofi,valid=feature_arrays(g,t-1)
        np.testing.assert_equal(imbalance,np.ones(12)*.5)
        np.testing.assert_equal(ofi[-2:],[10.,10.])
        g.loc[5:,'ofi_valid_transitions']-=1
        self.assertTrue(np.isnan(feature_arrays(g,t-1)[1][-1]))
        g.loc[0,'ask']=np.nan
        self.assertTrue(np.isnan(feature_arrays(g,t-1)[0][0]))

    def test_known_return_and_missing_stays_missing(self):
        g=pd.DataFrame(dict(timestamp_us=[100000,200000,300000,400000],
            source_timestamp_us=[90000,190000,290000,390000],mid=[100.,103.,np.nan,109.]))
        np.testing.assert_equal(labels(g,100000),[3.,np.nan,np.nan,np.nan])

    def test_block_purge_at_exact_boundary(self):
        g=pd.DataFrame(dict(timestamp_us=[BLOCK-200000,BLOCK-100000,BLOCK,BLOCK+100000],
            source_timestamp_us=[BLOCK-200001,BLOCK-100001,BLOCK-1,BLOCK+99999],mid=[1.,2.,20.,25.]))
        np.testing.assert_equal(labels(g,100000),[1.,np.nan,5.,np.nan])
        changed=g.copy()
        changed.loc[2:,'mid']=[10000.,20000.]
        np.testing.assert_equal(labels(g,100000)[:2],labels(changed,100000)[:2])

    def test_future_source_is_not_label(self):
        g=pd.DataFrame(dict(timestamp_us=[100000,200000],source_timestamp_us=[99999,200001],mid=[1.,9.]))
        self.assertTrue(np.isnan(labels(g,100000)[0]))

    def test_translation_and_scale_properties_seed_37(self):
        rng=np.random.default_rng(37)
        for _ in range(100):
            a=rng.normal(size=101)
            a[rng.integers(0,101,size=8)]=np.nan
            self.assertAlmostEqual(stats(a+7)['mean'],stats(a)['mean']+7)
            self.assertAlmostEqual(stats(-a)['sd'],stats(a)['sd'])
            self.assertEqual(stats(a)['n'],int(np.isfinite(a).sum()))
            g=pd.DataFrame(dict(timestamp_us=np.arange(1,102)*100000,source_timestamp_us=np.arange(1,102)*100000-1,mid=a))
            changed=g.copy()
            changed['mid']=a+500
            np.testing.assert_allclose(labels(g,100000),labels(changed,100000),atol=1e-12)

    def test_reserve_identity_and_corruption_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/'input').write_bytes(b'known')
            s=dict(dataset=DATASET,interval_us=[START,END],receipt=dict(excluded_economic_rows_parsed=0),
                conservation_residual=0,artifacts={'input':dict(sha256=hashlib.sha256(b'known').hexdigest())})
            (p/'summary.json').write_text(json.dumps(s))
            validate_input(p)
            (p/'input').write_bytes(b'corrupt')
            with self.assertRaisesRegex(ValueError,'checksum'): validate_input(p)
            s['interval_us'][1]+=1
            (p/'summary.json').write_text(json.dumps(s))
            with self.assertRaisesRegex(ValueError,'TRAIN'): validate_input(p)
            s['interval_us'][1]=END
            s['dataset']='other'
            (p/'summary.json').write_text(json.dumps(s))
            with self.assertRaisesRegex(ValueError,'TRAIN'): validate_input(p)


if __name__=='__main__': unittest.main()
