from pathlib import Path
import json,sys
id=sys.argv[1];d=Path('/tmp/qminers-'+id)/'experiments'/id;sys.path.insert(0,str(d));import harness as h
entries=[]
for tau in [0,50000,250000,1000000]:
 source=d/(f'candidate-tau{tau}.py' if tau else 'off-tau250000.py')
 run=h.run(d/'split-plan.json','train',source,d/'runs',baseline=entries[0]['run'] if entries else None)
 row=dict(tau=tau,role='candidate' if tau else 'off',run=str(run),**h.summarize(run));entries.append(row)
 h.dump(d/'train-trials.json',entries);print(json.dumps(row),flush=True)
choice=max(entries[1:],key=lambda r:(r['pnl'],-r['tau']))
h.dump(d/'selection.json',dict(tau=choice['tau'],soft=25,source=str(d/f"candidate-tau{choice['tau']}.py"),source_sha256=h.sha(d/f"candidate-tau{choice['tau']}.py"),basis='highest train PnL; tie smaller tau',train_run=choice['run'],all_trials=entries))
