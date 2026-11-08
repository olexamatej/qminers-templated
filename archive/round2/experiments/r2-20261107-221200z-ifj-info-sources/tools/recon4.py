"""Per-event L1-L5 sizes (by price offset from each side's best) + touch queue age stats on a 50 ms grid. Market only."""
import numpy as np, collections
F='../qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
P0=8000; NP=4000
vb=np.zeros(NP,np.int64); va=np.zeros(NP,np.int64)
orders={}; fifo={'B':collections.defaultdict(collections.deque),'A':collections.defaultdict(collections.deque)}
best_b=-1; best_a=10**9
N=2193064
LB=np.zeros((N,5),np.int32); LA=np.zeros((N,5),np.int32); T=np.zeros(N); BB=np.zeros(N,np.int32); BA=np.zeros(N,np.int32)
G=np.arange(60,5995,0.05); gi=0
AGE=np.full((len(G),6),np.nan)  # bid vw-age, ask vw-age, bid fresh share(<0.2s), ask fresh share, bid level age, ask level age
lvl_born={'B':{}, 'A':{}}
def recompute():
    global best_b,best_a
    nz=np.nonzero(vb)[0]; best_b=(nz[-1]+P0) if len(nz) else -1
    nz=np.nonzero(va)[0]; best_a=(nz[0]+P0) if len(nz) else 10**9
def touch_stats(side, px, t):
    dq=fifo[side][px]; tot=0; wage=0.0; fresh=0
    for oid in dq:
        o=orders.get(oid)
        if o is None or o[2]<=0: continue
        q=o[2]; tot+=q; age=t-o[3]; wage+=q*age
        if age<0.2: fresh+=q
    if tot==0: return np.nan, np.nan
    return wage/tot, fresh/tot
i=0
with open(F) as f:
    next(f)
    for line in f:
        tt,op,oid,side,vol,price,life=line.rstrip('\n').split(',')
        t=float(tt)
        while gi<len(G) and G[gi]<t:
            if best_b>0 and best_a<10**9:
                ab,fb=touch_stats('B',best_b,G[gi]); aa,fa=touch_stats('A',best_a,G[gi])
                AGE[gi]=(ab,aa,fb,fa,G[gi]-lvl_born['B'].get(best_b,G[gi]),G[gi]-lvl_born['A'].get(best_a,G[gi]))
            gi+=1
        T[i]=t
        if op=='Cancel':
            o=orders.pop(oid,None)
            if o is not None:
                s,p,q,_=o
                if s=='B':
                    vb[p-P0]-=q
                    if p==best_b and vb[p-P0]==0: recompute()
                else:
                    va[p-P0]-=q
                    if p==best_a and va[p-P0]==0: recompute()
        else:
            q=int(vol); p=int(price)
            if side=='B':
                while q>0 and best_a<=p:
                    dq=fifo['A'][best_a]
                    while q>0 and dq:
                        o2=orders.get(dq[0])
                        if o2 is None: dq.popleft(); continue
                        x=min(q,o2[2]); o2[2]-=x; q-=x; va[best_a-P0]-=x
                        if o2[2]==0: orders.pop(dq.popleft())
                    if va[best_a-P0]==0: recompute()
                    elif q>0: break
                if q>0 and life=='G':
                    if vb[p-P0]==0: lvl_born['B'][p]=t
                    orders[oid]=['B',p,q,t]; fifo['B'][p].append(oid); vb[p-P0]+=q
                    if p>best_b: best_b=p
            else:
                while q>0 and best_b>=p and best_b>0:
                    dq=fifo['B'][best_b]
                    while q>0 and dq:
                        o2=orders.get(dq[0])
                        if o2 is None: dq.popleft(); continue
                        x=min(q,o2[2]); o2[2]-=x; q-=x; vb[best_b-P0]-=x
                        if o2[2]==0: orders.pop(dq.popleft())
                    if vb[best_b-P0]==0: recompute()
                    elif q>0: break
                if q>0 and life=='G':
                    if va[p-P0]==0: lvl_born['A'][p]=t
                    orders[oid]=['A',p,q,t]; fifo['A'][p].append(oid); va[p-P0]+=q
                    if p<best_a: best_a=p
        BB[i]=best_b; BA[i]=best_a if best_a<10**9 else -1
        if best_b>0: LB[i]=vb[best_b-P0-4:best_b-P0+1][::-1]
        if best_a<10**9: LA[i]=va[best_a-P0:best_a-P0+5]
        i+=1
np.savez_compressed('r2_lvl.npz',t=T[:i],lb=LB[:i],la=LA[:i],bid=BB[:i],ask=BA[:i],G=G,age=AGE)
print('done',i,'grid',gi)
