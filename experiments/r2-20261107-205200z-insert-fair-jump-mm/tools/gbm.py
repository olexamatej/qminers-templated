import numpy as np, time
from sklearn.ensemble import HistGradientBoostingRegressor
z=np.load('featx.npz'); G=z['G']; y=z['y']; X=z['X']; names=list(z['names'])
H=0.5
tr=(G<1350-H); wf=(G>=1350)&(G<3600-H); late=(G>=3600)
yc=np.clip(y,-15,15)
for depth,iters,lr in ((3,200,0.05),(4,300,0.05),(6,300,0.05)):
    t0=time.time()
    m=HistGradientBoostingRegressor(max_depth=depth,max_iter=iters,learning_rate=lr,min_samples_leaf=200,l2_regularization=1.0)
    m.fit(X[tr],yc[tr]); p=m.predict(X)
    out=[]
    for mm in (tr,wf,late):
        c=np.corrcoef(p[mm],y[mm])[0,1]; k=mm&(np.abs(p)>1.0); e=np.mean(np.sign(p[k])*y[k]) if k.any() else 0
        out.append(f'corr {c:.3f} n>1 {k.sum():5d} edge {e:.2f}')
    print(f'gbm d{depth} it{iters}: '+' | '.join(out), round(time.time()-t0,1),'s')
# train on [60,2700) to see if more data helps (eval on [2700,3600) and late)
tr2=(G<2700-H); wf2=(G>=2700)&(G<3600-H)
A=np.column_stack([X,np.ones(len(G))]); beta=np.linalg.lstsq(A[tr2],y[tr2],rcond=None)[0]; p=A@beta
print('OLS fit<2700: wf2 corr %.3f late %.3f'%(np.corrcoef(p[wf2],y[wf2])[0,1],np.corrcoef(p[late],y[late])[0,1]))
m=HistGradientBoostingRegressor(max_depth=4,max_iter=300,learning_rate=0.05,min_samples_leaf=200,l2_regularization=1.0).fit(X[tr2],yc[tr2]); p=m.predict(X)
print('GBM fit<2700: wf2 corr %.3f late %.3f'%(np.corrcoef(p[wf2],y[wf2])[0,1],np.corrcoef(p[late],y[late])[0,1]))
