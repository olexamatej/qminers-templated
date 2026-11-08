import csv,sys
import numpy as np
grid={int(float(r['t_s'])):float(r['mid']) for r in csv.DictReader(open('research/market_grid_20261107/round-3-public-20261108/grid_1s.csv')) if r['mid']}
W=25
print(f"{'model':10} {'pnl':>9} {'neg25':>6} {'pos25':>6} {'worst10':>9} {'sumNeg':>9} {'medWin':>7} {'calm_pnl':>9} {'vol_pnl':>9}")
for name in sys.argv[1:]:
    p={}
    for r in csv.DictReader(open(f'sprint/runs/{name}/pnl.csv')):
        p[int(float(r['elapsed_s']))]=float(r['pnl'])
    ts=sorted(p); T=ts[-1]
    def at(t):
        while t not in p and t>0: t-=1
        return p.get(t,0.0)
    d=[at(min(t+W,T))-at(t) for t in range(0,T,W)]
    d=np.array(d)
    # regime: realized vol of mid in the window (1s abs changes sum), top 40% = volatile
    rv=[]
    for t in range(0,T,W):
        m=[grid.get(s) for s in range(max(t,1),min(t+W,T)+1) if grid.get(s)]
        rv.append(np.abs(np.diff(m)).sum() if len(m)>1 else 0)
    rv=np.array(rv); thr=np.quantile(rv,0.6)
    print(f"{name:10} {d.sum():9.0f} {(d<0).sum():6d} {(d>0).sum():6d} {np.sort(d)[:10].sum():9.0f} {d[d<0].sum():9.0f} {np.median(d):7.0f} {d[rv<thr].sum():9.0f} {d[rv>=thr].sum():9.0f}")
