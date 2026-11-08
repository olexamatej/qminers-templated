import numpy as np
z=np.load('logs/hmm/tape_train.npz'); d=z['data']; cols=list(z['columns'])
c={k:d[:,i].astype(float) for i,k in enumerate(cols)}
ok=(c['bid']>0)&(c['ask']>0)
for k in c: c[k]=c[k][ok]
ts=c['ts']; mid=(c['bid']+c['ask'])/2; sp=c['ask']-c['bid']
bq,aq=c['bq'],c['aq']
qi=(bq-aq)/(bq+aq)
qi2=(c['bq2']-c['aq2'])/(c['bq2']+c['aq2']+1)
flow=c['bv']-c['sv']; cf=np.cumsum(flow)
def win(W):
    j=np.searchsorted(ts,ts-W,side='right')-1; j=np.maximum(j,0)
    return cf-cf[j]
def lagmid(W):
    j=np.searchsorted(ts,ts-W,side='right')-1; j=np.maximum(j,0)
    return mid-mid[j]
F=np.column_stack([qi,qi**3,qi*(sp>1),qi2,np.tanh(win(100_000)/300),np.tanh(win(1_000_000)/1000),np.tanh(win(10_000_000)/3000),lagmid(1_000_000),lagmid(10_000_000),lagmid(60_000_000),(mid*2%2)*np.sign(qi)])
names='qi qi3 qi_sp2 qi2 f100ms f1s f10s dm1s dm10s dm60s halfmid'.split()
def fut(h):
    idx=np.searchsorted(ts,ts+5000+h,side='right')-1
    b=np.searchsorted(ts,ts+5000,side='right')-1
    return mid[idx]-mid[b], c['ask'][b]-mid[b]
tr=ts<4_800_000_000-60_000_000; te=ts>=4_800_000_000
for h in [1_000_000,5_000_000]:
    y,hs=fut(h)
    X=np.column_stack([np.ones(len(ts)),F])
    beta=np.linalg.lstsq(X[tr],y[tr],rcond=None)[0]
    p=X@beta
    r2=lambda m:1-((y[m]-p[m])**2).mean()/y[m].var()
    print(f'h={h/1e6}s R2 train={r2(tr):.3f} test={r2(te):.3f}', dict(zip(['c']+names,np.round(beta,3))))
    for th in [0.3,0.4,0.5,0.6,0.8]:
        m=te&(np.abs(p)>th)
        # taker pnl per lot if crossing: sign(p)*y - half spread at entry (approx: entry at ask/bid at t+5ms)
        gain=np.sign(p[m])*y[m]-hs[m]
        print(f'   |p|>{th}: frac={m.mean()/te.mean():.4f} n={m.sum()} mean|move| dir={np.mean(np.sign(p[m])*y[m]):.3f} taker net/lot={gain.mean():.3f}')

import json,sys
if len(sys.argv)>1:
    y,_=fut(1_000_000)
    X=np.column_stack([np.ones(len(ts)),F])
    end=float(sys.argv[2])*1e6 if len(sys.argv)>2 else 4_740_000_000
    m=ts<end
    beta=np.linalg.lstsq(X[m],y[m],rcond=None)[0]
    json.dump({'names':['c']+names,'beta':beta.tolist(),'fit_end_us':end,'horizon_us':1_000_000},open(sys.argv[1],'w'),indent=1)
    print('saved',dict(zip(['c']+names,np.round(beta,4))))
