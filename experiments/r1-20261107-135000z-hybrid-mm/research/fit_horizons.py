"""Fit the linear forecast at several horizons on train [0, END) and save strategy param dicts."""
import json, sys
import numpy as np
sys.argv=[sys.argv[0]]
exec(open(__file__.replace('fit_horizons.py','predict.py')).read().split("for h in [1_000_000")[0])
END=4_740_000_000
keys=['C0','C_QI','C_QI3','C_QISP2','C_QI2','C_F100','C_F1S','C_F10S','C_DM1','C_DM10','C_DM60','C_HALF']
out={}
X=np.column_stack([np.ones(len(ts)),F])
m=ts<END; te=ts>=4_800_000_000
for h in [100_000,250_000,500_000,1_000_000,2_000_000,5_000_000]:
    y,_=fut(h)
    beta=np.linalg.lstsq(X[m],y[m],rcond=None)[0]
    p=X@beta
    r2=1-((y[te]-p[te])**2).mean()/y[te].var()
    d=dict(zip(keys,[float(b) for b in beta])); d['C0']=0.0
    out[str(h)]=d
    print(h, 'test R2 %.3f'%r2, 'std pred %.3f'%p[te].std())
json.dump(out,open('experiments/r1-20261107-135000z-hybrid-mm/research/coef_horizons_fit0-4740s.json','w'),indent=1)
