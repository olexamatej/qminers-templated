import numpy as np
d = np.load('r2_l1.npz'); tt=d['tt']; tp=d['tp']; tq=d['tq']; ts=d['ts']; t=d['t']; b=d['bid'].astype(float); a=d['ask'].astype(float)
print('total traded volume', tq.sum(), 'prints', len(tq), 'buy-aggr', tq[ts>0].sum(), 'sell-aggr', tq[ts<0].sum())
# markout of maker side: for each print, maker earns (price - mid_future)*side_maker
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(len(arr)),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2
for h in (0.0, 0.1, 1.0, 5.0, 30.0):
    k=np.clip(np.searchsorted(t, tt+h, side='right')-1,0,len(t)-1)
    mk = (tp - mid[k]) * ts   # taker buy at price p: maker sold at p; maker pnl per lot = p - mid_future
    print(f'maker markout h={h:5.1f}s: total {np.sum(mk*tq):12.0f}  per lot {np.sum(mk*tq)/tq.sum():+.3f}')
# volume per 10 min
for blk in range(0,6000,600):
    m=(tt>=blk)&(tt<blk+600)
    print(blk, tq[m].sum())
# IOC size distribution
import collections
print('trade size pct', np.percentile(tq,[50,90,99]))
