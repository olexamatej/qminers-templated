"""If we KNEW a jump was coming L seconds ahead: how much could we trade in its direction (IOC, <= CAP lots, only at prices
with >= 3 ticks edge vs the post-jump settle), and what is it worth after the over-band penalty and exit cost?"""
import numpy as np, json, collections
F='../qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
d=np.load('r2_l1.npz'); T=d['t']; B=d['bid'].astype(float); A=d['ask'].astype(float)
for arr in (B,A):
    bad=arr<=0; idx=np.where(~bad,np.arange(len(arr)),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
MID=(B+A)/2
jumps=json.load(open('jumps.json'))[1:]
# moment stale liquidity disappears (from the snipe oracle); direction from jump table
lastpos={1559.588:1559.659375,1793.730:1793.814221,2264.119:2264.295884,2467.463:2467.549662,2763.030:2763.116534,3056.167:3056.222236,
 3208.784:3208.875774,3423.077:3423.166278,3620.663:3620.729259,3873.084:3873.163375,3875.631:3875.695985,4267.310:4267.31,
 4414.266:4414.350219,4825.521:4825.612042,5398.768:5398.856489,5569.881:5569.852474,5720.023:5720.092392}
J=[]
for j in jumps:
    k=round(j['t0'],3)
    if k in lastpos:
        tj=lastpos[k]; up=j['move']>0
        settle=MID[np.searchsorted(T,tj+1.0)-1]
        J.append(dict(t0=k,tj=tj,up=up,settle=settle,move=j['move']))
LEADS=(5.0,2.0,1.0,0.5,0.2,0.05)
probes=sorted((jj['tj']-L, i, L) for i,jj in enumerate(J) for L in LEADS)
orders={}; lvl={'B':collections.defaultdict(int),'A':collections.defaultdict(int)}
res=collections.defaultdict(dict); pi=0
def take(up,settle,cap):
    side='A' if up else 'B'
    items=sorted(((p,v) for p,v in lvl[side].items() if v>0), reverse=not up)
    got=0; val=0.0; vis=0
    best=items[0][0] if items else None
    for p,v in items:
        if abs(p-best)>=20: break
        vis+=v
        edge=(settle-p) if up else (p-settle)
        if edge<3 or got>=cap: continue
        q=min(v,cap-got); got+=q; val+=q*edge
    return got,val,vis
with open(F) as f:
    next(f)
    for line in f:
        tt,op,oid,side,vol,price,life=line.rstrip('\n').split(',')
        t=float(tt)
        while pi<len(probes) and probes[pi][0]+0.005<=t:
            _,i,L=probes[pi]; jj=J[i]
            res[i][L]=take(jj['up'],jj['settle'],900)
            pi+=1
        if op=='Cancel':
            o=orders.pop(oid,None)
            if o: lvl[o[0]][o[1]]-=o[2]
        else:
            vol=int(vol); price=int(price); opp='A' if side=='B' else 'B'; rem=vol
            while rem>0:
                ps=[p for p,v in lvl[opp].items() if v>0]
                if not ps: break
                bp=min(ps) if side=='B' else max(ps)
                if (side=='B' and bp>price) or (side=='A' and bp<price): break
                q=min(rem,lvl[opp][bp]); lvl[opp][bp]-=q; rem-=q
                need=q
                for k2,o2 in list(orders.items()):
                    if need==0: break
                    if o2[0]==opp and o2[1]==bp and o2[2]>0:
                        x=min(need,o2[2]); o2[2]-=x; need-=x
                        if o2[2]==0: orders.pop(k2)
            if rem>0 and life=='G':
                orders[oid]=[side,price,rem]; lvl[side][price]+=rem
        if pi>=len(probes): break
print('lead L | per jump: lots fillable@>=3 edge / gross value  (visible stale-side depth)')
tot={L:[0,0,0] for L in LEADS}
for i,jj in enumerate(J):
    row=[]
    for L in LEADS:
        got,val,vis=res[i].get(L,(0,0,0))
        pen=10000*(L+0.3) if got>100 else 0.0        # hold beyond the band from entry until ~0.3 s after the jump
        exitc=1.5*got                                   # ~1.5 ticks to unwind into the re-formed book
        net=val-pen-exitc
        tot[L][0]+=val; tot[L][1]+=net; tot[L][2]+=got
        row.append(f'{got:3d}/{val/1000:5.1f}k({vis:4d})')
    print(f"{jj['t0']:8.1f} {'UP' if jj['up'] else 'DN'} {jj['move']:+6.1f}: "+' '.join(row))
print('leads:', LEADS)
for L in LEADS:
    print(f'L={L:4}: total gross {tot[L][0]/1000:7.1f}k  net after penalty+exit {tot[L][1]/1000:7.1f}k  avg lots {tot[L][2]/len(J):.0f}')
