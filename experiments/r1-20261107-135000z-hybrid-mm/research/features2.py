"""Richer causal features for the 1 s forecast; compare linear vs gradient boosting (train only)."""
import numpy as np, time
z=np.load('logs/hmm/tape_train.npz'); d=z['data']; cols=list(z['columns'])
c={k:d[:,i].astype(float) for i,k in enumerate(cols)}
ok=(c['bid']>0)&(c['ask']>0)
for k in c: c[k]=c[k][ok]
ts=c['ts']; mid=(c['bid']+c['ask'])/2; sp=c['ask']-c['bid']
bq,aq,nb,na=c['bq'],c['aq'],c['nb'],c['na']
qi=(bq-aq)/(bq+aq)
qi2=(c['bq2']-c['aq2'])/(c['bq2']+c['aq2']+1)
qid=(bq+c['bq2']-aq-c['aq2'])/(bq+c['bq2']+aq+c['aq2'])
ni=(nb-na)/(nb+na)
flow=c['bv']-c['sv']; cf=np.cumsum(flow)
vol=c['bv']+c['sv']; cv=np.cumsum(vol)
def back(W):
    j=np.searchsorted(ts,ts-W,side='right')-1; return np.maximum(j,0)
def win(cs,W): return cs-cs[back(W)]
def lagmid(W): return mid-mid[back(W)]
# time since last mid change
chg=np.r_[True, np.diff(mid)!=0]
last=np.maximum.accumulate(np.where(chg,np.arange(len(ts)),0))
tsl=np.log1p((ts-ts[last])/1000.0)
# direction of last mid change
dmv=np.r_[0,np.diff(mid)]; lastdir=np.sign(dmv[last])
base=dict(qi=qi,qi3=qi**3,qi_sp2=qi*(sp>1),qi2=qi2,f100=np.tanh(win(cf,100_000)/300),f1s=np.tanh(win(cf,1_000_000)/1000),
          f10s=np.tanh(win(cf,10_000_000)/3000),dm1=lagmid(1_000_000),dm10=lagmid(10_000_000),dm60=lagmid(60_000_000),
          half=(sp%2==1)*np.sign(qi))
extra=dict(qid=qid,ni=ni,f300=np.tanh(win(cf,300_000)/500),f3s=np.tanh(win(cf,3_000_000)/2000),
           v1s=np.log1p(win(cv,1_000_000)),tsl=tsl,lastdir=lastdir,lastdir_tsl=lastdir/(1+tsl),
           qi_f1s=qi*np.tanh(win(cf,1_000_000)/1000),sp2=(sp>1)*1.0,lbq=np.log1p(bq),laq=np.log1p(aq),
           dm100=lagmid(100_000),dm300=lagmid(300_000))
b0=np.searchsorted(ts,ts+5000,side='right')-1
y=mid[np.searchsorted(ts,ts+1_005_000,side='right')-1]-mid[b0]
tr=ts<4_740_000_000; te=ts>=4_800_000_000
def lin(F):
    X=np.column_stack([np.ones(len(ts))]+list(F.values()))
    beta=np.linalg.lstsq(X[tr],y[tr],rcond=None)[0]; p=X@beta
    return 1-((y[te]-p[te])**2).mean()/y[te].var(), beta, p
r_base,_,_=lin(base)
allf=dict(base); allf.update(extra)
r_all,beta,_=lin(allf)
print('linear base R2 %.4f  linear +extra R2 %.4f'%(r_base,r_all))
print(dict(zip(['c']+list(allf),np.round(beta,4))))
from sklearn.ensemble import HistGradientBoostingRegressor
X=np.column_stack(list(allf.values()))
idx=np.nonzero(tr)[0][::4]
t0=time.time()
m=HistGradientBoostingRegressor(max_iter=200,max_depth=5,learning_rate=0.1,min_samples_leaf=200).fit(X[idx],y[idx])
p=m.predict(X[te]); print('HGB R2 %.4f (%.0fs)'%(1-((y[te]-p)**2).mean()/y[te].var(), time.time()-t0))
