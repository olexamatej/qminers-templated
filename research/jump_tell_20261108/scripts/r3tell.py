import gzip, numpy as np, collections, heapq
F='/home/lufy/hackathons/qminers/qminers-templated/data/round3.csv.gz'
rows=[]
with gzip.open(F,'rt') as f:
    hdr=next(f)
    for line in f:
        tt,op,oid,sd,vol,pr,life=line.rstrip('\n').split(',')
        t=float(tt)
        if t>=3600: break
        rows.append((t,op=='Insert',int(oid),sd=='B',int(vol) if vol else 0,int(pr) if pr else 0,life=='F'))
n=len(rows); print('train rows',n)
orders={}; lv={True:collections.defaultdict(int),False:collections.defaultdict(int)}
fifo={True:collections.defaultdict(collections.deque),False:collections.defaultdict(collections.deque)}
hb=[];ha=[]
def best(s):
    h=hb if s else ha
    while h:
        p=-h[0] if s else h[0]
        if lv[s].get(p,0)>0: return p
        heapq.heappop(h)
    return None
T=np.empty(n); MID=np.empty(n); far=[]; ids=[]
lastb=lasta=None
for r,(t,isins,oid,side,vol,p,ioc) in enumerate(rows):
    if isins:
        ids.append(oid)
        own=best(side)
        if own is not None and ((own-p) if side else (p-own))>=20: far.append((r,1 if not side else -1))
        rem=vol; opp=not side
        while rem>0:
            bp=best(opp)
            if bp is None or (side and bp>p) or ((not side) and bp<p): break
            dq=fifo[opp][bp]
            while rem>0 and dq:
                o=orders.get(dq[0])
                if o is None: dq.popleft(); continue
                x=min(o[2],rem); o[2]-=x; rem-=x; lv[opp][bp]-=x
                if o[2]==0: orders.pop(dq.popleft())
        if rem>0 and not ioc:
            orders[oid]=[side,p,rem]
            if lv[side][p]<=0: heapq.heappush(hb if side else ha,-p if side else p)
            lv[side][p]+=rem; fifo[side][p].append(oid)
    else:
        o=orders.pop(oid,None)
        if o: lv[o[0]][o[1]]-=o[2]
    b=best(True); a=best(False)
    if b is not None: lastb=b
    if a is not None: lasta=a
    T[r]=t; MID[r]=((lastb or 0)+(lasta or 0))/2
print('insert ids consecutive:', bool(np.all(np.diff(ids)==1)))
ok=T>1
k=np.clip(np.searchsorted(T,T+0.1),0,n-1); fwd=MID[k]-MID
jumps=[]; last=-1
for i in np.where((np.abs(fwd)>=15)&ok)[0]:
    if T[i]<last: continue
    jumps.append((T[i],1 if fwd[i]>0 else -1)); last=T[i]+1
print('jumps >=15t/100ms in train:',len(jumps))
F_=[(T[r],s) for r,s in far if T[r]>1]
print('far inserts (>=20 behind own best):',len(F_))
hit=sum(any((jt>=ft-0.3)and(jt-ft<=0.15) and js==fs for jt,js in jumps) for ft,fs in F_)
cov=sum(any((ft>=jt-0.3)and(ft<=jt+0.15) and fs==js for ft,fs in F_) for jt,js in jumps)
print(f'far inserts followed/accompanied by same-dir jump: {hit}/{len(F_)} ; jumps with same-dir far insert nearby: {cov}/{len(jumps)}')
