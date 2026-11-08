from pathlib import Path
from datetime import datetime,timezone
import json
import numpy as np
p=Path('sprint/betA');data=np.load(p/'observations.npz');rows=data['rows'];y=data['y1'];names=json.loads((p/'features.json').read_text())
train=(rows[:,0]>=10000000)&(rows[:,0]+5000000<1350000000)
test=(rows[:,0]>=1350000000)&(rows[:,0]+5000000<float(data['last_time']))
sets={'D':['deep100','deep500'],'DM':['deep100','deep500','mom1'],'DMR':['deep100','deep500','mom1','mom10'],'DV':['deep100','deep500','mom1','deep500_hot']}
base=(p/'strategy_base.py').read_text();grid=[];fits={}
for name,features in sets.items():
    idx=[names.index(n) for n in features];x=rows[:,[5+i for i in idx]]
    coef=np.linalg.solve(x[train].T@x[train]+10*np.eye(len(idx)),x[train].T@(y[train]-rows[train,1]))
    full=np.zeros(len(names));full[idx]=coef
    value=x[test]@coef
    fits[name]=dict(features=features,coef=coef.tolist(),full_coef=full.tolist(),oos_corr=float(np.corrcoef(value,y[test])[0,1]),residual_corr=float(np.corrcoef(value,y[test]-rows[test,1])[0,1]))
    for weight in (.5,1.):
        cfg=f'{name}-w{weight:g}'
        text=base.replace('    R3_ENABLED = False','    R3_ENABLED = True',1).replace('    R3_WEIGHT = 1.0',f'    R3_WEIGHT = {weight}',1).replace('    R3_COEF = (0.0,) * 17',f'    R3_COEF = {tuple(full.tolist())}',1)
        (p/f'{cfg}.py').write_text(text)
        grid.append(dict(cfg=cfg,feature_set=name,features=features,weight=weight))
record=dict(frozen_at=datetime.now(timezone.utc).isoformat(),attribution={'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'high'},hypothesis='R3 deep insertion repricing and short momentum add information beyond unchanged C003 HB25 and filtered insert fair value.',mechanism='Add clipped prefix-fitted linear residual to pred; keep C003 execution and inventory rules.',baseline='sprint/lane2/both-w0.5-f1.py',fit_window_s=[0,1350],oos_screen_s=[1350,3600],last_fit_label_us=int(max(rows[train,0]+5000000)),target='mid(t+1s)-mid(t+5ms)',sampling_us=50000,ridge=10,grid=grid,acceptance='delta H1 > 0 and delta H2 > 0; report penalty; goal total >= +10%; lead runs WF')
(p/'grid.json').write_text(json.dumps(record,indent=2));(p/'fits.json').write_text(json.dumps(fits,indent=2))
print(json.dumps(fits,indent=2));print('FIXED',len(grid),'configurations',record['frozen_at'])
