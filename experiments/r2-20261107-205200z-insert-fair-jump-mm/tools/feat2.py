import numpy as np, json
v = np.load('r2_vis.npz'); t=v['t']; db=v['db'].astype(float); da=v['da'].astype(float); evt=v['evt']; es=v['eside']; evis=v['evis']; evol=v['evol']; b=v['bid'].astype(float); a=v['ask'].astype(float)
n=len(t)
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2
k5=np.clip(np.searchsorted(t,t+0.005),0,n-1)
k500=np.clip(np.searchsorted(t,t+0.5),0,n-1)
# execution price after latency: ask at the last event before t+5ms (book state when our order arrives)
ke=np.clip(np.searchsorted(t,t+0.005,side='right')-1,0,n-1)
up = mid[k500]-af[ke]; dn = bf[ke]-mid[k500]
def rollmax(x, W):
    # max over events with t in (t_i - W, t_i]; use sparse table-ish via pandas
    import pandas as pd
    s = pd.Series(x, index=pd.to_datetime(t, unit='s'))
    return s.rolling(f'{int(W*1000)}ms').max().values
def rollsum(x, W):
    import pandas as pd
    s = pd.Series(x.astype(float), index=pd.to_datetime(t, unit='s'))
    return s.rolling(f'{int(W*1000)}ms').sum().values
feats = {}
for W in (0.01, 0.02, 0.05):
    feats[f'da_ratio{int(W*1000)}'] = da/np.maximum(rollmax(da,W),1)
    feats[f'db_ratio{int(W*1000)}'] = db/np.maximum(rollmax(db,W),1)
    feats[f'cxA{int(W*1000)}'] = rollsum((evt==3)&(es==-1)&(evis==1), W)
    feats[f'cxB{int(W*1000)}'] = rollsum((evt==3)&(es==1)&(evis==1), W)
    feats[f'cxvA{int(W*1000)}'] = rollsum(((evt==3)&(es==-1)&(evis==1))*evol, W)
    feats[f'cxvB{int(W*1000)}'] = rollsum(((evt==3)&(es==1)&(evis==1))*evol, W)
    feats[f'iocB{int(W*1000)}'] = rollsum(((evt==2)&(es==1))*evol, W)
    feats[f'iocA{int(W*1000)}'] = rollsum(((evt==2)&(es==-1))*evol, W)
feats['spread']=af-bf; feats['da']=da; feats['db']=db
np.savez_compressed('feat2.npz', up=up, dn=dn, t=t, **feats)
pos = up>=8
print('positives up>=8:', pos.sum(), ' dn>=8:', (dn>=8).sum(), 'of', n)
for k,x in feats.items():
    print(f'{k:12s} pos_up median {np.median(x[pos]):8.2f} p10 {np.percentile(x[pos],10):8.2f} p90 {np.percentile(x[pos],90):8.2f} | all median {np.median(x):8.2f} p10 {np.percentile(x,10):8.2f} p90 {np.percentile(x,90):8.2f}')
