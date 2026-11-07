import numpy as np, pandas as pd
F='../qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
df = pd.read_csv(F)
d = np.load('r2_l1.npz'); t=d['t']; b=d['bid'].astype(float); a=d['ask'].astype(float); bv=d['bv'].astype(float); av=d['av'].astype(float)
bvalid = b>0; avalid = a>0
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(len(arr)),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2
n=len(t)
def fwd(arr, dt):
    k=np.searchsorted(t, t+dt); k=np.clip(k,0,n-1); return arr[k]
m03=fwd(mid,0.3); m1=fwd(mid,1.0)
# value of buying at current ask (executed ~5ms later; approximate with ask at +5ms)
a5=fwd(af,0.005); b5=fwd(bf,0.005)
up_edge = m03 - af      # buy at stale ask now
dn_edge = bf - m03
# rolling max of touch queue at same price over last 20ms
W=0.02
k0=np.searchsorted(t, t-W)
op = df.Operation.values; side=df.Side.values
# prev L1
pb=np.r_[bf[0],bf[:-1]]; pa=np.r_[af[0],af[:-1]]; pbv=np.r_[bv[0],bv[:-1]]; pav=np.r_[av[0],av[:-1]]
iscx = op=='Cancel'
# ask depletion: ask unchanged price, size dropped by cancel
ask_cx_drop = iscx & (af==pa) & (av<pav)
bid_cx_drop = iscx & (bf==pb) & (bv<pbv)
ask_gone_cx = iscx & (af>pa)   # touch level vanished by cancel
bid_gone_cx = iscx & (bf<pb)
# max ask queue in last 20 ms at current ask price: approximate using rolling max over window of av where af==af[i]
# Simplify: use av 20ms ago if same price
ago = np.clip(k0,0,n-1)
av_ago = np.where(af[ago]==af, av[ago], np.nan); bv_ago=np.where(bf[ago]==bf, bv[ago], np.nan)
spread = af-bf
res = pd.DataFrame(dict(t=t, spread=spread, av=av, bv=bv, pav=pav, pbv=pbv, av_ago=av_ago, bv_ago=bv_ago, up=up_edge, dn=dn_edge,
   ask_cx_drop=ask_cx_drop, bid_cx_drop=bid_cx_drop, ask_gone=ask_gone_cx, bid_gone=bid_gone_cx, mid=mid))
res.to_pickle('feat.pkl')
print('base: P(up_edge>=5)=', (up_edge>=5).mean(), ' mean up_edge', up_edge.mean())
def rep(name, mask, e):
    x = e[mask]
    print(f'{name:60s} n={mask.sum():7d} mean={np.nanmean(x):+.3f} p(>=5)={np.mean(x>=5):.4f} p(>=20)={np.mean(x>=20):.4f} sum_pos20={np.nansum(np.where(x>=20,x,0)):.0f}')
rep('ask cancel drop (any)', ask_cx_drop, up_edge)
for frac in (0.5, 0.3, 0.1):
    for minq in (20, 100):
        mk = ask_cx_drop & (av <= frac*pav) & (pav>=minq)
        rep(f'ask cancel drop to <= {frac} of prev, prev>={minq}', mk, up_edge)
        mk = bid_cx_drop & (bv <= frac*pbv) & (pbv>=minq)
        rep(f'BID cancel drop to <= {frac} of prev, prev>={minq}', mk, dn_edge)
rep('ask level gone via cancel', ask_gone_cx, up_edge)
rep('bid level gone via cancel', bid_gone_cx, dn_edge)
