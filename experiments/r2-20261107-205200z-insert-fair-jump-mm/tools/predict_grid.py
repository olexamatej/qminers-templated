import numpy as np
v = np.load('r2_vis.npz'); t=v['t']; b=v['bid'].astype(float); a=v['ask'].astype(float); evt=v['evt']; es=v['eside']; evol=v['evol']; db=v['db'].astype(float); da=v['da'].astype(float)
n=len(t)
bf=b.copy(); af=a.copy()
for arr in (bf,af):
    bad=arr<=0; idx=np.where(~bad,np.arange(n),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bf+af)/2
d=np.load('r2_l1.npz'); tt=d['tt']; tq=d['tq']; ts=d['ts']; bv=d['bv'].astype(float); av=d['av'].astype(float)
G = np.arange(70, 5990, 0.25)
gi = np.searchsorted(t, G, side='right')-1
M = mid[gi]
cumflow = np.r_[0, np.cumsum(tq*ts)]
def flow(w):
    i1 = np.searchsorted(tt, G, side='right'); i0 = np.searchsorted(tt, G-w, side='right')
    return cumflow[i1]-cumflow[i0]
X = {}
for w in (0.25, 1, 5, 30, 120):
    X[f'flow{w}'] = flow(w)
for w in (1, 5, 30, 120):
    j = np.searchsorted(t, G-w, side='right')-1
    X[f'ret{w}'] = M - mid[np.clip(j,0,n-1)]
X['imb1'] = (bv[gi]-av[gi])/(bv[gi]+av[gi]+1)
X['dimb'] = (db[gi]-da[gi])/(db[gi]+da[gi]+1)
X['micro'] = (bf[gi]*av[gi]+af[gi]*bv[gi])/(av[gi]+bv[gi]+1e-9) - M
names = list(X)
Xm = np.column_stack([X[k] for k in names])
train = G < 3600
for H in (1, 5, 30, 60):
    j = np.searchsorted(t, G+H, side='right')-1
    y = mid[np.clip(j,0,n-1)] - M
    print(f'--- H={H}s  sd(y)={y.std():.2f}')
    for k in names:
        c_tr = np.corrcoef(X[k][train], y[train])[0,1]; c_te = np.corrcoef(X[k][~train], y[~train])[0,1]
        print(f'   {k:8s} corr train {c_tr:+.3f} test {c_te:+.3f}')
    A = np.column_stack([Xm, np.ones(len(G))])
    beta = np.linalg.lstsq(A[train], y[train], rcond=None)[0]
    pred = A@beta
    r2 = lambda m: 1-np.var(y[m]-pred[m])/np.var(y[m])
    print(f'   OLS R2 train {r2(train):.3f} test {r2(~train):.3f}')
