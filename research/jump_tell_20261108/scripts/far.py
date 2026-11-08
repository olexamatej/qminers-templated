import numpy as np, pandas as pd, json
df=pd.read_pickle('/tmp/r2jump/tape.pkl'); f=np.load('/tmp/r2jump/feat.npz')
T=f['T']; bb=f['bb']; ba=f['ba']
ins=(df.Operation=='Insert').values; side=df.Side.values; P=np.nan_to_num(df.Price.values)
i=np.where(ins)[0]; i=i[i>0]
pbb=bb[i-1]; pba=ba[i-1]  # book before the insert
isb=side[i]=='B'
own=np.where(isb,pbb,pba)
dist=np.where(isb, own-P[i], P[i]-own)          # >0 = behind own best
valid=own>0
far=valid&(dist>=20)                             # invisible when it lands (unless it becomes best)
# 'jump-direction' far insert: ask far ABOVE ask (new higher fair) or bid far BELOW bid
fi=i[far]; fs=np.where(isb[far],-1,1)            # +1 means suggests up
dur=T[-1]-T[0]
print(f'invisible (>=20 ticks behind own best) inserts: {far.sum()} = {far.sum()/dur*60:.1f}/min; >=40 ticks: {(valid&(dist>=40)).sum()}')
J=json.load(open('/tmp/r2jump/snipe_J15.json'))
for thr in (20,30,40):
    sel=valid&(dist>=thr); fi=i[sel]; fs=np.where(isb[sel],-1,1)
    # precision: fraction of far inserts followed within 150ms by a >=15 tick jump in suggested direction
    hit=0; covered=0
    jt=np.array([j['t0'] for j in J]); jd=np.array([1 if j['up'] else -1 for j in J]); jte=np.array([j['te'] for j in J])
    for k,s in zip(fi,fs):
        m=(jte>=T[k])&(jte-T[k]<=0.15)&(jd==s)
        hit+=m.any()
    for j in J:
        s=1 if j['up'] else -1
        m=(T[fi]>=j['t0']-0.3)&(T[fi]<=j['te'])&(fs==s)
        if m.any(): covered+=1
    print(f'dist>={thr}: n={len(fi):6d} ({len(fi)/dur*60:6.1f}/min) | far inserts followed by same-dir >=15t jump within 150ms: {hit} ({hit/len(fi)*100:.2f}%) | jumps with a same-dir far insert before visible: {covered}/{len(J)}')
