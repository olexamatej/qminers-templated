import json, numpy as np
d=json.load(open('/home/lufy/hackathons/qminers/qminers-templated/data/round2_pnl.json'))
M=np.vstack([[p['pnl'] for p in x['pnlSeries']] for x in d]); D=np.diff(M,axis=1)
t=np.array([p['elapsedS'] for p in d[0]['pnlSeries']])
disp=np.std(D[1:20],axis=0)
L=np.load('/home/lufy/hackathons/qminers/r2work/r2_l1.npz'); T=L['t']; b=L['bid'].astype(float); a=L['ask'].astype(float)
for arr in (b,a):
    bad=arr<=0; idx=np.where(~bad,np.arange(len(arr)),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(b+a)/2
edges=t[t<=6000]
rng=[]
for lo,hi in zip(edges[:-1],edges[1:]):
    m=mid[(T>=lo)&(T<hi)]; rng.append(m.max()-m.min() if len(m) else 0)
rng=np.array(rng); n=len(rng)
print('buckets',n,' corr(local mid range, peer dispersion) first 6000s: %.3f'%np.corrcoef(rng,disp[:n])[0,1])
for lag in (-2,-1,1,2):
    x=rng[max(0,-lag):n-max(0,lag)]; y=disp[max(0,lag):n-max(0,-lag)][:len(x)]
    print(' lag',lag,'%.3f'%np.corrcoef(x,y)[0,1])
i=np.argsort(-rng)[:6]; print('largest local ranges end t:',edges[1:][i], rng[i])
print('delfini dPnL in those buckets:',D[0,i].round(), ' peer disp:',disp[i].round())
