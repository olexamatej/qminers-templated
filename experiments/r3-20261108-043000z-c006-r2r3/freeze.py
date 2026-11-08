"""Freeze full-train HB25 weights before the explicitly requested validation."""
import ast
import json
from pathlib import Path
from types import SimpleNamespace
from experiment_tools import hb25, hb25_history
from experiment_tools.store import digest
from experiment_tools.time_splits import Fold

OUT = Path('experiments/r3-20261108-043000z-c006-r2r3')
CACHE = Path('logs/c006-r2r3-training/r3-final')
DATA = Path('data/snapshots/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.csv')
hb25.prepare(DATA, CACHE, 3600000000, all_trades=True)
f = Fold('final-train-fit', 1, ((1095, 3600000000),), (3600000000, 4800000000))
artifact = str(OUT/'r2-hb25-history.json')
candidate = SimpleNamespace(artifacts=[artifact],source_sha256={artifact:digest(Path(artifact))})
for name in ['control','r2r3']:
    target=OUT/('fit-final-'+name); target.mkdir(exist_ok=False)
    fitted=(hb25_history.fit(f,CACHE,target,hb25_history.history(candidate)) if name=='r2r3'
            else hb25.fit(f,CACHE,target))
    source=(OUT/'strategy.py').read_text()
    replacements=[]
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in ('COEF','INTERCEPT'):
                    value=tuple(fitted['coef']) if t.id=='COEF' else fitted['intercept']
                    replacements.append((node.lineno-1,node.end_lineno,'    '+t.id+' = '+repr(value)+'\n'))
    lines=source.splitlines(keepends=True)
    for lo,hi,value in sorted(replacements,reverse=True): lines[lo:hi]=[value]
    path=OUT/('c006_'+name+'_submit.py')
    path.write_text('# Frozen HB25 fit: '+name+'; R3 train only; FV/residual overlays inherited.\n'+''.join(lines))
    config={'candidate':'r3-20261108-043000z-c006-r2r3-final-'+name,
      'hypothesis_revision':'r3-20261108-043000z-c006-r2r3-r1',
      'dataset':'1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15',
      'strategy':str(path),'params':{},'seed':0,
      'artifacts':[str(target/'fit.json')] + ([artifact] if name=='r2r3' else [])}
    (OUT/('final-'+name+'.json')).write_text(json.dumps(config,indent=2)+'\n')
    print(name,digest(path),fitted['training_rows'],flush=True)
