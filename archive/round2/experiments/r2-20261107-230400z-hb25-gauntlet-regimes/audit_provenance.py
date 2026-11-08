"""Audit literal equality against retained Git evidence; does not read market data."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
REF='c56823e4469b73583b45315204eb4f19d03add75'
FIT='experiments/r2-20261107-202500z-hb5-vol-extension/results/train_fit/fit.json'
source=(ROOT/'research/ifj_fast_gauntlet_20261107/baseline_hb25.py').read_bytes()
assert hashlib.sha256(source).hexdigest()=='80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da'
constants={n.targets[0].id:ast.literal_eval(n.value) for n in ast.walk(ast.parse(source)) if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('COEF_HB','INTERCEPT_HB')}
raw=subprocess.check_output(['git','show',REF+':'+FIT]); fit=json.loads(raw)
assert list(constants['COEF_HB'])==fit['coef']
assert constants['INTERCEPT_HB']==fit['intercept']
(D/'hb25-fit-source.json').write_bytes(raw)
last_label=fit['last_training_us']+fit['label_end_us']
assert last_label>1350000041
result={'source_sha256':hashlib.sha256(source).hexdigest(),'evidence_commit':REF,'evidence_path':FIT,'evidence_sha256':hashlib.sha256(raw).hexdigest(),'all_25_coefficients_exact':True,'intercept_exact':True,'training_window':fit['fold']['training'],'last_training_us':fit['last_training_us'],'label_end_offset_us':fit['label_end_us'],'last_label_support_us':last_label,'training_rows':fit['training_rows'],'first_scored_fold_start_us':1350000041,'availability_at_1350000000_valid':False,'corrected_economic_runs':[],'verdict':'Blocked: frozen HB25 weights use essentially all locked train. Exact model cannot support causal five-fold scoring beginning at 1350s; no replacement timestamp or refit invented.'}
(D/'provenance-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
