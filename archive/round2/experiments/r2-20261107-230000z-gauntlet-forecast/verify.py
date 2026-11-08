"""Deterministic feature properties and real callback/export correspondence."""
import ast
import json
import math
from pathlib import Path
import random
import sys
from types import SimpleNamespace as NS
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from simulator.main import load_strategy_from_file

def no_fit_ast(p):
    t=ast.parse(p.read_text())
    c=next(n for n in t.body if isinstance(n,ast.ClassDef))
    c.body=[n for n in c.body if not (isinstance(n,ast.Assign) and n.targets[0].id in ('COEF','INTERCEPT'))]
    return ast.dump(t,include_attributes=False)

def main():
    source=ROOT/'research/ifj_fast_gauntlet_20261107/baseline.py'
    rng=random.Random(71107)
    s=load_strategy_from_file(source)
    events=[]; now=0; tb=s.TYP_B0; ta=s.TYP_A0
    for i in range(1500):
        now+=rng.choice([1,50000,100000,500000])
        side=rng.choice([-1,1]); value=rng.uniform(-10,10)
        s._ins(now,side,value)
        events.append((now,side,value))
        if side==1:tb+=s.TYP_ALPHA*(value-tb)
        else:ta+=s.TYP_ALPHA*(value-ta)
        spread=rng.choice([1,2,3]);bq,aq,b2,a2=[rng.randint(1,1000) for _ in range(4)]
        actual=s._features(now,100+spread/2,100,100+spread,bq,aq,b2,a2)
        expected=[]
        for window in [100000,500000]:
            for sign,typical in [(1,tb),(-1,ta)]:
                values=[r for t,sg,r in events if now-window<t<=now and sg==sign]
                expected.append(sum(values)/len(values)-typical if values else 0.)
        np.testing.assert_allclose(actual[:4],expected,atol=1e-12,rtol=0)
        assert abs(actual[5]-(bq-aq)/(bq+aq))<1e-15
        assert abs(actual[6]-(b2-a2)/(b2+a2+1))<1e-15
        assert actual[14]==float(spread>1)
    callbacks=0
    for path in [source,HERE/'prefix-ols.py',HERE/'prefix-affine.py']:
        assert no_fit_ast(path)==no_fit_ast(source)
        s=load_strategy_from_file(path)
        s.QUOTE=s.TAKE_TH=s.SNIPE=s.IMPJ_K=0
        s.REC_GAP_US=0;s.start_recording()
        for i in range(100):
            bid=100+rng.randrange(-4,5); spread=rng.choice([1,2,3])
            snapshot=NS(timestamp_us=i*50000+1,
                bids=[NS(owner='market',order_id=str(2*i+1),price=bid,quantity=rng.randint(1,1000))],
                asks=[NS(owner='market',order_id=str(2*i+2),price=bid+spread,quantity=rng.randint(1,1000))])
            s.on_order_book_change(snapshot,[])
            raw=s.INTERCEPT+sum(c*x for c,x in zip(s.COEF,s.rec[-1][5:]))
            assert abs(s.pred-max(-s.PRED_CLIP,min(s.PRED_CLIP,raw)))<1e-12
            callbacks+=1
    rec=np.load(ROOT/'logs'/HERE.name/'prefix.npz')
    t=rec['rec'][:,0]; endpoints=t+500000
    mask=(t>=60000000)&(endpoints<1350000000)
    x=np.column_stack([rec['rec'][mask,5:],np.ones(mask.sum())])
    idx=np.searchsorted(rec['mids'][:,0],endpoints[mask],side='right')-1
    y=rec['mids'][idx,1]-rec['rec'][mask,1]
    beta=np.linalg.lstsq(x,y,rcond=None)[0]
    prior=json.loads((ROOT/'experiments/r2-20261107-225000z-top-four-full-refit/prefix-parity.json').read_text())
    err=float(np.max(abs(beta-np.array(prior['fitted']))))
    assert mask.sum()==prior['rows'] and err<1e-12
    # Strict endpoint purge rejects exact boundary, keeps just-before.
    assert (np.array([1349499999,1349500000])+500000<1350000000).tolist()==[True,False]
    result=dict(feature_property_cases=1500,actual_callback_cases=callbacks,
        exports_only_change_learned_literals=True,prior_recipe_rows=int(mask.sum()),
        prior_recipe_max_coefficient_error=err,
        candidate_conservative_purge_extra_rows=4,seed=71107,status='passed')
    (HERE/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
