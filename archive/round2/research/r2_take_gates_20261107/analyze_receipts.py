"""Read immutable leader receipts; validate matched ablation inputs and emit all results."""
import ast,csv,hashlib,json
from pathlib import Path
ROOT=Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
OUT=Path(__file__).resolve().parent
BASE='20261107T193230405380Z-56e89ae94031'
RUNS={'cal0':'20261107T195628230357Z-949dfb2f93e2','oppq0':'20261107T195628235477Z-9c3748aa9b77','tsl0':'20261107T195628249786Z-b97c04caa0f2'}
def read(run,name):return json.loads((ROOT/'experiments/runs'/run/name).read_text())
def tree(req,run):
 p=ROOT/'experiments/runs'/run/'source'/req['candidate']['strategy']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==req['candidate']['source_sha256'][req['candidate']['strategy']]
 return ast.parse(p.read_text())
breq=read(BASE,'request.json'); bout=read(BASE,'evaluation_result.json');bt=tree(breq,BASE)
rows=[]; evidence={}
for name,run in RUNS.items():
 req=read(run,'request.json');out=read(run,'evaluation_result.json');t=tree(req,run)
 for key in ['evaluation','segment','dataset','expected_backend','timeout_seconds']:
  assert req[key]==breq[key],key
 assert out['execution_config']==bout['execution_config'];assert out['completed_folds']==5
 changes=[]
 for a,b in zip(ast.walk(bt),ast.walk(t)):
  if ast.dump(a)!=ast.dump(b) and isinstance(a,ast.Assign) and isinstance(b,ast.Assign) and isinstance(a.targets[0],ast.Name):changes.append((a.targets[0].id,ast.unparse(a.value),ast.unparse(b.value)))
 expected={'cal0':'CAL_MODE','oppq0':'OPPQ_LO','tsl0':'TSL_MIN_US'}[name]
 assert len(changes)==1 and changes[0][0]==expected and changes[0][2]=='0',changes
 # Normalize exactly the authorized class constant; all remaining AST must match.
 for a in ast.walk(t):
  if isinstance(a,ast.Assign) and isinstance(a.targets[0],ast.Name) and a.targets[0].id==expected:
   a.value=next(b.value for b in ast.walk(bt) if isinstance(b,ast.Assign) and isinstance(b.targets[0],ast.Name) and b.targets[0].id==expected)
 assert ast.dump(t)==ast.dump(bt)
 hashes=req['candidate']['source_sha256'];bh=breq['candidate']['source_sha256']
 assert all(hashes[k]==v for k,v in bh.items() if k!=breq['candidate']['strategy'])
 m=out['metrics'];bm=bout['metrics'];ds=[round(f['metrics']['pnl']-b['metrics']['pnl'],2) for f,b in zip(out['folds'],bout['folds'])]
 row={'variant':name,'run':run,'pnl':m['pnl'],'delta_pnl':round(m['pnl']-bm['pnl'],2),'fold_deltas':str(ds),'penalty':m['breach_penalty'],'delta_penalty':round(m['breach_penalty']-bm['breach_penalty'],2),'fills':m['fills'],'lots':m['traded_volume'],'delta_fills':m['fills']-bm['fills'],'delta_lots':m['traded_volume']-bm['traded_volume'],'worst_fold':m['worst_fold_pnl'],'drawdown_sampled':m['drawdown_sampled'],'wins':sum(d>0 for d in ds),'runtime_seconds':read(run,'outcome.json')['runtime_seconds']}
 rows.append(row);evidence[name]={'changes':changes,'matched_plan':req['evaluation']['plan_sha256'],'all_other_source_hashes_match':True,'all_other_strategy_ast_matches':True}
with (OUT/'results.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(OUT/'receipt_checks.json').write_text(json.dumps(evidence,indent=2))
print(json.dumps(rows,indent=2))
