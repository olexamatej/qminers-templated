"""Stage A screen: base IFJ-like features + one new information family at a time (OLS fit [60,1350-H), OOS eval)."""
import numpy as np, json
z=np.load('featx.npz'); G=z['G']; names=list(z['names']); XB=z['X']
base=['iB0.1','iA0.1','iB0.5','iA0.5','icnt0.1','qi','qis','f0.1','f1.0','dm0.1','dm1.0','dm10.0','half','sp2']
Xbase=XB[:,[names.index(k) for k in base]]
L=np.load('r2_lvl.npz'); t=L['t']; lb=L['lb'].astype(float); la=L['la'].astype(float); bb=L['bid'].astype(float); ba=L['ask'].astype(float); age=L['age']
assert np.allclose(L['G'],G)
v=np.load('r2_vis.npz'); evt=v['evt']; es=v['eside']; evis=v['evis']
l1=np.load('r2_l1.npz'); tt=l1['tt']; tp=l1['tp']; tq=l1['tq'].astype(float); ts=l1['ts'].astype(float)
n=len(t)
bf=bb.copy(); af=ba.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2
gi=np.searchsorted(t,G,side='right')-1
def wsum_ev(x,w,tarr=t):
    c=np.r_[0,np.cumsum(x)]; i1=np.searchsorted(tarr,G,side='right'); i0=np.searchsorted(tarr,G-w,side='right'); return c[i1]-c[i0]
fam={}
# F1 event OFI, levels 1..5
ok=(bb>0)&(ba>0); okp=np.r_[False,ok[:-1]]&ok
pbb=np.r_[bb[0],bb[:-1]]; pba=np.r_[ba[0],ba[:-1]]; plb=np.vstack([lb[:1],lb[:-1]]); pla=np.vstack([la[:1],la[:-1]])
E=np.zeros((n,5))
for k in range(5):
    eb=(bb>=pbb)*lb[:,k]-(bb<=pbb)*plb[:,k]
    ea=(ba>=pba)*pla[:,k]-(ba<=pba)*la[:,k]
    E[:,k]=np.where(okp,eb+ea,0)
F1=[]
for w in (0.05,0.2,1.0):
    F1.append(np.tanh(wsum_ev(E[:,0],w)/500)); F1.append(np.tanh(wsum_ev(E[:,1:].sum(1),w)/1500))
fam['F1_ofi']=np.column_stack(F1)
# F2 queue freshness
A=np.nan_to_num(age,nan=0.0)
fam['F2_fresh']=np.column_stack([np.log1p(A[:,0])-np.log1p(A[:,1]),A[:,2]-A[:,3],np.log1p(A[:,4])-np.log1p(A[:,5]),np.log1p(A[:,0]),np.log1p(A[:,1]),A[:,2],A[:,3]])
# F3 trade structure: group prints into taker events (same timestamp & sign)
key=np.r_[True,(np.diff(tt)!=0)|(np.diff(ts)!=0)]
gid=np.cumsum(key)-1; ng=gid[-1]+1
g_t=tt[key]; g_s=ts[key]; g_q=np.bincount(gid,weights=tq,minlength=ng)
pmin=np.full(ng,1e9); pmax=np.full(ng,-1e9); np.minimum.at(pmin,gid,tp); np.maximum.at(pmax,gid,tp)
g_lv=(pmax-pmin)+1
F3=[]
for w in (1.0,5.0):
    F3.append(np.tanh(wsum_ev(g_s*(g_lv>=2),w,g_t)/3)); F3.append(np.tanh(wsum_ev(g_s*g_q*(g_q>=200),w,g_t)/1000)); F3.append(np.tanh(wsum_ev(g_s*g_q*(g_q<50),w,g_t)/200))
lastb=np.full(len(G),1e3); lasts=np.full(len(G),1e3)
ib=np.searchsorted(g_t[g_s>0],G,side='right')-1; is_=np.searchsorted(g_t[g_s<0],G,side='right')-1
tb=g_t[g_s>0]; tsl=g_t[g_s<0]
lastb=np.where(ib>=0,G-tb[np.clip(ib,0,None)],1e3); lasts=np.where(is_>=0,G-tsl[np.clip(is_,0,None)],1e3)
F3.append(np.log1p(lasts*10)-np.log1p(lastb*10))
fam['F3_trades']=np.column_stack(F3)
# F4 event intensity asymmetry
F4=[]
for w in (0.05,0.2):
    for m in ((evt==1)&(evis==1),(evt==3)&(evis==1),(evt==2)):
        F4.append(np.tanh((wsum_ev((m&(es>0))*1.0,w)-wsum_ev((m&(es<0))*1.0,w))/5))
    F4.append(np.log1p(wsum_ev(np.ones(n),w)))
fam['F4_intensity']=np.column_stack(F4)
# F5 nonlinear microprice: imbalance buckets x spread state (one-hot)
qi=XB[:,names.index('qi')]; sp=z['sp']
qb=np.digitize(qi,[-0.6,-0.2,0.2,0.6]); sb=np.clip(sp,1,3).astype(int)-1
F5=np.zeros((len(G),15))
F5[np.arange(len(G)),qb*3+sb]=1
fam['F5_microprice']=F5[:,1:]
# F6 jump regime
k100=np.clip(np.searchsorted(t,t-0.1,side='right')-1,0,n-1); mv=mid-mid[k100]
jidx=np.where(np.abs(mv)>=10)[0]; jt=t[jidx]; js=np.sign(mv[jidx])
j=np.searchsorted(jt,G,side='right')-1; dtj=np.where(j>=0,G-jt[np.clip(j,0,None)],1e4); sj=np.where(j>=0,js[np.clip(j,0,None)],0)
d2=np.r_[0,np.diff(mid)**2]; c2=np.cumsum(d2)
def rv(w):
    i1=np.searchsorted(t,G,side='right')-1; i0=np.searchsorted(t,G-w,side='right')-1; return np.sqrt(np.maximum(c2[np.clip(i1,0,None)]-c2[np.clip(i0,0,None)],0)/w)
fam['F6_jumpregime']=np.column_stack([sj*np.exp(-dtj/5),sj*np.exp(-dtj/30),np.exp(-dtj/5),np.exp(-dtj/30),rv(2.0),rv(10.0)])
res={}
for H in (0.5,0.25):
    j=np.clip(np.searchsorted(t,G+H,side='right')-1,0,n-1); y=mid[j]-mid[gi]
    tr=G<1350-H; wf=(G>=1350)&(G<3600-H); late=G>=3600
    def ev(X):
        A_=np.column_stack([X,np.ones(len(G))]); b=np.linalg.lstsq(A_[tr],y[tr],rcond=None)[0]; p=A_@b; out={}
        for nm,m in (('wf',wf),('late',late)):
            k=m&(np.abs(p)>1.0); out[nm]=(np.corrcoef(p[m],y[m])[0,1], np.sum(np.sign(p[k])*y[k]), int(k.sum()))
        return out
    b0=ev(Xbase); res[H]={'base':b0}
    print(f'=== H={H}  base: wf corr {b0["wf"][0]:.4f} edge {b0["wf"][1]:.0f} (n {b0["wf"][2]}) | late corr {b0["late"][0]:.4f} edge {b0["late"][1]:.0f} (n {b0["late"][2]})')
    for nm,X in list(fam.items())+[('ALL',np.column_stack(list(fam.values())))]:
        r=ev(np.column_stack([Xbase,X])); res[H][nm]=r
        dc=[r[s][0]-b0[s][0] for s in ('wf','late')]; de=[r[s][1]/b0[s][1]-1 for s in ('wf','late')]
        gate = (min(dc)>=0.02) or (min(de)>=0.10)
        print(f'  {nm:14s} dcorr wf {dc[0]:+.4f} late {dc[1]:+.4f} | dedge wf {de[0]:+.1%} late {de[1]:+.1%} | {"PASS" if gate else "fail"}')
json.dump({str(H):{k:{s:list(map(float,vv)) for s,vv in v.items()} for k,v in d.items()} for H,d in res.items()},open('featlab_results.json','w'),indent=1)

# sanity: standalone corr of each feature with y (H=0.5) vs corr with base-model residual, on wf window
H=0.5; j=np.clip(np.searchsorted(t,G+H,side='right')-1,0,n-1); y=mid[j]-mid[gi]
tr=G<1350-H; wf=(G>=1350)&(G<3600-H)
A_=np.column_stack([Xbase,np.ones(len(G))]); b=np.linalg.lstsq(A_[tr],y[tr],rcond=None)[0]; resid=y-A_@b
print('\nfeature                standalone corr(wf)   corr with base residual(wf)')
for nm,X in fam.items():
    best=max(range(X.shape[1]),key=lambda c: abs(np.nan_to_num(np.corrcoef(X[wf,c],y[wf])[0,1])))
    c1=np.corrcoef(X[wf,best],y[wf])[0,1]; c2=np.corrcoef(X[wf,best],resid[wf])[0,1]
    print(f'{nm:14s} col{best:2d}      {c1:+.3f}                 {c2:+.3f}')
ins=Xbase[:,0]+Xbase[:,1]
print(f'{"insert centre":14s}            {np.corrcoef(ins[wf],y[wf])[0,1]:+.3f}   (reference)')
