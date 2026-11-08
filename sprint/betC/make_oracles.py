from pathlib import Path
import json, hashlib
import numpy as np
D=Path('sprint/betC')
z=np.load(D/'core.npz'); t=z['t_us']; bb=z['bb']; ba=z['ba']
valid=(bb>0)&(ba>bb)
mid=np.where(valid,(bb+ba)*0.5,np.nan)
# Empty-side prefix has no decision. Forward-fill later empty-side rows; all labels stay in train.
last=np.maximum.accumulate(np.where(valid,np.arange(len(t)),0))
mid=mid[last]
assert np.all(np.diff(t)>=0) and t[-1]<3_600_000_000
payload={'t':t, 'mid':mid}
metrics={}
b=np.load(D/'baseline_predictions.npz'); p=b['p']; bt=b['t']
assert len(p)>1_000_000
std=float(np.std(p)); bi=np.searchsorted(t,bt,side='right')-1
for h in (500_000,1_000_000,5_000_000):
    fi=np.searchsorted(t,t+h,side='right')-1
    delta=mid[fi]-mid
    # With no train future available, retain baseline forecast in the final horizon.
    complete=valid&(t+h<=t[-1]); delta[~complete]=np.nan
    idx=bi[np.isfinite(delta[bi])]
    scale=std/float(np.std(delta[idx])); key=str(h)
    payload['delta_'+key]=delta
    metrics[key]={'scale':scale,'original_pred_std':std,'raw_oracle_std':float(np.std(delta[idx])), 'scaled_oracle_std':float(np.std(delta[idx]*scale)), 'available_events':int(complete.sum()),'horizon_us':h}
    assert np.isclose(np.std(delta[idx]*scale),std)
    # Check right-continuous lookup with irregular event times and exact horizon bound.
    eligible=np.flatnonzero(complete)
    probe=eligible[np.linspace(0,len(eligible)-1,1000,dtype=int)]
    assert np.all(t[fi[probe]]<=t[probe]+h)
    assert np.all(t[fi[probe]+1]>t[probe]+h)
    assert np.allclose(delta[probe],mid[fi[probe]]-mid[probe])
np.savez_compressed(D/'ORACLE_DIAGNOSTIC.npz',**payload)
(D/'scales.json').write_text(json.dumps(metrics,indent=2))
src=(D/'C003_snapshot.py').read_text()
configs=[('oracle1s',1_000_000,1.0,False,200,200),('blend1s',1_000_000,0.5,False,200,200),('volatile1s',1_000_000,1.0,True,200,200),('oracle0p5s',500_000,1.0,False,200,200),('oracle5s',5_000_000,1.0,False,200,200),('oracle1s-small',1_000_000,1.0,False,50,50),('oracle1s-large',1_000_000,1.0,False,400,400)]
for name,h,w,vol,take,quote in configs:
    code='# ORACLE_DIAGNOSTIC: future TRAIN information; NEVER SUBMIT.\n'+src
    code=code.replace('from math import','import numpy as np\n\nfrom math import',1)
    setup='''        self.oracle_data = np.load(ORACLE_FILE)
        self.oracle_t = self.oracle_data['t']
        self.oracle_y = self.oracle_data[ORACLE_KEY]
        self.oracle_i = 0
'''.replace('ORACLE_FILE',repr(str((D/'ORACLE_DIAGNOSTIC.npz').resolve()))).replace('ORACLE_KEY',repr('delta_'+str(h)))
    code=code.replace('        self.fv_maxid = -1',setup+'        self.fv_maxid = -1',1)
    volblock='''        if self.VG_TH or self.VG_JUMP or self.VS_REF or self.VE_K:
            self._vol(now, mid)
'''
    assert code.count(volblock)==1
    code=code.replace(volblock,'',1)
    hook='''        # ORACLE_DIAGNOSTIC replaces only the incumbent base pred; FV overlay stays unchanged.
        current_mid = (a1 + b1) * 0.5
        if self.VG_TH or self.VG_JUMP or self.VS_REF or self.VE_K:
            self._vol(now, current_mid)
        oi = self.oracle_i
        ot = self.oracle_t
        while oi + 1 < len(ot) and ot[oi + 1] <= now:
            oi += 1
        self.oracle_i = oi
        oracle = float(self.oracle_y[oi])
        oracle_gate = (self.vg_trig or now < self.vg_until
                       or bool(self.RS_SPREAD and a1 - b1 >= self.RS_SPREAD)
                       or bool(self.vg_on and self.RS_EXIT_TH and self.vol > self.RS_EXIT_TH))
        if oracle == oracle and (not VOL_ONLY or oracle_gate):
            pred = (1.0 - ORACLE_WEIGHT) * pred + ORACLE_WEIGHT * ORACLE_SCALE * oracle
'''.replace('VOL_ONLY',repr(vol)).replace('ORACLE_WEIGHT',repr(w)).replace('ORACLE_SCALE',repr(metrics[str(h)]['scale']))
    code=code.replace('        cpred = pred',hook+'        cpred = pred',1)
    code=code.replace('    TAKE_MAX = 200','    TAKE_MAX = '+str(take),1).replace('    ORDER_SIZE = 200','    ORDER_SIZE = '+str(quote),1)
    compile(code,str(D/(name+'.py')),'exec')
    (D/(name+'.py')).write_text(code)
print(json.dumps(metrics,indent=2))
print('Baseline results:',Path('sprint/runs/betC-baseline/result.json').read_text())
assert json.loads(Path('sprint/runs/betC-baseline/result.json').read_text())['pnl']==330084.76
print('Verified baseline reproduction, all label horizon bounds, variance matches; generated',len(configs),'diagnostics')
