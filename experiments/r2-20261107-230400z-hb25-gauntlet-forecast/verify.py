"""Exact HB-weight provenance, feature parity and actual callback trigger checks."""
import hashlib
import json
from pathlib import Path
import random
import sys
from types import SimpleNamespace as NS
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from simulator.main import load_strategy_from_file
SOURCE=HERE/'source.py'

def main():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da'
    s=load_strategy_from_file(SOURCE)
    parent=load_strategy_from_file(HERE/'hb25-parent-strategy.py')
    fit=json.loads((HERE/'hb25-parent-fit.json').read_text())
    assert list(s.COEF_HB)==fit['coef']==list(parent.COEF)
    assert s.INTERCEPT_HB==fit['intercept']==parent.INTERCEPT
    rng=random.Random(71107); now=0;max_error=0.
    for i in range(3000):
        now+=rng.choice([0,1,100000,300000,1000000,10000000,60000000])
        bid=rng.randint(95,105);ask=bid+rng.randint(1,4)
        bq,aq,b2,a2,nb,na=[rng.randint(1,1000) for _ in range(6)]
        trades=[NS(quantity=rng.randint(1,1000),book_side=rng.choice(['ask','bid']),taker_owner=rng.choice(['market','user'])) for _ in range(rng.randint(0,4))]
        args=(now,bid,ask,bq,aq,b2,a2,nb,na,trades)
        actual=s._hb(*args); expected=parent._features(*args)[0]
        max_error=max(max_error,abs(actual-expected));assert abs(actual-expected)<1e-12
    # Exercise real callback arbitration, mocking only forecasts and final order sink.
    cases=[]
    def case(name,ifj,hb,gated=True,age=0,spread=1,agree=0,on=1,expected=0):
        q=load_strategy_from_file(SOURCE)
        q.QUOTE=q.IMPJ_K=q.SNIPE=0
        q.HB_AGREE=agree;q.HB_ON=on
        q.INTERCEPT=ifj;q.COEF=(0.,)*15
        q._features=lambda *args:(0.,)*15
        q._vol=lambda *args:None
        q.gated=gated;q.hb_last_chg=1000000-age
        q._hb=lambda *args:hb
        actions=[]
        q._take=lambda side,price,now:actions.append((side,price))
        snapshot=NS(timestamp_us=1000000,bids=[NS(owner='market',order_id='1',price=100,quantity=100)],asks=[NS(owner='market',order_id='2',price=100+spread,quantity=100)])
        q.on_order_book_change(snapshot,[])
        assert (actions[0][0] if actions else 0)==expected,(name,actions)
        cases.append(dict(name=name,ifj=ifj,hb=hb,gated=gated,age_us=age,spread=spread,agree=agree,on=on,actions=actions,hb_attempts=q.n_hb))
    case('hb_buy_opposes_weak_ifj',-.1,1.,expected=1)
    case('hb_sell_opposes_weak_ifj',.1,-1.,expected=-1)
    case('ifj_priority_over_strong_opposite_hb',.7,-2.,expected=1)
    case('hb_not_used_outside_gate',0.,2.,gated=False)
    case('hb_not_used_spread2',0.,2.,spread=2)
    case('hb_exact_age_boundary_excluded',0.,2.,age=100000)
    case('hb_just_before_age_boundary',0.,2.,age=99999,expected=1)
    case('hb_exact_threshold_excluded',0.,.8)
    case('hb_disabled',0.,2.,on=0)
    case('agreement_blocks_opposed_signal',-.1,2.,agree=1)
    case('agreement_blocks_zero_ifj',0.,2.,agree=1)
    result=dict(member='Dominik Huml',model='gpt-6-astra',effort='high',source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        hb_weights_exact_parent_fit=True,hb_training_end_us=fit['fold']['training'][0][1],
        hb_last_training_us=fit['last_training_us'],hb_last_label_endpoint_us=fit['last_training_us']+fit['label_end_us'],
        causal_fixed_five_fold_evaluation_blocked=True,feature_parity_cases=3000,max_forecast_error=max_error,
        feature_parity_limits='Direct feature consumers, no 50000-event compaction coverage; parent adapter correspondence checked separately.',
        arbitration_cases=cases,status='passed')
    (HERE/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
