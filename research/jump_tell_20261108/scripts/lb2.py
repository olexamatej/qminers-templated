import json, numpy as np
d=json.load(open('/home/lufy/hackathons/qminers/qminers-templated/data/round2_pnl.json'))
t=np.array([p['elapsedS'] for p in d[0]['pnlSeries']])
for x in d: assert len(x['pnlSeries'])==len(t)
P={x['teamName']:np.array([p['pnl'] for p in x['pnlSeries']]) for x in d}
names=[x['teamName'] for x in d]
D=np.diff(np.vstack([P[n] for n in names]),axis=1)  # teams x intervals
peer=np.median(D[1:20],axis=0)   # ranks 2-20
dl=D[0]; us=D[names.index('Olexa namichej')]
ex=dl-peer
print('total delfini',P['delfini'][-1],' peer-median total',peer.sum(),' excess',ex.sum())
o=np.argsort(-ex)
cum=np.cumsum(ex[o])
for k in (1,3,5,10,20,50):
    print(f'top {k:3d} intervals hold excess {cum[k-1]:10.0f} = {cum[k-1]/ex.sum()*100:5.1f}% of total excess')
print('\nlargest delfini-minus-peer intervals:')
print(f"{'t_end':>7} {'delfini':>9} {'peer med':>9} {'us':>9} {'#2':>9} {'#3':>9} {'peers<0':>7} {'min peer':>9}")
for i in o[:15]:
    print(f"{t[i+1]:7.0f} {dl[i]:9.0f} {peer[i]:9.0f} {us[i]:9.0f} {D[1,i]:9.0f} {D[2,i]:9.0f} {(D[1:20,i]<0).sum():7d} {D[1:20,i].min():9.0f}")
print('\nworst peer-median intervals (where the field staggers):')
for i in np.argsort(peer)[:12]:
    print(f"{t[i+1]:7.0f} delfini {dl[i]:9.0f} peer {peer[i]:9.0f} us {us[i]:9.0f}")
np.save('/tmp/r2jump/ex.npy',ex)
