import numpy as np
v=np.load('r2_vis.npz'); t=v['t']; db=v['db'].astype(float); da=v['da'].astype(float); b=v['bid'].astype(float); a=v['ask'].astype(float)
n=len(t)
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2
G=np.arange(60,5995,0.05); gi=np.searchsorted(t,G,side='right')-1
DA=da[gi]; DB=db[gi]; M=mid[gi]; A=af[gi]; B=bf[gi]
ke=np.clip(np.searchsorted(t,G+0.005,side='right')-1,0,n-1)
for H in (0.5,2.0,10.0):
    j=np.clip(np.searchsorted(t,G+H,side='right')-1,0,n-1); y=mid[j]-M
    buy_edge = mid[j]-af[ke]   # buy at ask after latency, mark at mid
    sell_edge = bf[ke]-mid[j]
    print(f'=== H={H}')
    for D in (30,100,200,400,800):
        for nm,m,e in (('ask thin (<D)',DA<D,buy_edge),('bid thin (<D)',DB<D,sell_edge)):
            for half,hm in (('train',G<3600),('late',G>=3600)):
                mm=m&hm
                print(f'  D={D:4d} {nm:14s} {half:5s} frac {mm.mean():.4f} mean move toward thin side {np.mean(np.where(nm.startswith("ask"),1,-1)*y[mm]):+6.2f} take-edge {e[mm].mean():+6.2f}  p(|y|>10) {np.mean(np.abs(y[mm])>10):.3f}')
    print('  base p(|y|>10)', np.mean(np.abs(y)>10))
