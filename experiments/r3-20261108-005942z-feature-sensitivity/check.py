"""Independent fixture assertions, constructor coverage and original flow stream parity."""
from pathlib import Path
import json
import math
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from feature_state import FeatureState
from simulator.main import load_strategy_from_file
from tools.tape_toolbox import Lifecycle, RULES, load_rules, numeric_rows, verified
from dashboard.build_market import sha256

HERE=Path(__file__).resolve().parent


def check():
    expected={'touch':(.5,.5), 'depth':(.8,.8), 'microprice':(.5,.375),
              'ofi':(1.5,.75), 'momentum':(1.,.5), 'burst':(1.,1.),
              'spread':(2.,1.5), 'age':(0.,10/21)}
    for feature,(a,b) in expected.items():
        state=FeatureState(feature=feature,window_us=20000,min_volume=0)
        for row in [(0,99,101,10,30,50,50,0,0), (10000,100,102,30,10,90,10,0,0),
                    (20000,100,102,30,10,90,10,0,0)]:
            state.step(*row)
        assert math.isclose(state.value,a,abs_tol=1e-10), (feature,state.value,a)
        state.step(30000,101,102,30,10,90,10,0,0)
        assert math.isclose(state.value,b,abs_tol=1e-10), (feature,state.value,b)
    state=FeatureState()
    state.active=[True,False]
    assert state.opening_cap(-1,30,5,130)==25
    state.response=0
    assert state.opening_cap(-1,30,5,125)==75
    state.response=2
    assert state.target(-1,103,-30,99,103)==0
    assert state.target(-1,103,30,99,103)==103
    state=FeatureState(feature='spread',min_volume=0)
    state.active=[True,True]
    assert state.target(1,99,0,99,103)==100
    assert state.target(-1,103,0,99,103)==102
    state.response=2
    assert state.target(1,102,0,99,103)==102
    assert state.target(-1,100,0,99,103)==100
    assert state.target(1,0,0,99,103)==0
    delayed=FeatureState(feature='spread',window_us=10000,enter=2.5,exit=2,min_volume=0,delay_us=2000000)
    for t in [0,10000,500000,1000000,1500000,2000000]:
        assert delayed.step(t,99,103,10,10,10,10,0,0)==[False,False]
    assert delayed.step(2010000,99,103,10,10,10,10,0,0)==[True,True]
    plan=json.loads((HERE/'plan.json').read_text())
    seen=[]
    for family in plan['families']:
        for variant in family['variants']:
            params=variant['params']
            assert params['WINDOW_US']>0 and params['ENTER']>params['EXIT']
            strategy=load_strategy_from_file(HERE/'strategy.py',parameters=params)
            assert strategy.pattern.feature==family['feature']
            seen.append(variant['candidate'])
    assert len(seen)==len(set(seen))==90
    # The embedded implementation is the checked helper, rather than a separately maintained port.
    helper=(HERE/'feature_state.py').read_text().split('class FeatureState:',1)[1]
    assert 'class FeatureState:'+helper in (HERE/'strategy.py').read_text()
    s=load_strategy_from_file(HERE/'strategy.py')
    s.pattern.active=[True,False]
    sent=[]
    s.send_order=lambda request: sent.append(request) or str(len(sent))
    s.inv=30
    s._side(-1,103)
    assert sent[0].quantity==30
    s.pattern.response=0; s.orders={}; sent.clear()
    s._side(-1,103)
    assert sent[0].quantity==80
    s.pattern.response=2; s.inv=-30; sent.clear()
    s.orders={'old':[-1,103,100,1,0]}
    s.cancel_order=lambda oid: None
    s._side(-1,103)
    assert not sent and s.orders['old'][3]==2


def parity(pack):
    pack,manifest=verified(pack,'tape-features')
    reference=Lifecycle([r for r in load_rules(RULES) if r['name'] in ('buy-pressure','sell-pressure')],manifest['max_gap_us'])
    online=FeatureState()
    counts={'events':0,'entries':0,'transitions':0}
    for row in numeric_rows(pack):
        reference.step(row)
        bid,ask=(row['bid'],row['ask']) if row['valid_book'] else (0,0)
        online.step(row['timestamp_us'],bid,ask,row['bid_q'],row['ask_q'],row['bid_visible'],row['ask_visible'],row['trade_lots'],row['signed_trade_lots'])
        expected=[(0 if r['pattern']=='buy-pressure' else 1,r['state']=='active',r['reason']) for r in reference.transitions]
        assert online.changes==expected,(row['event_index'],online.changes,expected)
        assert online.active==[name in reference.active for name in ('buy-pressure','sell-pressure')]
        counts['events']+=1; counts['transitions']+=len(expected)
        counts['entries']+=sum(active for _,active,_ in expected)
        reference.transitions.clear(); reference.episodes.clear()
    return dict(counts,feature_manifest_sha256=sha256(pack/'manifest.json'))


if __name__=='__main__':
    check()
    print(json.dumps(parity(sys.argv[1]) if len(sys.argv)>1 else {'fixtures':'passed','constructors':90},indent=2))
