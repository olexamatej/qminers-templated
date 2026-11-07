"""Prefix-only trade-confirmed reload screen, no simulation or economics."""
from pathlib import Path
import ast
import hashlib
import json
import math
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = Path('/home/dev/.t3/worktrees/qminers-templated/t3-b6d3a241/logs/toxval/market.npy')
PREFIX = Path('/tmp/ifj-insert-information-diagnostic/prefix.npz')

class Reload:
    def __init__(self):
        self.price = self.q = self.ts = self.debt = self.refill = 0
    def update(self, ts, price, q, traded):
        if price != self.price:
            self.price, self.q, self.ts = price, q, ts
            self.debt = self.refill = 0
            return 0.
        decay = math.exp(-(ts-self.ts)/500000.)
        self.debt *= decay
        self.refill *= decay
        added = max(0., q-self.q+traded)
        matched = min(added, self.debt)
        self.refill += matched
        self.debt = self.debt-matched+traded
        self.q, self.ts = q, ts
        return math.log1p(self.refill/(q+1))

def tests():
    a, b = Reload(), Reload()
    a.update(1,100,100,0); b.update(1,100,100,0)
    assert a.update(2,100,50,50) == 0
    assert a.update(3,100,100,0) > 0
    assert b.update(3,100,100,0) == 0
    assert a.update(4,101,100,0) == 0
    c = Reload(); c.update(1,100,100,0)
    assert c.update(2,100,90,0) == 0
    assert c.update(3,100,100,0) == 0
    return {'passed':5,'checks':['trade alone not refill','matched replenishment positive','same queue fresh zero','price reset','cancellation and reinsertion not trade-confirmed']}

def main():
    test_result=tests()
    z=np.load(PREFIX); rec=z['rec']; mids=z['mids']
    rec=rec[rec[:,0]+500000 < 1350000000]
    raw=np.load(CACHE,mmap_mode='r')
    end=np.searchsorted(raw[:,0],1350000000)
    rows=raw[:end]
    feature=np.zeros(len(rec)); bid,ask=Reload(),Reload(); j=0
    aligned=0
    for r in rows:
        ts,b,a,bq,aq=r[:5]
        # Single-price executions only: avoid crediting all sweep volume at touch.
        buy=r[9] if r[11]==r[12]==a else 0
        sell=r[10] if r[13]==r[14]==b else 0
        value=bid.update(ts,b,bq,sell)-ask.update(ts,a,aq,buy)
        while j<len(rec) and rec[j,0]<=ts:
            assert rec[j,0]==ts, 'Recorder/cache timestamps differ'
            assert rec[j,1]==(a+b)/2 and rec[j,3]==bq and rec[j,4]==aq, 'Recorder/cache book mismatch'
            feature[j]=value; j+=1; aligned+=1
    assert j==len(rec)
    tree=ast.parse((ROOT/'research/ifj_niche_wave_20261107/baseline_181377.py').read_text())
    vals={}
    for node in ast.walk(tree):
        if isinstance(node,ast.Assign):
            for t in node.targets:
                if isinstance(t,ast.Name) and t.id in ('COEF','INTERCEPT','PRED_CLIP'):
                    vals[t.id]=ast.literal_eval(node.value)
    pred=np.clip(rec[:,5:]@vals['COEF']+vals['INTERCEPT'],-vals['PRED_CLIP'],vals['PRED_CLIP'])
    endpoint=np.searchsorted(mids[:,0],rec[:,0]+500000,side='right')-1
    y=mids[endpoint,1]-rec[:,1]; residual=y-pred
    qi=(rec[:,3]-rec[:,4])/(rec[:,3]+rec[:,4])
    keys=list(zip(np.floor(qi/.2).astype(int),rec[:,2].astype(int),np.floor(pred/.5).astype(int)))
    train=rec[:,0]<674500000
    buckets={}
    for i,k in enumerate(keys):
        if train[i]: buckets.setdefault(k,[]).append(i)
    stats={k:(float(feature[v].mean()),float(residual[v].mean())) for k,v in buckets.items() if len(v)>=20}
    valid=np.array([k in stats for k in keys]); h=feature.copy(); e=residual.copy()
    for i,k in enumerate(keys):
        if k in stats: h[i]-=stats[k][0]; e[i]-=stats[k][1]
    fit=train&valid
    beta=float(h[fit]@e[fit]/max(h[fit]@h[fit],1e-12))
    ev=(rec[:,0]>=675000000)&valid
    def score(mask):
        before=float(e[mask]@e[mask]); after=float((e[mask]-beta*h[mask])@(e[mask]-beta*h[mask]))
        return dict(n=int(mask.sum()),sse_before=before,sse_after=after,gain_fraction=(before-after)/before if before else 0)
    result=dict(tests=test_result,aligned=aligned,cache_prefix_rows=int(end),coefficient=beta,
      nonzero_fraction=float(np.mean(feature!=0)),fit=score(fit),evaluation=score(ev),blocks=[])
    for lo,hi in zip(np.linspace(675000000,1349500000,5)[:-1],np.linspace(675000000,1349500000,5)[1:]):
        result['blocks'].append(score(ev&(rec[:,0]>=lo)&(rec[:,0]<hi)))
    result['gate_pass']=bool(result['evaluation']['n']>=500 and beta>0 and result['evaluation']['gain_fraction']>=.005 and sum(x['gain_fraction']>0 for x in result['blocks'])>=3 and result['nonzero_fraction']>=.01)
    result['source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result['prefix_sha256']=hashlib.sha256(PREFIX.read_bytes()).hexdigest()
    result['limits']=['same-prefix IFJ weights: diagnostic only','market-only cache: no policy feedback evaluation','strict single-price trade filter drops sweeps','no PnL proxy claim']
    (HERE/'evidence/screen.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
