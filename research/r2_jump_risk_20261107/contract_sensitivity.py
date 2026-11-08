"""Check diagnostic all-callback flow against the unchanged HB25 valid-callback flow."""
import hashlib
import json
from pathlib import Path
import numpy as np
from diagnose import END,PREFIX,FOLDS

root=Path('experiments/evidence/r2-jump-risk')
x=np.load('logs/r2_jump_risk/market_train.npz')['rows']
t=x[:,0].astype(np.int64); mid=x[:,1]; valid=np.isfinite(mid)
source=Path('/home/dev/.t3/worktrees/qminers-templated/t3-b6d3a241/logs/toxval/market.npy')
d=np.load(source,mmap_mode='r'); ts=d[:,0]
cf=np.cumsum(d[:,9]-d[:,10]); q=np.searchsorted(ts,ts-100_000,side='right')-1
flow=cf-np.where(q>=0,cf[np.maximum(q,0)],0)
ix=np.searchsorted(t,ts)
assert np.array_equal(t[ix],ts)
fullflow=np.zeros(len(t)); fullflow[ix]=flow
alarm=(np.abs(fullflow)>=507)&valid


def warn(onset,direction):
    lo=np.searchsorted(t,onset-100_000,side='left')
    hi=np.searchsorted(t,onset-5000,side='right')
    return bool(np.any(alarm[lo:hi]&(np.sign(fullflow[lo:hi])==direction)))


first=json.loads((root/'market-diagnostic/diagnostic.json').read_text())
changes=np.flatnonzero(valid[1:]&valid[:-1]&(np.diff(mid)!=0))+1
onsets=[]
for a in first['episode_start_seconds']:
    anchor=np.searchsorted(t,round(a*1e6),side='right')-1
    endpoint=np.searchsorted(t,round(a*1e6)+100_000,side='right')-1
    p=np.searchsorted(changes,anchor+1)
    if p<len(changes) and t[changes[p]]<=round(a*1e6)+100_000:
        onsets.append((t[changes[p]],np.sign(mid[endpoint]-mid[anchor])))
result={'input_cache':str(source),'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'contract':'HB25 valid callbacks, rolling (t-100ms,t], fixed alarm >=507',
        'broad_onset_count':len(onsets),'timely':sum(warn(o,s) for o,s in onsets),
        'same100ms_shifted_controls':[],'adverse_fill_lots':0,'covered_adverse_fill_lots':0}
for shift in [2_000_000,5_000_000,10_000_000]:
    controls=[(o+shift,s) for o,s in onsets if o+shift+100_000<END]
    result['same100ms_shifted_controls'].append({'shift_us':shift,'n':len(controls),'warnings':sum(warn(o,s) for o,s in controls)})
for fold in range(1,6):
    fills=np.loadtxt(f'/home/dev/.t3/r2-refit-logs-20261107/tsl0-f{fold}/fills.csv',delimiter=',',skiprows=1,ndmin=2)
    ft,sign,price,qty,kind,inv,pred,b,a=fills.T
    before=np.searchsorted(t,ft,side='left')-1
    later=np.searchsorted(t,ft+100_000,side='right')-1
    safe=np.searchsorted(t,ft-5000,side='right')-1
    eligible=(before>=0)&(safe>=0)&(later<len(t))&(ft+100_000<FOLDS[fold])&(kind<8)
    eligible &= valid[np.maximum(before,0)]&valid[np.maximum(safe,0)]&valid[np.minimum(later,len(t)-1)]
    loss=eligible&(-sign*(mid[later]-mid[before])>=2)
    warning=alarm[safe]&(np.sign(fullflow[safe])==-sign)
    result['adverse_fill_lots']+=int(qty[loss].sum())
    result['covered_adverse_fill_lots']+=int(qty[loss&warning].sum())
grid=np.arange(PREFIX,END-100_000,5000)
a=np.searchsorted(t,grid,side='right')-1
b=np.searchsorted(t,grid+100_000,side='right')-1
active=alarm[a]&valid[b]
jump=np.abs(mid[b]-mid[a])>=2
correct=np.sign(mid[b]-mid[a])==np.sign(fullflow[a])
result['duty']=float(active.sum()/np.sum(valid[a]&valid[b]))
result['correct_jump_precision']=float(np.sum(active&jump&correct)/active.sum())
result['unsigned_jump_precision']=float(np.sum(active&jump)/active.sum())
delta=np.r_[0,np.diff(mid)]
pair=np.r_[False,valid[1:]&valid[:-1]]
atomic=np.flatnonzero(pair&(np.abs(delta)>=2)&(t>=PREFIX))
groups=np.split(atomic,np.flatnonzero(np.diff(t[atomic])>1_000_000)+1)
atomic_onsets=[g[0] for g in groups if len(g)]
counts={'n':len(atomic_onsets),'timely':0,'latency_only':0,'same_event_only':0,'none':0,
        'timely_without_previous100ms_move':0}
for j in atomic_onsets:
    direction=np.sign(delta[j])
    lo=np.searchsorted(t,t[j]-100_000,side='left')
    hi=np.searchsorted(t,t[j]-5000,side='right')
    candidates=np.arange(lo,min(hi,j))
    good=alarm[candidates]&(np.sign(fullflow[candidates])==direction)
    late=np.arange(max(lo,hi),j)
    if np.any(good):
        counts['timely']+=1
        first=candidates[good][0]
        past=max(np.searchsorted(t,t[first]-100_000,side='right')-1,0)
        counts['timely_without_previous100ms_move']+=int(mid[first]==mid[past])
    elif np.any(alarm[late]&(np.sign(fullflow[late])==direction)):
        counts['latency_only']+=1
    elif alarm[j] and np.sign(fullflow[j])==direction:
        counts['same_event_only']+=1
    else:
        counts['none']+=1
result['atomic_onsets']=counts
(root/'hb25-flow-sensitivity.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
