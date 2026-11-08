import json, numpy as np
d=json.load(open('/home/lufy/hackathons/qminers/qminers-templated/data/round2_pnl.json'))
names=[x['teamName'] for x in d]
M=np.vstack([[p['pnl'] for p in x['pnlSeries']] for x in d]); D=np.diff(M,axis=1)
t=np.array([p['elapsedS'] for p in d[0]['pnlSeries']])[1:]
ex=D[0]-np.median(D[1:20],axis=0)
o=np.argsort(-ex)
for k in (0,10,20,50):
    mask=np.ones(D.shape[1],bool); mask[o[:k]]=False
    print(f'excluding top {k:2d} excess buckets: delfini {D[0,mask].sum()/1e3:7.0f}k  #2 {D[1,mask].sum()/1e3:7.0f}k  us {D[5,mask].sum()/1e3:7.0f}k  peer-median {np.median(D[1:20],axis=0)[mask].sum()/1e3:7.0f}k')
# "jump" buckets = where the field's cross-sectional dispersion is extreme
disp=np.std(D[1:20],axis=0)
J=np.argsort(-disp)[:15]
print('\nbuckets with largest peer dispersion (proxy for jumps): ratio delfini / median |peer move|')
for i in sorted(J):
    r=D[0,i]/max(np.median(np.abs(D[1:20,i])),1)
    print(f't={t[i]:6.0f} disp {disp[i]:7.0f} delfini {D[0,i]:8.0f} peer med {np.median(D[1:20,i]):7.0f} |peer| med {np.median(np.abs(D[1:20,i])):6.0f} ratio {r:5.1f}')
# delfini volatility outside jumps vs peers
q=np.ones(D.shape[1],bool); q[o[:50]]=False
print('\nstd of 25s pnl changes (non-top50): delfini %.0f  #2 %.0f  us %.0f'%(D[0,q].std(),D[1,q].std(),D[5,q].std()))
print('negative 25s buckets: delfini %d  #2 %d  us %d  of %d'%((D[0]<0).sum(),(D[1]<0).sum(),(D[5]<0).sum(),D.shape[1]))
print('worst 25s buckets: delfini %.0f  #2 %.0f  us %.0f'%(D[0].min(),D[1].min(),D[5].min()))
