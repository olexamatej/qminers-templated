"""Test OFI and nonlinear additions on top of the 25-feature model (train only, holdout = [4800,7200) s)."""
import numpy as np
src = open(__file__.replace('features3.py', 'features2.py')).read().split("b0=np.searchsorted")[0]
exec(src)
b,a=c['bid'],c['ask']
bp,ap=np.r_[b[0],b[:-1]],np.r_[a[0],a[:-1]]
bqp,aqp=np.r_[bq[0],bq[:-1]],np.r_[aq[0],aq[:-1]]
e=(np.where(b>=bp,bq,0)-np.where(b<=bp,bqp,0))-(np.where(a<=ap,aq,0)-np.where(a>=ap,aqp,0))
ce=np.cumsum(e)
feats=['qi','qi3','qi_sp2','qi2','f100','f1s','f10s','dm1','dm10','dm60','half','qid','ni','f300','f3s','v1s','tsl','lastdir','lastdir_tsl','qi_f1s','sp2','lbq','laq','dm100','dm300']
allf=dict(base); allf.update(extra)
b0=np.searchsorted(ts,ts+5000,side='right')-1
y=mid[np.searchsorted(ts,ts+1_005_000,side='right')-1]-mid[b0]
tr=ts+1_005_000<4_740_000_000; te=ts>=4_800_000_000
def fit(F):
    X=np.column_stack([np.ones(len(ts))]+F)
    beta=np.linalg.lstsq(X[tr],y[tr],rcond=None)[0]; p=X@beta
    return 1-((y[te]-p[te])**2).mean()/y[te].var(), beta
F0=[allf[k] for k in feats]
print('base25 %.4f'%fit(F0)[0])
add={'ofi100':np.tanh(win(ce,100_000)/500),'ofi1s':np.tanh(win(ce,1_000_000)/2000),'ofi10s':np.tanh(win(ce,10_000_000)/5000),
     'ni3':ni**3,'ni_sp2':ni*(sp>1),'ni_qi':ni*qi,'ni2':((c['nb']-c['na'])/(c['nb']+c['na']))*0}
for k in ['ofi100','ofi1s','ofi10s','ni3','ni_sp2','ni_qi']:
    print('+%s %.4f'%(k,fit(F0+[add[k]])[0]))
r,beta=fit(F0+[add[k] for k in ['ofi100','ofi1s','ofi10s','ni3','ni_sp2','ni_qi']])
print('+all %.4f'%r, np.round(beta[-6:],4))
