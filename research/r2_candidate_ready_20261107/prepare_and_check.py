"""Reproduce the requested coefficient-only copy and local AST checks; no replay/submission."""
import ast,copy,hashlib,json,pathlib,shutil
L=pathlib.Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
O=pathlib.Path('research/r2_candidate_ready_20261107')
s=L/'experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py'
f=L/'experiments/runs/20261107T200914766696Z-cacbe697918a/folds/5/fit.json'
text=s.read_text(); fit=json.loads(f.read_text()); tree=ast.parse(text); lines=text.splitlines(keepends=True)
changes=[]
for n in ast.walk(tree):
 if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('COEF','INTERCEPT'):
  name=n.targets[0].id; val=tuple(fit['coef']) if name=='COEF' else fit['intercept']; changes.append((n.lineno-1,n.end_lineno,'    '+name+' = '+repr(val)+'\n'))
assert len(changes)==2
for a,b,v in sorted(changes,reverse=True): lines[a:b]=[v]
p=O/'candidate_vol21_r2fit.py'; p.write_text(''.join(lines))
def normalized(t):
 t=ast.parse(t)
 for n in ast.walk(t):
  if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('COEF','INTERCEPT'): n.value=ast.Constant(None)
 return ast.dump(t)
assert normalized(text)==normalized(p.read_text())
shutil.copyfile(s,O/'candidate_vol21_r1fixed.py'); shutil.copyfile(f,O/'fit.json')
report={}
for path in (O/'candidate_vol21_r1fixed.py',p):
 data=path.read_bytes(); t=ast.parse(data); compile(data,str(path),'exec'); errors=[]; imports=[]
 banned=set('os sys io pathlib socket subprocess threading importlib inspect gc open eval exec getattr type'.split())
 for n in ast.walk(t):
  if isinstance(n,(ast.Import,ast.ImportFrom)):
   mods=[a.name for a in n.names] if isinstance(n,ast.Import) else [n.module or '']; imports+=mods
   for m in mods:
    if m.split('.')[0] not in ('math','numpy','pandas','scipy','sklearn') and m not in ('simulator.models','simulator.strategy'): errors.append(f'import:{m}')
   if isinstance(n,ast.ImportFrom) and n.module=='simulator.strategy' and [a.name for a in n.names]!=['BaseStrategy']: errors.append('strategy import')
  names=[]
  if isinstance(n,ast.Name): names=[n.id]
  if isinstance(n,ast.Attribute): names=[n.attr]
  if isinstance(n,(ast.FunctionDef,ast.ClassDef)): names=[n.name]
  if isinstance(n,ast.alias): names=[n.name,n.asname or '']
  for name in names:
   if name in banned or ('__' in name and name!='__init__') or (isinstance(n,ast.Attribute) and name=='format'): errors.append(f'{n.lineno}:{name}')
 classes=[n for n in ast.walk(t) if isinstance(n,ast.ClassDef) and any(isinstance(b,ast.Name) and b.id=='BaseStrategy' for b in n.bases)]
 assert len(classes)==1 and len(data)<=1048576 and not errors,(path,errors)
 report[path.name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),imports=imports,errors=errors,classes=len(classes))
report['only_coef_intercept_changed']=True
report['math_allowance']='Restricted stdlib; math is not prohibited in supplied briefing; complete server allowlist unavailable. Strict scientific-only import interpretation would reject math.'
report['strict_user_import_list']={'status':'FAIL','reason':'math is outside the explicit import list; complete server stdlib allowlist unavailable.'}
(O/'static.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
