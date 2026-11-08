import numpy as np, pandas as pd, json
df=pd.read_pickle('/tmp/r2jump/tape.pkl'); f=np.load('/tmp/r2jump/feat.npz')
T=f['T']; bb=f['bb']; ba=f['ba']; bd5=f['bd5']; ad5=f['ad5']
ins=(df.Operation=='Insert').values; side=df.Side.values; P=np.nan_to_num(df.Price.values); OID=df.OrderId.values
ioc=(df.Lifespan=='F').values
# IDs strictly +1 per insert?
ids=OID[ins]; print('insert ids consecutive:', np.all(np.diff(ids)==1))
i=np.where(ins)[0]; i=i[i>0]
isb=side[i]=='B'; own=np.where(isb,bb[i-1],ba[i-1]); dist=np.where(isb,own-P[i],P[i]-own)
far=i[(own>0)&(dist>=20)]
J=json.load(open('/tmp/r2jump/snipe_J15.json'))
insrows=np.where(ins)[0]
print(f"{'jump':>9} {'dir':>3} {'move1s':>6} | {'far ins':>8} {'side':>4} {'dist':>4} | next-insert detect | lots/value at detect+5ms | thin side @detect | oracle best")
for j in J:
    s='A' if j['up'] else 'B'
    m=[k for k in far if j['t0']-0.3<=T[k]<=j['te'] and side[k]==s]
    rows=j['rows']; best=max(rows,key=lambda r:r[2])
    if not m:
        print(f"{j['t0']:9.3f} {'UP' if j['up'] else 'DN':>3} {j['settle']-j['m0']:+6.1f} | none"+' '*60+f"| {best[2]/1e3:6.1f}k"); continue
    k=m[0]
    nxt=insrows[insrows>k][0]   # next insert reveals the ID gap (approx: assumes it's visible)
    def val_at(tt):
        c=[r for r in rows if r[0]>=tt-1e-9]
        return c[0] if c else None
    r=val_at(T[nxt])
    thin = 'ask' if ad5[nxt]<bd5[nxt] else 'bid'
    ok = (thin=='ask')==j['up']
    print(f"{j['t0']:9.3f} {'UP' if j['up'] else 'DN':>3} {j['settle']-j['m0']:+6.1f} | {(T[k]-j['t0'])*1e3:+7.1f}ms {side[k]:>4} {dist[list(i).index(k)] if False else '':>4} | {(T[nxt]-j['t0'])*1e3:+7.1f}ms | {r[1] if r else 0:4d} / {r[2]/1e3 if r else 0:6.1f}k | {thin}{' OK' if ok else ' WRONG'} ({bd5[nxt]}/{ad5[nxt]}) | {best[2]/1e3:6.1f}k")
