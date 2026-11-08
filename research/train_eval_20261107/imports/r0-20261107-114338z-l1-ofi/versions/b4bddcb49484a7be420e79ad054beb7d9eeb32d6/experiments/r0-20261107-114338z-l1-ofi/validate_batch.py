from pathlib import Path
import sys,json
id,window=sys.argv[1:3];d=Path('/tmp/qminers-'+id)/'experiments'/id;sys.path.insert(0,str(d));sys.path.insert(0,str(d.parents[1]));import harness as h;import research
sel=json.loads((d/'selection.json').read_text());tau=sel['tau'];rows=[]
for role,source in [('off',d/f'off-tau{tau}.py'),('candidate',d/'strategy.py')]:
 run=h.run(d/'split-plan.json',window,source,d/'runs',baseline=rows[0]['run'] if rows else None)
 row=dict(role=role,run=str(run),**h.summarize(run));rows.append(row);h.dump(d/(window+'-trials.json'),rows);print(window,json.dumps(row),flush=True)
comparison=h.compare(rows[0]['run'],rows[1]['run']);h.dump(d/(window+'-comparison.json'),comparison)
for row in rows:
 diag=research.observe(row['run']);print(window,row['role'],'DIAGNOSTICS',json.dumps(diag),flush=True)
