"""R3 train [0,3600) only. Strategy-observable ID-gap detection events and pre-declared discriminating features
(experiment r3-20261108-001600z-jump-guard, revision 1)."""
import gzip, numpy as np, collections, heapq, json, sys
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
n=len(rows); T=np.empty(n); BB=np.full(n,-1.0); BA=np.full(n,-1.0); TR=np.zeros(n,bool)
cls={}   # insert id -> class
obs_rows=[]  # (row, id) for observed inserts (visible or traded)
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
        else: c='ioc'
        cls[oid]=c; TR[r]=traded
        if c in ('traded','visible'): obs_rows.append((r,oid))
    else:
        o=orders.pop(oid,None)
        if o: lv[o[0]][o[1]]-=o[2]
    b=best(True); a=best(False)
    T[r]=t; BB[r]=b if b is not None else -1; BA[r]=a if a is not None else -1
# forward-filled mid
b=BB.copy(); a=BA.copy()
for arr in (b,a):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(b+a)/2
def mid_at(tt): return mid[np.clip(np.searchsorted(T,tt,side='right')-1,0,n-1)]
# detection events
ev=[]; mx=None
for r,oid in obs_rows:
    if mx is None: mx=oid; continue
    if oid<=mx: continue
    gap=[k for k in range(mx+1,oid) if cls.get(k) in ('deep','ioc')]
    mx=oid
    if gap: ev.append((r,len(gap),any(cls[k]=='deep' for k in gap)))
R=np.array([e[0] for e in ev]); G=np.array([e[1] for e in ev]); D=np.array([e[2] for e in ev]); t=T[R]
# F1 trailing 30ms unexplained count
cs=np.concatenate([[0],np.cumsum(G)]); k0=np.searchsorted(t,t-0.03,side='left'); F1=cs[np.arange(len(t))+1]-cs[k0]
# F2 market trade in previous 5ms (rows strictly before detection row)
trt=T[TR]; F2=np.array([np.any((trt>=x-0.005)&(trt<x)) for x in t])
# F3 confirmation within 10ms after detection
F3=np.zeros(len(t),bool)
for i,(r,x) in enumerate(zip(R,t)):
    j1=np.searchsorted(T,x+0.010,side='right')
    bb0,ba0=BB[r],BA[r]
    seg_b=BB[r+1:j1]; seg_a=BA[r+1:j1]
    F3[i]=bool(len(seg_b)) and (np.any(seg_b<0) or np.any(seg_a<0) or (bb0>0 and np.any((seg_b>0)&(seg_b<=bb0-2))) or (ba0>0 and np.any(seg_a>=ba0+2)))
F4=(BA[R]-BB[R]>=3)&(BB[R]>0)&(BA[R]>0)
J0=np.abs(mid_at(t+0.3)-mid_at(t))>=10
J10=np.abs(mid_at(t+0.31)-mid_at(t+0.01))>=10
rules={'all gaps':np.ones(len(t),bool)}
for m in (2,3): rules[f'F1>={m}']=F1>=m
rules['F2 trade<5ms']=F2; rules['F2 no trade']=~F2; rules['F3 confirm']=F3; rules['F4 spread>=3']=F4
for m in (1,2,3): rules[f'F1>={m} & F3']=(F1>=m)&F3
rules['F3 & F4']=F3&F4; rules['F1>=2 & F4']=(F1>=2)&F4
halves={'[0,1350)':t<1350,'[1350,3600)':t>=1350}
out={}
print(f"detection events {len(t)}; with deep insert (D) {D.sum()}; J0 events {J0.sum()}")
for hn,h in halves.items():
    dur=(min(3600,t[h].max()) - (0 if hn.startswith('[0') else 1350))/60
    print(f"\n== {hn}: events {h.sum()}, D {D[h].sum()}")
    print(f"{'rule':>16} {'alarms':>6} {'/min':>5} | {'J-prec':>6} {'J-prec(dec)':>11} | {'D-prec':>6} {'D-recall':>8} | pass")
    for name,m in rules.items():
        s=m&h; na=s.sum()
        jp=J0[s].mean() if na else float('nan'); jd=(J10[s].mean() if 'F3' in name else jp) if na else float('nan')
        dp=D[s].mean() if na else float('nan'); dr=D[s].sum()/max(D[h].sum(),1)
        ok = (hn=='[1350,3600)') and na>0 and jd>=0.30 and dr>=0.5 and na/dur<=2
        print(f"{name:>16} {na:6d} {na/dur:5.2f} | {jp*100:5.1f}% {jd*100:10.1f}% | {dp*100:5.1f}% {dr*100:7.1f}% | {'PASS' if ok else ''}")
        out.setdefault(hn,{})[name]=dict(alarms=int(na),per_min=na/dur,j_prec=jp,j_prec_decision=jd,d_prec=dp,d_recall=dr,passes=bool(ok))
json.dump(out,open(sys.argv[1],'w'),indent=1,default=float)
