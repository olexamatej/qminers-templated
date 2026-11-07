"""Fit containment, export and probability/quantile mechanics on artificial data."""
import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
import numpy as np
from experiment_tools import yx_models
from experiment_tools.signal_observer import SignalObserver
from experiment_tools.time_splits import Fold
from simulator.main import load_strategy_from_file

ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/'experiments/r2-20261107-204823z-yx10-logistic-takes/strategy.py'

class ModelChecks(unittest.TestCase):
    def load(self,**params): return load_strategy_from_file(PATH,parameters=params)

    def data(self,cache):
        rng=np.random.default_rng(29)
        x=rng.normal(size=(700,26));x[:,0]=1
        ts=np.arange(700)*1000000+1
        y=x[:,1]*1.3+x[:,2]*.7+rng.normal(size=len(x))*.5
        np.save(cache/'features.npy',x)
        np.savez(cache/'labels.npz',ts=ts,y=y,information_start=ts-60000000,
                 information_end=ts+1005000,label_available=np.ones(len(x),bool))
        (cache/'extraction.json').write_text('{}')
        return x,y

    def test_models_fit_export_and_ignore_future_rows(self):
        yx_models.validate_source(PATH.read_text())
        fold=Fold('expanding',1,((1,500000001),),(500000001,700000001))
        with tempfile.TemporaryDirectory() as tmp:
            cache=Path(tmp);x,y=self.data(cache)
            results={}
            for kind in ('historical','ols','ridge','huber','logistic','quantile','table','signmag','hetero'):
                strategy=self.load(MODEL=kind,REG=.1)
                target=cache/kind;target.mkdir()
                fitted=yx_models.fit(fold,cache,target,strategy)
                yx_models.apply(strategy,fitted)
                strategy.feature_x=tuple(x[200,1:])
                value=strategy._take_signal(200000001,.5)
                self.assertTrue(np.isfinite(value))
                self.assertLess(fitted['information_end_us'],500000001)
                results[kind]=fitted
            z=dict(np.load(cache/'labels.npz'))
            outside=~fold.training_mask(z['information_start'],z['information_end'])
            x[outside]=1e9;z['y'][outside]=-1e9
            np.save(cache/'features.npy',x);np.savez(cache/'labels.npz',**z)
            for kind in ('logistic','quantile','table'):
                target=cache/(kind+'-future');target.mkdir()
                fitted=yx_models.fit(fold,cache,target,self.load(MODEL=kind,REG=.1))
                self.assertEqual(fitted,results[kind])

    def test_logistic_negative_expected_moves_cannot_reverse_into_take(self):
        s=self.load(MODEL='logistic');s.feature_x=(0.,)*25
        s.MODEL_ARTIFACT=dict(heads=[dict(intercept=0.,coef=[0.]*25)]*2,
            magnitudes=[[-1.,-1.],[-3.,-3.]],gates={'.75':[0.,0.],'0.75':[0.,0.]})
        self.assertEqual(s._take_signal(1,0),0)

    def test_sign_probability_complement_includes_zero_moves(self):
        strategy=SimpleNamespace(MODEL='signmag',LABEL_H=.75,_take_signal=lambda now,h:0.)
        observer=SignalObserver(strategy,(0,2000000))
        observer.rows=[[0,.2,.2,.2,.4,.6,.2,100.,0.]]
        result=observer.result()['overall']['probability_buy_sell']
        self.assertEqual([row['positive'] for row in result],[0,1])

    def test_signal_observer_same_timestamp_maturity_and_end_exclusion(self):
        strategy=SimpleNamespace(MODEL='historical',last_mid=100.,model_output=(1.,1.,None,None),
                                  _take_signal=lambda now,h:1.)
        observer=SignalObserver(strategy,(0,2000000))
        for now,mid in [(0,100.),(5000,101.),(5000,102.),(5001,102.),(1005000,104.),(1005000,105.),(1005001,105.)]:
            strategy.last_mid=mid;self.assertEqual(strategy._take_signal(now,1.),1.)
        result=observer.result()
        self.assertEqual(result['overall']['count'],1)
        self.assertEqual(result['overall']['mse'],4.)
        self.assertEqual(result['unmatured_labels'],1)


class ModelRunnerIntegration(unittest.TestCase):
    def test_five_fold_fit_and_forecast_observer_preserve_actions(self):
        import test_experiments as fixtures
        from experiment_tools.evaluation import run_evaluation,EvaluationSpec
        case=fixtures.Experiments();case.setUp();self.addCleanup(case.doCleanups)
        case.strategy.write_text(PATH.read_text())
        events=['0,Insert,b,B,100000,99,G','0.000001,Insert,a,A,100000,101,G']
        for n in range(1,4001): events.append(f'{n/10},Insert,{n},{"B" if n%2 else "A"},1,{101 if n%2 else 99},F')
        case.tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'+'\n'.join(events)+'\n')
        case.segments=[dict(name=n,start_us=a,end_us=b,initial_exposure='explored') for n,a,b in
                       [('train',0,360000000),('validation',360000000,380000000),('check',380000000,400000001)]]
        case.register()
        case.store.add_candidate(dict(candidate='C002',hypothesis_revision='H001-r1',dataset=case.dataset.id,
                                      strategy='strategies/probe.py',params=dict(MODEL='logistic')))
        paths=[]
        for observe in (False,True):
            run=run_evaluation(case.store,config=case.store.base/'configs/C002.json',attribution=fixtures.ATTRIBUTION,
                spec=EvaluationSpec(fit='yx-model-v1',model_available_us=1,observe_execution=True,observe_forecast=observe),fold_workers=1)
            self.assertEqual(case.outcome(run)['status'],'completed',case.outcome(run))
            paths.append(case.store.run_dir(run))
        for fold in range(1,6):
            off,on=[p/'folds'/str(fold) for p in paths]
            self.assertEqual((off/'result.json').read_bytes(),(on/'result.json').read_bytes())
            self.assertEqual(json.loads((off/'execution.json').read_text())['actions_sha256'],json.loads((on/'execution.json').read_text())['actions_sha256'])
            self.assertGreater(json.loads((on/'forecast.json').read_text())['overall']['count'],0)
