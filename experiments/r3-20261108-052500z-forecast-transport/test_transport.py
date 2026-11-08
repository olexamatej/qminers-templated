import unittest
import numpy as np
from strategy import HybridTakeReplace
from fit import calibrate, quantile_map


class TransportTest(unittest.TestCase):
    def test_transport_monotonic_symmetric_identity_and_clamped(self):
        s=HybridTakeReplace(RT_MODE=1)
        identity=((0.,0.),(.5,.5),(1.,1.),(2.,2.))
        curved=((0.,0.),(.5,.25),(1.,.75),(2.,1.))
        s.RT_MAPS=((identity,curved),(curved,identity))
        for x in np.linspace(-2,2,101):
            self.assertAlmostEqual(s._rt_transport(x,0),x)
            self.assertAlmostEqual(s._rt_transport(-x,1),-s._rt_transport(x,1))
        values=[s._rt_transport(x,1) for x in np.linspace(-5,5,101)]
        self.assertTrue(np.all(np.isfinite(values)))
        self.assertTrue(np.all(np.diff(values)>=0))
        self.assertEqual(values[0],-1.)
        self.assertEqual(values[-1],1.)
        s.RT_SIGN=-1
        self.assertAlmostEqual(s._rt_transport(.75,0),.5)

    def test_fixed_residual_formula_and_parent_forecast_path(self):
        s=HybridTakeReplace(RT_MODE=1)
        parent=HybridTakeReplace()
        for obj in (s,parent):
            obj.flow_sums=[30,60,100,120,200]
            obj.flow_vol1s=400
        self.assertEqual(s._features(10000,100,101,40,50,60,70,2,3),
                         parent._features(10000,100,101,40,50,60,70,2,3))
        c=s.RT_COEF
        self.assertAlmostEqual(s.rt_flow_delta,c[0]*np.tanh(.1)+c[1]*.25+c[6]*np.tanh(.1))

    def test_invalid_modes_fail(self):
        for params in ({'RT_MODE':3},{'RT_SIGN':0}):
            with self.assertRaises(ValueError):
                HybridTakeReplace(**params)

    def test_duplicate_knots_and_future_observations_do_not_change_fit(self):
        self.assertEqual(quantile_map(np.ones(200),np.linspace(0,2,200)),[[0.,0.],[1.,2.]])
        d={'timestamp_us':np.r_[np.arange(400)*1_000_000,1_500_000_000+np.arange(200)*1_000_000],
           'spread':np.ones(600),'regime':np.arange(600)%2,
           'parent':np.linspace(-2,2,600),'delta':np.sin(np.arange(600))*.1}
        first=calibrate(d)
        d['parent'][400:]=1000
        d['delta'][400:]=-2000
        self.assertEqual(first,calibrate(d))
        self.assertLess(first['last_fitting_observation_us'],first['fit_cutoff_us'])


if __name__ == '__main__':
    unittest.main()
