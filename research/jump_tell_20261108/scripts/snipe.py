"""Exact-ish FIFO book replay. Around each jump: for every event k, value of an IOC sent at T[k] (activates T[k]+5ms,
before first row with time >= T[k]+5ms), cap CAP lots, only levels with edge>=E vs settle (mid at jump_end+1s).
Also record what a strategy SEES at k (20-tick per-side window): visible best bid/ask."""
import numpy as np, pandas as pd, json, collections, heapq, sys
df=pd.read_pickle('/tmp/r2jump/tape.pkl')
T=df.Time.values; OP=(df.Operation=='Insert').values; OID=df.OrderId.values; SD=(df.Side=='B').values
V=np.nan_to_num(df.Volume.values).astype(int); P=np.nan_to_num(df.Price.values).astype(int); IOC=(df.Lifespan=='F').values
bid=df.bid.values.astype(float); ask=df.ask.values.astype(float)
for arr in (bid,ask):
    bad=arr<=0; idx=np.where(~bad,np.arange(len(arr)),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bid+ask)/2
# jump detection: |mid(t+0.1s)-mid(t)|>=J, non-overlapping
J=float(sys.argv[1]) if len(sys.argv)>1 else 15
k=np.clip(np.searchsorted(T,T+0.1),0,len(T)-1); fwd=mid[k]-mid
jumps=[]; last=-1
for i in np.where(np.abs(fwd)>=J)[0]:
    if T[i]<last or T[i]<1: continue
    # jump end: first event where |mid-mid[i]| reaches 80% of move
    mv=fwd[i]; e=i
    while abs(mid[e]-mid[i])<0.8*abs(mv): e+=1
    settle=mid[np.searchsorted(T,T[e]+1.0,side='right')-1]
    jumps.append(dict(i=int(i),t0=float(T[i]),te=float(T[e]),up=bool(mv>0),move=float(mv),m0=float(mid[i]),settle=float(settle)))
    last=T[i]+1.0
win=[(j['t0']-0.3,j['te']+0.05) for j in jumps]
CAP=1000; E=3
orders={}; lv={True:collections.defaultdict(int),False:collections.defaultdict(int)}
def stale_value(j):
    side=not j['up']  # up-jump: take asks (side False)
    items=sorted(((p,v) for p,v in lv[side].items() if v>0), reverse=not j['up'])
    got=0; val=0.0
    for p,v in items:
        edge=(j['settle']-p) if j['up'] else (p-j['settle'])
        if edge<E: break
        q=min(v,CAP-got); got+=q; val+=q*edge
        if got>=CAP: break
    return got,val
def vis_best():
    b=[p for p,v in lv[True].items() if v>0]; a=[p for p,v in lv[False].items() if v>0]
    return (max(b) if b else None),(min(a) if a else None)
res={n:[] for n in range(len(jumps))}
pending=[]; wi=0
for r in range(len(T)):
    t=T[r]
    while pending and pending[0][0]<=t:
        _,n,tau,vb,va=pending.pop(0); g,v=stale_value(jumps[n]); res[n].append((tau,g,v,vb,va))
    if OP[r]:
        side=SD[r]; rem=V[r]; p=P[r]; opp=not side
        while rem>0:
            ps=[x for x,v in lv[opp].items() if v>0]
            if not ps: break
            bp=max(ps) if opp else min(ps)
            if (side and bp>p) or ((not side) and bp<p): break
            # FIFO among orders at bp
            for oid in [o for o,(s,pp,q) in orders.items() if s==opp and pp==bp]:
                if rem==0: break
                s_,pp,q=orders[oid]; x=min(q,rem); rem-=x; lv[opp][bp]-=x
                if q-x==0: del orders[oid]
                else: orders[oid]=(s_,pp,q-x)
        if rem>0 and not IOC[r]:
            orders[OID[r]]=(side,p,rem); lv[side][p]+=rem
    else:
        o=orders.pop(OID[r],None)
        if o: lv[o[0]][o[1]]-=o[2]
    for n,(w0,w1) in enumerate(win):
        if w0<=t<=w1:
            vb,va=vis_best(); pending.append((t+0.005,n,t,vb,va))
    if t>win[-1][1]+1: break
out=[]
for n,j in enumerate(jumps):
    out.append(dict(j, rows=res[n]))
json.dump(out,open(f'/tmp/r2jump/snipe_J{int(J)}.json','w'),default=lambda o: o.item() if hasattr(o,'item') else str(o))
print(len(jumps),'jumps')
