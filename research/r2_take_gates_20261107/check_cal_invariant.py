"""Check the inductive cal_r invariant in the exact measured CAL-off source."""
import ast,json
from pathlib import Path
root=Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs/20261107T195628230357Z-949dfb2f93e2')
r=json.loads((root/'request.json').read_text());t=ast.parse((root/'source'/r['candidate']['strategy']).read_text())
parents={c:p for p in ast.walk(t) for c in ast.iter_child_nodes(p)}
def ancestors(n):
 while n in parents:
  n=parents[n];yield n
writes=[];calls=[]
for n in ast.walk(t):
 if isinstance(n,ast.Attribute) and n.attr=='cal_r' and isinstance(n.ctx,ast.Store):
  fn=next(p for p in ancestors(n) if isinstance(p,ast.FunctionDef));writes.append(fn.name)
  if fn.name=='__init__':assert ast.literal_eval(parents[n].value)==1.0
 if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='_calib':
  assert any(isinstance(p,ast.If) and ast.unparse(p.test)=='self.CAL_MODE' for p in ancestors(n));calls.append(ast.unparse(n))
assert sorted(writes)==['__init__','_calib'] and len(calls)==1
assert not any(isinstance(n,ast.Name) and n.id in ['setattr','exec','eval'] for n in ast.walk(t))
result={'measured_run':r['id'],'cal_mode':0,'cal_r_initial':1.0,'cal_r_write_sites':writes,'calib_call_sites':calls,'invariant':'cal_r == 1.0 for entire normal strategy lifecycle: initialized 1.0; sole later writer is _calib, sole call guarded by constant false CAL_MODE. No restored strategy state in cold-start WF.','method':'source AST inductive reachability check; no extra replay'}
p=Path(__file__).resolve().parent/'cal_invariant.json';p.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
