"""Atomic mid jumps: separate pre-5ms, latency-window and same-event warnings."""
import json
from pathlib import Path
import numpy as np
from diagnose import END, PREFIX, FOLDS, features

rows=np.load('logs/r2_jump_risk/market_train.npz')['rows']
t=rows[:,0].astype(np.int64)
m=rows[:,1]
flow=features(rows)['flow']
valid=np.isfinite(m)
dm=np.r_[0,np.diff(m)]
validpair=np.r_[False,valid[1:]&valid[:-1]]
atomic=np.flatnonzero(validpair & (np.abs(dm)>=2) & (t>=PREFIX))
# Each episode begins with its first >=2tick atomic move, rather than first tiny tick.
groups=np.split(atomic,np.flatnonzero(np.diff(t[atomic])>1_000_000)+1)
groups=[g for g in groups if len(g)]
onsets=np.array([g[0] for g in groups])


def classify(indices):
    stats={'n':len(indices),'timely100ms':0,'latency_only':0,'same_event_only':0,'none':0,
           'last_cancelable_active':0,'same_event_active':0,'preceding100ms_already_moved':0,
           'timely_by_fold':[0]*5,'n_by_fold':[0]*5,'leads_us':[]}
    for j in indices:
        direction=np.sign(dm[j])
        lo=np.searchsorted(t,t[j]-100_000,side='left')
        hi=np.searchsorted(t,t[j]-5000,side='right')
        eligible=np.arange(lo,min(hi,j))
        matches=(np.abs(flow[eligible])>=507)&(np.sign(flow[eligible])==direction)
        late=np.arange(max(lo,hi),j)
        lm=(np.abs(flow[late])>=507)&(np.sign(flow[late])==direction)
        same=bool(abs(flow[j])>=507 and np.sign(flow[j])==direction)
        previous=hi-1
        atlast=bool(previous>=0 and abs(flow[previous])>=507 and np.sign(flow[previous])==direction)
        fold=min(np.searchsorted(FOLDS,t[j],side='right')-1,4)
        stats['n_by_fold'][fold]+=1
        stats['last_cancelable_active']+=atlast
        stats['same_event_active']+=same
        if np.any(matches):
            stats['timely100ms']+=1
            stats['timely_by_fold'][fold]+=1
            first=eligible[matches][0]
            stats['leads_us'].append(int(t[j]-t[first]))
            earlier=max(np.searchsorted(t,t[first]-100_000,side='right')-1,0)
            stats['preceding100ms_already_moved']+=int(m[first]!=m[earlier])
        elif np.any(lm):
            stats['latency_only']+=1
        elif same:
            stats['same_event_only']+=1
        else:
            stats['none']+=1
    if stats['leads_us']:
        stats['lead_quantiles_us']=np.quantile(stats.pop('leads_us'),[0,.5,1]).tolist()
    return stats


result={'label':'one-event |delta market-only mid|>=2 ticks, threshold from prefix q99 100ms return',
        'atomic_events':classify(atomic),'clustered_onsets':classify(onsets),
        'empty_side_censor':'atomic jumps require adjacent valid callbacks; no bridging empty sides',
        'warning':'descriptive diagnostic; no zero-latency economic replay or oracle withdrawal'}

# Actual strategy replay same-event adverse mid change, using after-callback book in its own matching.
actual=[]
for fold in range(1,6):
    root=Path(f'/home/dev/.t3/r2-refit-logs-20261107/tsl0-f{fold}')
    b=np.loadtxt(root/'book.csv',delimiter=',',skiprows=1,ndmin=2)
    f=np.loadtxt(root/'fills.csv',delimiter=',',skiprows=1,ndmin=2)
    bt=b[:,0]; bm=(b[:,1]+b[:,2])/2
    ft,sign,price,qty,kind,inv,pred,fb,fa=f.T
    k=np.searchsorted(bt,ft,side='left')
    eligible=(k>0)&(k<len(bt))&(kind<8)
    capped=np.minimum(k,len(bt)-1)
    eligible &= bt[capped]==ft
    # Private fill pre-callback b1/a1 are not the after-event snapshot.
    previous=np.maximum(capped-1,0)
    adverse=-sign*(bm[capped]-bm[previous])
    loss=eligible&(adverse>=2)
    safe=np.searchsorted(t,ft-5000,side='right')-1
    alarm=(np.abs(flow[safe])>=507)&(np.sign(flow[safe])==-sign)
    actual.append({'fold':fold,'passive_matches':int((kind<8).sum()),
                   'same_event_adverse2tick_matches':int(loss.sum()),
                   'same_event_adverse2tick_lots':int(qty[loss].sum()),
                   'pre5ms_flow_alarm_lots':int(qty[loss&alarm].sum()),
                   'callback_timestamp_unmatched_passive':int(np.sum((kind<8)&~eligible)),
                   'warning':'flow from no-order tape: causal proxy, not identical shared-book counterfactual'})
result['actual_tsl0_fills_same_event']=actual
out=Path('experiments/evidence/r2-jump-risk/atomic-diagnostic')
out.mkdir(exist_ok=False)
(out/'diagnostic.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
