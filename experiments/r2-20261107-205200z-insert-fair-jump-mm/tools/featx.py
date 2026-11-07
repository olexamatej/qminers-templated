import numpy as np
v = np.load('r2_vis.npz'); t=v['t']; b=v['bid'].astype(float); a=v['ask'].astype(float); evt=v['evt']; es=v['eside']; evis=v['evis']; etouch=v['etouch']; evol=v['evol'].astype(float); ep=v['eprice'].astype(float); db=v['db'].astype(float); da=v['da'].astype(float)
l1 = np.load('r2_l1.npz'); bv=l1['bv'].astype(float); av=l1['av'].astype(float); tt=l1['tt']; tq=l1['tq']; ts=l1['ts']
n=len(t)
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2; pm=np.r_[mid[0],mid[:-1]]; pb=np.r_[bf[0],bf[:-1]]; pa=np.r_[af[0],af[:-1]]
lim=(evt==1); vis = np.where(es>0,(bf-ep)<20,(ep-af)<20)
insB = lim&vis&(es>0); insA = lim&vis&(es<0)
rel = np.clip(ep-pm, -10, 10)
typB = rel[insB].mean(); typA = rel[insA].mean()
G = np.arange(60, 5995, 0.05)
gi = np.searchsorted(t, G, side='right')-1
def wsum(x, w):
    c=np.r_[0,np.cumsum(x)]; i1=np.searchsorted(t,G,side='right'); i0=np.searchsorted(t,G-w,side='right'); return c[i1]-c[i0]
X={}
for w in (0.025,0.05,0.1,0.25,0.5,1.0):
    for nm,m,ty in (('B',insB,typB),('A',insA,typA)):
        s=wsum(np.where(m,rel,0),w); c=wsum(m*1.0,w)
        X[f'i{nm}{w}']=np.where(c>0,s/np.maximum(c,1)-ty,0.0)
        X[f'n{nm}{w}']=c
    X[f'icnt{w}']=np.tanh((X[f'nB{w}']-X[f'nA{w}'])*0.2)
# improving / joining inserts
impB = insB&(ep>pb); impA = insA&(ep<pa); joinB=insB&(ep==pb); joinA=insA&(ep==pa)
for w in (0.1,0.5):
    X[f'imp{w}']=wsum(impB*1.0,w)-wsum(impA*1.0,w)
    X[f'join{w}']=wsum(joinB*1.0,w)-wsum(joinA*1.0,w)
# visible cancels
cxB=(evt==3)&(es>0)&(evis==1); cxA=(evt==3)&(es<0)&(evis==1)
ctB=(evt==3)&(es>0)&(etouch==1); ctA=(evt==3)&(es<0)&(etouch==1)
for w in (0.05,0.2,1.0):
    X[f'cx{w}']=wsum(cxB*1.0,w)-wsum(cxA*1.0,w)
    X[f'cxv{w}']=np.tanh((wsum(cxB*evol,w)-wsum(cxA*evol,w))/500)
    X[f'ct{w}']=wsum(ctB*1.0,w)-wsum(ctA*1.0,w)
# flow from trades
cf=np.r_[0,np.cumsum(tq*ts)]
for w,sc in ((0.05,200),(0.1,300),(0.25,500),(1.0,1000),(5.0,2000)):
    i1=np.searchsorted(tt,G,side='right'); i0=np.searchsorted(tt,G-w,side='right')
    X[f'f{w}']=np.tanh((cf[i1]-cf[i0])/sc)
# book
bq=bv[gi]; aq=av[gi]; sp=(af-bf)[gi]; M=mid[gi]
X['qi']=(bq-aq)/(bq+aq+1e-9); X['qis']=X['qi']*sp; X['sp2']=(sp>1)*1.0
X['dimb']=(db[gi]-da[gi])/(db[gi]+da[gi]+1)
X['lbq']=np.log1p(bq); X['laq']=np.log1p(aq)
X['half']=np.where(sp%2==1,np.sign(X['qi']),0)
for w in (0.1,1.0,10.0):
    j=np.searchsorted(t,G-w,side='right')-1; X[f'dm{w}']=M-mid[np.clip(j,0,n-1)]
# interactions
X['i1c_sp']=(X['iB0.1']+X['iA0.1'])*X['sp2']
H=0.5
j=np.searchsorted(t,G+H,side='right')-1; y=mid[np.clip(j,0,n-1)]-M
np.savez_compressed('featx.npz', G=G, y=y, names=np.array(list(X)), X=np.column_stack(list(X.values())), sp=sp)
tr=(G<1350-H); wf=(G>=1350)&(G<3600-H); late=(G>=3600)
names=list(X); Xm=np.column_stack([X[k] for k in names])
def evalset(cols, label):
    A=np.column_stack([Xm[:,cols],np.ones(len(G))]); beta=np.linalg.lstsq(A[tr],y[tr],rcond=None)[0]; p=A@beta
    out=[]
    for m in (tr,wf,late):
        c=np.corrcoef(p[m],y[m])[0,1]; mm=m&(np.abs(p)>1.0); e=np.mean(np.sign(p[mm])*y[mm]) if mm.any() else 0
        out.append(f'corr {c:.3f} n>1 {mm.sum():5d} edge {e:.2f}')
    print(f'{label:40s} | '+' | '.join(out))
    return beta
base=['iB0.1','iA0.1','iB0.5','iA0.5','icnt0.1','qi','qis','f0.1','f1.0','dm0.1','dm1.0','dm10.0','half','sp2']
idx=lambda L:[names.index(k) for k in L]
evalset(idx(base),'base(v1-like)')
groups={'ins_multi':['iB0.025','iA0.025','iB0.05','iA0.05','iB0.25','iA0.25','iB1.0','iA1.0'],
        'imp_join':['imp0.1','imp0.5','join0.1','join0.5'],
        'cancels':['cx0.05','cx0.2','cx1.0','cxv0.05','cxv0.2','cxv1.0','ct0.05','ct0.2','ct1.0'],
        'flow':['f0.05','f0.25','f5.0'],
        'book':['dimb','lbq','laq'],
        'inter':['i1c_sp']}
for g,L in groups.items(): evalset(idx(base+L),'base+'+g)
allc=base+sum(groups.values(),[])
beta=evalset(idx(allc),'ALL')
