import numpy as np
f=np.load('/tmp/r2jump/feat.npz'); T=f['T']; bb=f['bb'].astype(float); ba=f['ba'].astype(float); bd5=f['bd5']; ad5=f['ad5']
ok=(bb>0)&(ba>0)
b=bb.copy(); a=ba.copy()
for arr in (b,a):
    bad=arr<=0; idx=np.where(~bad,np.arange(len(arr)),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(b+a)/2
ex=np.searchsorted(T,T+0.005)  # exec row (state just before it ~ use previous)
ex=np.clip(ex-1,0,len(T)-1)
def fwd(i,h): return mid[np.clip(np.searchsorted(T,T[i]+h,side='right')-1,0,len(T)-1)]
print(f"{'D':>4} {'M':>4} {'trig':>5} {'hit>=15t':>8} | mean signed move from exec touch (ticks)  0.2s   0.5s   1s  | cost(spread at exec) ")
for D in (25,50,100):
    for M in (200,500,1000):
        up=ok&(ad5<=D)&(bd5>=M); dn=ok&(bd5<=D)&(ad5>=M)
        trig=[];last={1:-9,-1:-9}
        for i in np.where(up|dn)[0]:
            s=1 if up[i] else -1
            if T[i]-last[s]<1.0: continue
            last[s]=T[i]; trig.append((i,s))
        if not trig: continue
        I=np.array([x[0] for x in trig]); S=np.array([x[1] for x in trig]); E=ex[I]
        entry=np.where(S>0,a[E],b[E])  # take the touch at exec time
        res=[]
        for h in (0.2,0.5,1.0):
            res.append(np.mean(S*(fwd(E,h)-entry)))
        big=np.mean(np.abs(fwd(E,0.5)-mid[E])>=15)
        print(f"{D:4d} {M:4d} {len(I):5d} {big*100:7.1f}% | {res[0]:+6.2f} {res[1]:+6.2f} {res[2]:+6.2f} | {np.mean(a[E]-b[E]):5.2f}")
