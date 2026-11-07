import numpy as np, json
v=np.load('r2_vis.npz'); t=v['t']; db=v['db'].astype(float); da=v['da'].astype(float); b=v['bid']; a=v['ask']; evt=v['evt']; es=v['eside']; evis=v['evis']; evol=v['evol']
l1=np.load('r2_l1.npz'); bv=l1['bv']; av=l1['av']
jumps=json.load(open('jumps.json'))[1:]
# last-positive taus from the snipe oracle (manually from earlier output)
lastpos={1559.588:1559.659375,1793.730:1793.814221,2264.119:2264.295884,2467.463:2467.549662,3056.167:3056.222236,3208.784:3208.875774,
 3423.077:3423.166278,3620.663:3620.729259,3873.084:3873.163375,3875.631:3875.695985,4414.266:4414.350219,4825.521:4825.612042,5398.768:5398.856489,5569.881:5569.852474,5720.023:5720.092392,2763.030:2763.116534,4267.310:4267.310}
for j in jumps:
    k=round(j['t0'],3)
    if k not in lastpos: continue
    tau=lastpos[k]; up=j['move']>0
    i=np.searchsorted(t,tau,side='right')-1
    dep = da if up else db; tq = av if up else bv
    row=[]
    for back in (0.2,0.1,0.05,0.02,0.01,0.005,0):
        ii=np.searchsorted(t,tau-back,side='right')-1
        row.append(f'{int(dep[ii]):5d}/{int(tq[ii]):4d}')
    # stale side visible cancels in last 20/50 ms
    m20=(t>tau-0.02)&(t<=tau)&(evt==3)&(es==(-1 if up else 1))&(evis==1)
    m50=(t>tau-0.05)&(t<=tau)&(evt==3)&(es==(-1 if up else 1))&(evis==1)
    print(f"{j['t0']:9.3f} {'UP' if up else 'DN'} {j['move']:+6.1f} stale depth/touchq at -200,-100,-50,-20,-10,-5,0ms: {' '.join(row)} | cx20 {m20.sum()} ({evol[m20].sum()}) cx50 {m50.sum()} ({evol[m50].sum()})")
# baseline distribution: ratio depth(now)/max depth over last 100ms, per side; how often < 0.5, <0.3
import pandas as pd
for nm,dep in (('ask',da),('bid',db)):
    s=pd.Series(dep,index=pd.to_datetime(t,unit='s'))
    mx=s.rolling('100ms').max().values
    r=dep/np.maximum(mx,1)
    for th in (0.5,0.3,0.2,0.1):
        m=r<th
        # count distinct episodes (gap > 1s)
        tt=t[m]; ep=1+np.sum(np.diff(tt)>1.0) if len(tt) else 0
        print(f'{nm}: depth/max100ms < {th}: events {m.sum()} episodes {ep}')
