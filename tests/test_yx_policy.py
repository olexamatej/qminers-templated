"""Leakage, pending risk, marginal depth and disabled-policy parity checks."""
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
import numpy as np
from experiment_tools import yx_policy
from experiment_tools.evaluation import resolve_fit, EvaluationSpec
from experiment_tools.execution_observer import ExecutionObserver
from experiment_tools.time_splits import Fold
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / 'experiments/r2-20261107-204823z-yx7-vol-hurdle/strategy.py'
PARENT = ROOT / 'experiments/r2-20261107-204823z-yx2-measurement-contract/hb5_probe.py'

class PolicyChecks(unittest.TestCase):
    def load(self, **params):
        return load_strategy_from_file(POLICY, parameters=params)

    def test_prefix_fit_excludes_feature_and_label_future_and_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp)
            rng = np.random.default_rng(11)
            x = rng.normal(size=(250, 26)); x[:, 0] = 1
            x[:, 22:24] = abs(x[:, 22:24]) + 3
            ts = np.arange(250) * 1000000 + 1
            label_end = ts + 1005000
            np.savez(cache/'labels.npz', ts=ts, y=rng.normal(size=250),
                     information_start=ts-60000000, information_end=label_end, label_available=np.ones(250,bool))
            np.save(cache/'features.npy', x)
            (cache/'extraction.json').write_text('{}')
            fold = Fold('expanding',1,((1,200000001),),(200000001,300000001))
            first = cache/'first'; first.mkdir()
            a = yx_policy.fit(fold,cache,first,self.load())
            z = dict(np.load(cache/'labels.npz'))
            outside = ~fold.training_mask(z['information_start'],z['information_end'])
            x[outside] = 9999999.; z['y'][outside] = -9999999.
            np.save(cache/'features.npy',x); np.savez(cache/'labels.npz',**z)
            second = cache/'second'; second.mkdir()
            b = yx_policy.fit(fold,cache,second,self.load())
            self.assertEqual(a,b)
            self.assertLess(a['information_end_us'],200000001)
            self.assertGreaterEqual(a['information_start_us'],1)
            yx_policy.apply(self.load(),a)
            a['values']['PRED_REF']=0
            with self.assertRaises(ValueError): yx_policy.apply(self.load(),a)

    def test_fit_contract_and_availability_are_required(self):
        source = POLICY.read_text()
        with self.assertRaises(ValueError): resolve_fit(source,EvaluationSpec(fit='yx-policy-v1'))
        self.assertEqual(resolve_fit(source,EvaluationSpec(fit='yx-policy-v1',model_available_us=67)), 'yx-policy-v1')
        with self.assertRaises(ValueError): yx_policy.validate_source(source.replace('lags[0], lags[1]', 'lags[1], lags[0]'))

    def test_deeper_take_caps_each_marginal_price_and_reserves_pending_cancel(self):
        s = self.load(FAMILY='deep',DEPTH=3,SURPLUS=.3)
        s.inv=10; s.lim=(100,100); s.pred=2.; s.cal_r=1.
        s.orders={'canceling':[1,99,50,2,0]}
        s.policy_depth=([SimpleNamespace(owner='market',price=p,quantity=q) for p,q in [(101,10),(102,20),(103,30)]],[])
        sent=[]; s.send_order=lambda o:sent.append(o) or 'new'; s.cancel_order=lambda oid:None
        s._take(1,101,1000000)
        self.assertEqual((sent[0].price,sent[0].quantity),(102,30))
        self.assertLessEqual(s.inv+sum(o[2] for o in s.orders.values() if o[0]==1),100)
        self.assertEqual(s.policy_counts['deep_extra_requested'],20)

    def test_wait_confirmation_and_retain_are_distinct(self):
        for mode, expected in [('wait',0),('partial',1),('retain',1)]:
            s=self.load(RETAIN=mode); s.lim=(100,100); s.inv=0
            s.orders={'old':[1,99,50,1,0]}; sent=[]; cancels=[]
            s.send_order=lambda o:sent.append(o) or 'new'; s.cancel_order=cancels.append
            s._take(1,101,1000000)
            self.assertEqual(len(sent),expected)
            self.assertEqual(len(cancels),int(mode!='retain'))

    def test_disabled_policy_is_exact_strict_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            tape=Path(tmp)/'tape.csv'
            events=['0,Insert,1,B,10000,99,G','0,Insert,2,A,10000,101,G']
            for n in range(1,400): events.append(f'{n/10},Insert,{n+2},{"B" if n%2 else "A"},10,{101 if n%2 else 99},F')
            tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'+'\n'.join(events)+'\n')
            outputs=[]
            for s in [self.load(),load_strategy_from_file(PARENT,parameters=dict(OVERSUB=False,TAKE_OVERSUB=False,TAKE_CANCEL=True))]:
                engine=ExchangeSimulator(s,SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000))
                observer=ExecutionObserver(s)
                outputs.append((engine.run(tape).model_dump(),observer.result()['actions_sha256']))
            self.assertEqual(outputs[0],outputs[1])


class PolicyRunnerIntegration(unittest.TestCase):
    def test_full_five_fold_policy_fit_is_saved_and_does_not_refit_forecast(self):
        import test_experiments as fixtures
        from experiment_tools.evaluation import run_evaluation
        case = fixtures.Experiments()
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.strategy.write_text(POLICY.read_text())
        events=['0,Insert,b,B,100000,99,G','0.000001,Insert,a,A,100000,101,G']
        for n in range(1,4001):
            events.append(f'{n/10},Insert,{n},{"B" if n%2 else "A"},1,{101 if n%2 else 99},F')
        case.tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'+'\n'.join(events)+'\n')
        case.segments=[dict(name=name,start_us=a,end_us=b,initial_exposure='explored')
                       for name,a,b in [('train',0,360000000),('validation',360000000,380000000),('check',380000000,400000001)]]
        case.register()
        run=run_evaluation(case.store,config=case.config,attribution=fixtures.ATTRIBUTION,
                           spec=EvaluationSpec(fit='yx-policy-v1',model_available_us=1),fold_workers=1)
        outcome=case.outcome(run)
        self.assertEqual(outcome['status'],'completed',outcome)
        self.assertEqual(outcome['completed_folds'],5)
        for fold in range(1,6):
            fit=json.loads((case.store.run_dir(run)/'folds'/str(fold)/'fit.json').read_text())
            self.assertEqual(fit['mode'],'yx-policy-v1')
            self.assertEqual(fit['forecast']['coef'],list(load_strategy_from_file(POLICY).COEF))
            self.assertLess(fit['information_end_us'],fit['fold']['validation'][0])
