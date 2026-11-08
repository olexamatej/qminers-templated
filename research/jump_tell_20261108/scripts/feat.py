"""Per-event visible (market-only) depth within 5 ticks of each side's best, plus full-book replay snapshots for walking costs."""
import numpy as np, pandas as pd, collections
df=pd.read_pickle('/tmp/r2jump/tape.pkl')
T=df.Time.values; OP=(df.Operation=='Insert').values; OID=df.OrderId.values; SD=(df.Side=='B').values
V=np.nan_to_num(df.Volume.values).astype(int); P=np.nan_to_num(df.Price.values).astype(int); IOC=(df.Lifespan=='F').values
n=len(T); bd5=np.zeros(n,np.int32); ad5=np.zeros(n,np.int32); bb=np.full(n,-1,np.int32); ba=np.full(n,-1,np.int32)
bd20=np.zeros(n,np.int32); ad20=np.zeros(n,np.int32)
orders={}; lv={True:collections.defaultdict(int),False:collections.defaultdict(int)}
fifo={True:collections.defaultdict(collections.deque),False:collections.defaultdict(collections.deque)}
import heapq
hb=[];ha=[]
def best(side):
    h=hb if side else ha
    while h:
        p=-h[0] if side else h[0]
        if lv[side].get(p,0)>0: return p
        heapq.heappop(h)
    return None
def depth(side,b,k):
    if b is None: return 0
    s=0
    for d in range(k):
        s+=lv[side].get(b-d if side else b+d,0)
    return s
for r in range(n):
    if OP[r]:
        side=SD[r]; rem=V[r]; p=P[r]; opp=not side
        while rem>0:
            bp=best(opp)
            if bp is None or (side and bp>p) or ((not side) and bp<p): break
            dq=fifo[opp][bp]
            while rem>0 and dq:
                oid=dq[0]; o=orders.get(oid)
                if o is None: dq.popleft(); continue
                x=min(o[2],rem); o[2]-=x; rem-=x; lv[opp][bp]-=x
                if o[2]==0: dq.popleft(); del orders[oid]
        if rem>0 and not IOC[r]:
            orders[OID[r]]=[side,p,rem]
            if lv[side][p]<=0: heapq.heappush(hb if side else ha, -p if side else p)
            lv[side][p]+=rem; fifo[side][p].append(OID[r])
    else:
        o=orders.pop(OID[r],None)
        if o: lv[o[0]][o[1]]-=o[2]
    b=best(True); a=best(False)
    bb[r]=b if b is not None else -1; ba[r]=a if a is not None else -1
    bd5[r]=depth(True,b,5); ad5[r]=depth(False,a,5); bd20[r]=depth(True,b,20); ad20[r]=depth(False,a,20)
np.savez('/tmp/r2jump/feat.npz',T=T,bb=bb,ba=ba,bd5=bd5,ad5=ad5,bd20=bd20,ad20=ad20)
print('ok', (bb!=df.bid.values).mean(), (ba!=df.ask.values).mean())
