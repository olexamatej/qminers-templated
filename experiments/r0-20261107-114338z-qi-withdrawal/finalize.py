"""Summarize existing immutable evidence. Does not run a simulator or read tape."""
import ast
import json
from pathlib import Path
import shutil
import research as r
P=Path(__file__).resolve().parent
names=['train-fit','train-baseline','train-off','train-pair1','train-pair2','train-pair3']
rows=[]
for name in names:
 d=P/'runs'/name
 result=json.loads((d/'result.json').read_text());status=json.loads((d/'status.json').read_text());diag=json.loads((d/'diagnostics.json').read_text())
 rows.append(dict(run=name,**result,runtime_s=status['elapsed_s'],diagnostics=diag,snapshot_sha256=r.sha(d/'strategy.py')))
selected=json.loads((P/'selection.json').read_text());winner=selected['winner']
assert winner==max(range(3),key=lambda i:rows[i+3]['pnl'])+1
shutil.copyfile(P/'candidate.py',P/'strategy.py')
r.dump(P/'results-summary.json',dict(status='completed',decision='archive/inconclusive',implementation='technically ready',
   economic_validation='validation1 and validation2 NOT RUN; stopped by user priority change; final NEVER RUN',
   train_selected=selected,rows=rows,final_source_sha256=r.sha(P/'strategy.py')))
source=(P/'strategy.py').read_text();tree=ast.parse(source)
classes=[n for n in tree.body if isinstance(n,ast.ClassDef)]
r.dump(P/'technical-checks.json',dict(bytes=len(source.encode()),classes=[n.name for n in classes],
  imports=[ast.unparse(n) for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom))],
  final_source_sha256=r.sha(P/'strategy.py'),candidate_sha256=r.sha(P/'candidate.py'),
  standalone='no local helper imports; no-argument constructor; one BaseStrategy subclass',
  caveat='static checks and local simulator tests; not server sandbox acceptance'))
header='| Run | PnL | Delta vs off | Penalty | Fills/volume | Final I | TW abs I | Max abs I | CLI seconds | 50/250/1000ms markout |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |\n'
lines=[]
for x in rows:
 d=x['diagnostics'];inventory=d.get('inventory',{}); marks='/'.join(f"{m['mean_ticks']:.4f}" if m['mean_ticks'] is not None else 'NA' for m in d['markouts'])
 delta=x['pnl']-rows[1]['pnl'] if x['run']!='train-fit' else None
 lines.append(f"| [{x['run']}](runs/{x['run']}/result.json) | {x['pnl']:.0f} | {delta if delta is not None else '—'} | {x['breach_penalty']:.0f} | {x['fills']}/{x['traded_volume']} | {x['inventory']} | {inventory.get('time_weighted_abs',0):.2f} | {inventory.get('max_abs',0)} | {x['runtime_s']:.2f} | {marks} |")
(P/'run-table.md').write_text(header+'\n'.join(lines)+'\n')
print((P/'run-table.md').read_text());print('selected',winner,'finalsha',r.sha(P/'strategy.py'))
