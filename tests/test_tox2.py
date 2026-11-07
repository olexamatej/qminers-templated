from pathlib import Path
from types import SimpleNamespace
import json
import pytest
import numpy as np
from experiment_tools import tox, hb25
from experiment_tools.evaluation import EvaluationSpec, resolve_fit, make_plan
from experiment_tools.time_splits import Fold
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator
from test_tox import rows, DATA

STRATEGY = Path('experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_tox2_b.py')


def test_native_callback_features():
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    class Observer(hb25.Observer):
        def __init__(self):
            super().__init__()
            self.strategy = load_strategy_from_file(STRATEGY)
            self.features = []
            self.fold_start = None

        def on_order_book_change(self, snapshot, trades):
            before = len(self.rows)
            super().on_order_book_change(snapshot, trades)
            if len(self.rows) != before:
                r = self.rows[-11:]
                if self.fold_start is None and r[0] >= 10_000_067:
                    self.strategy = load_strategy_from_file(STRATEGY)
                    self.fold_start = r[0]
                self.features.append(self.strategy._tox_features(r[0], *r[1:9], trades))
    observer = Observer()
    ExchangeSimulator(observer, hb25.config()).run(DATA, start_us=0, end_us=85_000_000)
    d = np.asarray(observer.rows).reshape(-1, 11)
    x, _, _, t = tox.build_v2(d, 85_000_000)
    expected = []
    for k in range(1, len(d)):
        if d[k, 0]+1_000_000 < 85_000_000 and d[k-1, 0]-10_000_000 >= 67:
            for side, col in enumerate((9, 10)):
                if d[k, col] > 0 and d[k-1, 0] >= observer.fold_start + 60_000_000:
                    expected.append(observer.features[k-1][side])
    assert len(expected) > 0
    np.testing.assert_allclose(x[d[np.searchsorted(d[:,0],t)-1,0] >= observer.fold_start + 60_000_000], expected, rtol=0, atol=1e-9)


def test_causality_and_v1_prefix(tmp_path):
    d = rows()
    fold = Fold('expanding', 1, ((67,60_000_067),), (60_000_067,80_000_067))
    np.save(tmp_path/'market.npy', d)
    a = tox.fit_v2(fold, tmp_path, tmp_path/'a')
    np.testing.assert_array_equal(tox.build_v2(d,60_000_067)[0][:,:8], tox.build(d,60_000_067)[0])
    d[d[:,0] >= 60_000_067,1:] *= 3
    np.save(tmp_path/'market.npy',d)
    assert a == tox.fit_v2(fold,tmp_path,tmp_path/'b')
    assert a['version'] == 2 and len(a['coef']) == 14


@pytest.mark.parametrize('recipe,strategy_path,version', [
    ('hb25-ols-v1+tox-v1', STRATEGY.with_name('tsl0_tox.py'), 1),
    ('hb25-ols-v1+tox-v2', STRATEGY, 2),
])
@pytest.mark.parametrize('cache_enabled', [False, True])
def test_recipe_hb25(tmp_path, monkeypatch, recipe, strategy_path, version, cache_enabled):
    spec = EvaluationSpec(fit=recipe)
    assert resolve_fit(strategy_path.read_text(), spec) == spec.fit
    plan = make_plan(SimpleNamespace(segments=[SimpleNamespace(start_us=67,end_us=3_600_000_000)]),spec)
    assert len(plan) == 5
    rng = np.random.default_rng(4)
    d = rows(); ts = d[:,0]
    np.save(tmp_path/'market.npy',d)
    np.save(tmp_path/'features.npy',np.column_stack((np.ones(900),rng.normal(size=(900,25)))))
    np.savez(tmp_path/'labels.npz',ts=ts,y=rng.normal(size=900),information_start=ts-10_000_000,
             information_end=ts+1_005_000,label_available=np.ones(900,dtype=bool))
    fold=Fold('expanding',1,((67,60_000_067),),(60_000_067,80_000_067))
    a=hb25.fit(fold,tmp_path,tmp_path/'a')
    b=hb25.fit(fold,tmp_path,tmp_path/'b')
    tox.fit_v2(fold,tmp_path,tmp_path/'b')
    assert a == b
    # Execute recipe dispatch through its real worker, stopping before trading.
    from experiment_tools.evaluation import worker
    import experiment_tools.runner as runner
    import simulator.simulator as simulator
    class Fitted(Exception):
        pass
    captured = []
    monkeypatch.setenv('QMINERS_CACHE', '1' if cache_enabled else '0')
    monkeypatch.setenv('QMINERS_CACHE_DIR', str(tmp_path/'shared-cache'))
    monkeypatch.setenv('QMINERS_FOLD_JOBS', '1')
    class StopBeforeReplay:
        def __init__(self, strategy, config):
            captured.append(strategy)
            raise Fitted
    StopBeforeReplay.__module__ = 'simulator._engine_native'
    monkeypatch.setattr(runner, 'prepare_backend', lambda candidate: None)
    monkeypatch.setattr(simulator, 'ExchangeSimulator', StopBeforeReplay)
    def prepare(data, cache, cutoff):
        cache.mkdir(parents=True, exist_ok=True)
        for name in ('market.npy', 'features.npy', 'labels.npz'):
            (cache/name).write_bytes((tmp_path/name).read_bytes())
    monkeypatch.setattr(hb25, 'prepare', prepare)
    request = dict(id='smoke', expected_backend='simulator._engine_native',
                   candidate=dict(candidate='smoke', hypothesis_revision='fixture', dataset='0'*64,
                                  strategy=str(strategy_path), source_sha256={}, seed=0, params={}),
                   dataset={'id': '0'*64}, environment={},
                   evaluation=dict(fit=spec.fit, folds=[fold.to_dict()], requested_spec={}))
    path = tmp_path/'request.json'
    path.write_text(json.dumps(request))
    with pytest.raises(Fitted):
        worker(path, DATA, tmp_path/'logs')
    assert tuple(captured[0].COEF) == tuple(a['coef'])
    assert captured[0].INTERCEPT == a['intercept']
    result = json.loads((tmp_path/'folds/1/tox_fit.json').read_text())
    assert result.get('version', 1) == version
    for key in ('coef', 'intercept', 'mu', 'sd', 'tau'):
        assert getattr(captured[0], 'TOX_' + key.upper()) == result[key]


def test_extra_feature_boundaries():
    d = rows()
    strategy = load_strategy_from_file(STRATEGY)
    observed=[]
    for r in d:
        trades=[SimpleNamespace(quantity=r[9],book_side='ask',taker_owner='market'),
                SimpleNamespace(quantity=r[10],book_side='bid',taker_owner='market')]
        observed.append(strategy._tox_features(r[0],*r[1:9],trades))
    x,_,_,_=tox.build_v2(d,80_000_067)
    expected=[]
    for k in range(1,len(d)):
        if d[k,0]+1_000_000 < 80_000_067 and d[k-1,0]-10_000_000 >= 67:
            for side,col in enumerate((9,10)):
                if d[k,col]>0:
                    expected.append(observed[k-1][side])
    np.testing.assert_allclose(x,expected,rtol=0,atol=1e-9)


def test_known_extra_values():
    d = np.array([[67,99,101,10,20,5,7,1,3,0,0],
                  [1_000_067,99,101,10,20,5,7,1,3,0,0],
                  [10_000_067,104,106,30,10,5,7,1,3,0,0],
                  [10_100_067,104,106,30,10,5,7,1,3,20,20],
                  [11_200_067,104,106,30,10,5,7,1,3,0,0]])
    x,_,_,_=tox.build_v2(d,11_200_068)
    np.testing.assert_allclose(x[:,8:], [[.5,1,.5,0,np.log1p(52),np.log1p(10)-np.log1p(20)],
                                      [-.5,1,-.5,0,np.log1p(52),np.log1p(30)-np.log1p(10)]],atol=1e-12)
    d[:,1:3] = [99,101]
    assert np.all(tox.build_v2(d,11_200_068)[0][:,11] == np.log1p(60))
