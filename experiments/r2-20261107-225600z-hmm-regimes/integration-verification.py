import importlib.util
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,'/home/dev/projects/personal/qminers-templated')
root=Path('/tmp/qminers-hmm-regimes/experiments/r2-20261107-225600z-hmm-regimes')
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
t=load(root/'training.py','hmm_training_verified')
cache=np.load('/tmp/ifj-insert-information-diagnostic/prefix.npz')
data=t.prepare_data(cache['rec'],cache['mids'],t.baseline_constants((root/'baseline.py').read_text()))
models=json.loads((root/'fit/models.json').read_text())
checks=[]
for name,model in models.items():
    cls=load(Path('/tmp/qminers-hmm-ready-20261107')/(name+'.py'),'actual_'+name).InsertFairMM
    s=cls();values=[];preds=[]
    for row,p in zip(cache['rec'],data['pred']):
        preds.append(s._hmm_prediction(int(row[0]),row[5:],row[2],row[3],row[4],float(p)))
        values.append(s.hmm_posterior.copy())
    prior=np.array(model['occupancy'] if model['iid'] else model['prior'])
    q,_,_,_=t.forward_filter(data['z'][:,model['dims']],np.array(model['means']),np.array(model['vars']),np.array(model['transition']),prior,model['iid'],np.array(model['occupancy']))
    error=float(np.max(np.abs(q-np.array(values))))
    assert error<1e-9,(name,error)
    if model['hard']:
        decision=np.eye(model['n_states'])[q.argmax(axis=1)]
    else:decision=q
    pred=data['pred']+np.sum(decision*(np.array(model['calibration_a'])+(np.array(model['calibration_b'])-1)*data['pred'][:,None]),axis=1)
    pred=np.clip(pred,-6,6)
    pred[data['times']-data['times'][0]<60000000]=data['pred'][data['times']-data['times'][0]<60000000]
    pe=float(np.max(np.abs(pred-np.array(preds))))
    assert pe<1e-9,(name,pe)
    checks.append({'variant':name,'rows':len(q),'max_posterior_difference':error,'max_prediction_difference':pe})
out={'actual_fitted_model_offline_runtime_checks':checks,'all_pass':True,'no_scored_fold_inputs':True,'last_label_end_us':float(data['label_ends'].max()),'note':'IID reference starts with occupancy to match runtime; initial pre-warmup observation does not enter calibration.'}
(root/'integration-verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'all_pass':True,'variants':len(checks),'rows_per_variant':len(data['times']),'max_posterior_difference':max(x['max_posterior_difference'] for x in checks)},indent=2))
