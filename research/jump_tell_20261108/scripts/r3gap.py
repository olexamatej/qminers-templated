"""R3 train only: classify every insert ID by what a strategy can observe, then study the hidden ones."""
import gzip, numpy as np, collections, heapq
F='/home/lufy/hackathons/qminers/qminers-templated/data/round3.csv.gz'
rows=[]
with gzip.open(F,'rt') as f:
    next(f)
    for line in f:
        tt,op,oid,sd,vol,pr,life=line.rstrip('\n').split(',')
        t=float(tt)
        if t>=3600: break
        rows.append((t,op=='Insert',int(oid),sd=='B',int(vol) if vol else 0,int(pr) if pr else 0,life=='F'))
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
n=len(rows); T=np.empty(n); MID=np.empty(n); kind=[]  # per insert: (row, class)
lb=la=None
for r,(t,isins,oid,side,vol,p,ioc) in enumerate(rows):
    if isins:
        rem=vol; opp=not side; traded=False
        while rem>0:
            bp=best(opp)
            if bp is None or (side and bp>p) or ((not side) and bp<p): break
            dq=fifo[opp][bp]
            while rem>0 and dq:
                o=orders.get(dq[0])
                if o is None: dq.popleft(); continue
                x=min(o[2],rem); o[2]-=x; rem-=x; lv[opp][bp]-=x; traded=True
                if o[2]==0: orders.pop(dq.popleft())
        rested=False
        if rem>0 and not ioc:
            orders[oid]=[side,p,rem]
            if lv[side][p]<=0: heapq.heappush(hb if side else ha,-p if side else p)
            lv[side][p]+=rem; fifo[side][p].append(oid); rested=True
        own=best(side)
        if traded: c='traded'
        elif rested and own is not None and abs(own-p)<20: c='visible'
        elif rested: c='deep'
        else: c='ioc_nomatch'
        kind.append((r,c))
    else:
        o=orders.pop(oid,None)
        if o: lv[o[0]][o[1]]-=o[2]
    b=best(True); a=best(False)
    if b is not None: lb=b
    if a is not None: la=a
    T[r]=t; MID[r]=((lb or 0)+(la or 0))/2
dur=T[-1]-T[0]
cnt=collections.Counter(c for _,c in kind); print({k:(v, round(v/dur*60,1)) for k,v in cnt.items()}, '(count, per min)')
hid=[(r,c) for r,c in kind if c in ('deep','ioc_nomatch')]
ht=np.array([T[r] for r,_ in hid]); hc=np.array([c=='deep' for _,c in hid])
print('hidden IDs:',len(hid),' deep share %.2f%%'%(hc.mean()*100))
# burst discrimination: number of hidden IDs within the trailing W ms (causal, inclusive)
for W in (0.01,0.03,0.1):
    k0=np.searchsorted(ht,ht-W,side='left'); burst=np.arange(len(ht))-k0+1
    for m in (1,2,3,4):
        sel=burst>=m
        print(f'W={W*1e3:4.0f}ms burst>={m}: alarms {sel.sum():5d} ({sel.sum()/dur*60:5.1f}/min) deep-precision {hc[sel].mean()*100:5.1f}%  deep covered {hc[sel].sum()}/{hc.sum()}')
