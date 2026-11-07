from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
from experiment_tools import tox, hb25
from experiment_tools.evaluation import EvaluationSpec, resolve_fit, make_plan
from experiment_tools.time_splits import Fold
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator

PARENT = Path('experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py')
STRATEGY = Path('experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_tox.py')
DATA = Path('data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv')


def rows():
    rng = np.random.default_rng(813)
    n = 900
    mid = 10000 + np.cumsum(rng.integers(-2, 3, n))
    return np.column_stack((67 + np.arange(n)*100_000, mid-1, mid-1+rng.integers(1,5,n),
                            rng.integers(1, 400, (n, 6)), rng.integers(0, 100, (n, 2))))


def test_online_offline_features():
    d = rows()
    strategy = load_strategy_from_file(STRATEGY)
    observed = []
    for row in d:
        trades = [SimpleNamespace(quantity=int(row[9]), book_side='ask', taker_owner='market'),
                  SimpleNamespace(quantity=int(row[10]), book_side='bid', taker_owner='market')]
        observed.append(strategy._tox_features(int(row[0]), *row[1:5], trades))
    x, y, w, t = tox.build(d, 80_000_067)
    expected = []
    for k in range(1, len(d)):
        if d[k,0]+1_000_000 < 80_000_067 and d[k-1,0]-10_000_000 >= 67:
            for side, col in enumerate((9,10)):
                if d[k,col] > 0:
                    expected.append(observed[k-1][side])
    assert set(x[:,-1]) == {0.,1.}
    np.testing.assert_allclose(x, expected, rtol=0, atol=1e-9)


def test_fit_causality(tmp_path):
    d = rows()
    fold = Fold('expanding', 1, ((67,60_000_067),), (60_000_067,80_000_067))
    np.save(tmp_path/'market.npy', d)
    a = tox.fit(fold, tmp_path, tmp_path/'a')
    d[d[:,0] >= 60_000_067,1:] *= 3
    d = np.vstack((d, d[-1] + np.array([100_000]+[0]*10)))
    np.save(tmp_path/'market.npy', d)
    assert a == tox.fit(fold, tmp_path, tmp_path/'b')


def test_recipe_and_hb25_unchanged(tmp_path):
    spec = EvaluationSpec(fit='hb25-ols-v1+tox-v1')
    plan = make_plan(SimpleNamespace(segments=[SimpleNamespace(start_us=67,end_us=3_600_000_000)]),spec)
    assert len(plan) == 5 and plan[0].training[0][0] == 67
    assert resolve_fit(STRATEGY.read_text(), EvaluationSpec(fit='hb25-ols-v1+tox-v1')) == 'hb25-ols-v1+tox-v1'
    rng = np.random.default_rng(4)
    x = np.column_stack((np.ones(900),rng.normal(size=(900,25))))
    d = rows(); ts=d[:,0]
    np.save(tmp_path/'market.npy',d); np.save(tmp_path/'features.npy',x)
    np.savez(tmp_path/'labels.npz',ts=ts,y=rng.normal(size=900),information_start=ts-10_000_000,
             information_end=ts+1_005_000,label_available=np.ones(900,dtype=bool))
    fold=Fold('expanding',1,((67,60_000_067),),(60_000_067,80_000_067))
    a=hb25.fit(fold,tmp_path,tmp_path/'a')
    b=hb25.fit(fold,tmp_path,tmp_path/'b'); tox.fit(fold,tmp_path,tmp_path/'b')
    assert a == b


@pytest.mark.skipif(not DATA.exists(),reason='R2 snapshot not installed')
def test_native_replay_parity():
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    results=[]
    for path in (PARENT,STRATEGY):
        strategy=load_strategy_from_file(path)
        results.append(ExchangeSimulator(strategy,hb25.config()).run(DATA,start_us=1_800_000_000,end_us=1_860_000_000))
    assert results[0].model_dump() == results[1].model_dump()

@pytest.mark.skipif(not DATA.exists(),reason='R2 snapshot not installed')
def test_callback_feature_parity():
    class Instrumented(hb25.Observer):
        def __init__(self):
            super().__init__()
            self.strategy = load_strategy_from_file(STRATEGY)
            self.features = []

        def on_order_book_change(self, snapshot, trades):
            before = len(self.rows)
            super().on_order_book_change(snapshot, trades)
            if len(self.rows) != before:
                row = self.rows[-11:]
                self.features.append(self.strategy._tox_features(row[0], *row[1:5], trades))

    observer = Instrumented()
    ExchangeSimulator(observer,hb25.config()).run(DATA,start_us=0,end_us=25_000_000)
    d = np.asarray(observer.rows).reshape(-1,11)
    x, _, _, _ = tox.build(d,25_000_000)
    expected = []
    for k in range(1,len(d)):
        if d[k,0]+1_000_000 < 25_000_000 and d[k-1,0]-10_000_000 >= 67:
            for side, col in enumerate((9,10)):
                if d[k,col] > 0:
                    expected.append(observer.features[k-1][side])
    assert len(expected) > 0
    np.testing.assert_allclose(x, expected, rtol=0,atol=1e-9)


def test_labels_weights_and_strict_boundaries():
    d = np.array([[67,99,101,10,20,0,0,1,1,0,0],
                  [10_000_067,100,102,30,40,0,0,1,1,0,0],
                  [10_100_067,102,104,30,40,0,0,1,1,300,50],
                  [11_100_067,110,112,30,40,0,0,1,1,0,0]])
    x,y,w,t = tox.build(d,11_100_068)
    np.testing.assert_array_equal(y,[5,-5])
    np.testing.assert_array_equal(w,[200,50])
    np.testing.assert_array_equal(t,[10_100_067,10_100_067])
    np.testing.assert_allclose(x[:,0],[1,1])
    np.testing.assert_array_equal(x[:,-1],[1.,1.])
    assert len(tox.build(d,11_100_067)[1]) == 0


def test_edge_modes():
    strategy=load_strategy_from_file(STRATEGY)
    strategy.TOX_COEF=(1.,0.,0.,0.,0.,0.,0.,0.)
    strategy.TOX_TAU=1.
    strategy.TOX_MODE=1
    assert strategy._tox_edge((1.,)*8,1.) == 0.
    assert strategy._tox_edge((2.,)*8,0.) == 1.
    strategy.TOX_MODE=2
    assert strategy._tox_edge((1.,)*8,1.) == 1.
    assert strategy._tox_edge((1.5,)*8,0.) == 1.5
    assert strategy._tox_edge((5.,)*8,1.) == 2.
