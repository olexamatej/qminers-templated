"""Event-level screen of jump-onset triggers. Value of an IOC in the signal direction executed 5 ms later at the
stale touch (touch volume only), marked at mid +1 s, minus a 1.5 tick/lot exit cost; train [0,3600) vs late [3600,6000)."""
import numpy as np
v=np.load('r2_vis.npz'); t=v['t']; evt=v['evt']; es=v['eside']; ep=v['eprice'].astype(float); evol=v['evol']; etouch=v['etouch']
b=v['bid'].astype(float); a=v['ask'].astype(float); db=v['db'].astype(float); da=v['da'].astype(float)
l1=np.load('r2_l1.npz'); bv=l1['bv'].astype(float); av=l1['av'].astype(float)
n=len(t)
for arr in (b,a):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(b+a)/2; pb=np.r_[b[0],b[:-1]]; pa=np.r_[a[0],a[:-1]]; pbv=np.r_[bv[0],bv[:-1]]; pav=np.r_[av[0],av[:-1]]
ke=np.clip(np.searchsorted(t,t+0.005,side='right')-1,0,n-1)
k1=np.clip(np.searchsorted(t,t+1.0,side='right')-1,0,n-1)
ins=(evt==1)
imp=np.where(es>0, ep-pb, pa-ep)            # ticks the insert improves its own side's touch
spre=pa-pb
s=es.astype(float)                          # signal direction = side of the improver
entry=np.where(s>0, a[ke], b[ke]); qty=np.where(s>0, av[ke], bv[ke])
edge=s*(mid[k1]-entry)                      # per lot, before exit cost
stale_d=np.where(s>0, da, db)               # visible depth on the stale side after the event
gap=np.where(s>0, a-ep, ep-b)               # distance from the new quote to the stale touch after the event
tr=t<3600; te=t>=3600
def rep(name, m, cap=900):
    out=[]
    for lab,h in (('train',tr),('late',te)):
        mm=m&h; q=np.minimum(qty[mm],cap)
        net=q*(edge[mm]-1.5)
        out.append(f'{lab}: n {mm.sum():5d} edge/lot {np.mean(edge[mm]) if mm.any() else 0:+6.2f} p(edge>5) {np.mean(edge[mm]>5) if mm.any() else 0:.2f} net {net.sum()/1000:+7.1f}k')
    print(f'{name:52s} | '+' | '.join(out))
rep('all improving inserts', ins&(imp>=1))
for k in (2,3,4):
    rep(f'improve >= {k}', ins&(imp>=k))
    rep(f'improve >= {k} & lands 1 tick from stale touch', ins&(imp>=k)&(gap==1))
for k in (2,3):
    for d in (300,1000):
        rep(f'improve >= {k} & gap 1 & stale depth < {d}', ins&(imp>=k)&(gap==1)&(stale_d<d))
