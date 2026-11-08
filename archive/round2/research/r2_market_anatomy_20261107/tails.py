"""Fixed descriptive tail thresholds, not a predictive trading filter."""
import argparse
import json
from pathlib import Path
import numpy as np
from analyze import END,asof,digest


def analyze(path):
    d=np.load(path,mmap_mode='r');t=d[:,0];valid=(d[:,1]>0)&(d[:,2]>d[:,1]);mid=(d[:,1]+d[:,2])/2
    spread=d[:,2]-d[:,1];w=np.diff(np.r_[t,END]);dm=np.r_[0.,np.diff(mid)]
    transition=valid&np.r_[False,valid[:-1]];rv=float(np.sum(dm[transition]**2));variation=float(np.sum(abs(dm[transition])))
    bands=[]
    for name,m in [('spread1',valid&(spread==1)),('spread2to4',valid&(spread>=2)&(spread<=4)),
        ('spread5plus',valid&(spread>=5)),('touch_min_le10',valid&(np.minimum(d[:,3],d[:,4])<=10))]:
        bands.append(dict(condition=name,seconds=float(w[m].sum()/1e6),fraction_two_sided=float(w[m].sum()/w[valid].sum()),
            lots=int((d[m,11]+d[m,12]).sum())))
    jumps=[]
    for threshold in (1,2,5,10):
        mask=transition&(abs(dm)>=threshold);indices=np.flatnonzero(mask)
        row=dict(abs_jump_at_least_ticks=threshold,n=int(mask.sum()),event_squared_variation_share=float(np.sum(dm[mask]**2)/rv),
            path_variation_share=float(abs(dm[mask]).sum()/variation),with_trade_events=int(np.sum(d[mask,15]>0)),
            mean_spread_after=float(spread[mask].mean()),median_spread_after=float(np.median(spread[mask])))
        for horizon in (5000,100000,1000000):
            j=asof(t,t[indices]+horizon);ok=(t[indices]+horizon<=t[-1])&valid[j]
            recovery=abs(mid[j[ok]]-mid[indices[ok]-1])<abs(dm[indices[ok]])/2
            row[f'recovered_half_at_{horizon}us']=dict(n=int(ok.sum()),fraction=float(recovery.mean()))
        jumps.append(row)
    return dict(bands=bands,jumps=jumps,event_squared_variation=rv,event_absolute_variation=variation,
        mean_touch_orders_bid=float(np.average(d[:,5],weights=w)),mean_touch_orders_ask=float(np.average(d[:,6],weights=w)),
        depth5_to_depth20_ratio=float(np.sum((d[:,7]+d[:,8])*w)/np.sum((d[:,9]+d[:,10])*w)),
        market_sha256=digest(path),source_sha256=digest(__file__),caveat='Recovery is descriptive hindsight. No outlier is deleted from headline prediction results.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--market',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    result=analyze(a.market);Path(a.out).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
