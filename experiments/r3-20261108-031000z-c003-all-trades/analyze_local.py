"""Compare the frozen local native runs with original worker provenance and curves."""
import json
from pathlib import Path
from experiment_tools.store import Store
from experiment_tools.workflow import compare,comparison_table
from experiment_tools.paired import paired,table
ROOT=Path(__file__).resolve().parents[2]

def save(path,obj):path.write_text(json.dumps(obj,indent=2)+'\n')

def main():
 store=Store(ROOT)
 for name in ('r3-20261108-031000z-c003-all-trades','r3-20261108-031001z-c006-all-trades'):
  d=ROOT/'experiments'/name
  b,c=[json.loads((d/('local-'+s+'.json')).read_text()) for s in ('baseline','on')]
  assert b['outcome']['status']==c['outcome']['status']=='completed'
  comparison=compare(store,[c['run']],b['run']);stats=paired(store,c['run'],b['run'])
  save(d/'local-compare.json',comparison);save(d/'local-paired.json',stats)
  (d/'local-screen.md').write_text(comparison_table(comparison)+'\n\n'+table(stats)+'\n')
  bm,cm=[r['outcome']['metrics'] for r in (b,c)]
  maxdd=lambda r:max(f['metrics']['drawdown_sampled'] for f in r['outcome']['folds'])
  gain=cm['pnl']-bm['pnl'];pct=100*gain/abs(bm['pnl'])
  remote=json.loads((d/'baseline-result.json').read_text())
  control=all(a['metrics']==z['metrics'] and a['output_sha256']==z['output_sha256'] for a,z in zip(remote['outcome']['folds'],b['outcome']['folds'],strict=True))
  summary=json.loads((d/'summary.json').read_text())
  summary['local']={'baseline':b['run'],'corrected':c['run'],'baseline_pnl':bm['pnl'],'corrected_pnl':cm['pnl'],'delta_pnl':gain,'delta_pct':pct,'paired_t':stats['t'],'ci95':stats['ci95'],'baseline_penalty':bm['breach_penalty'],'corrected_penalty':cm['breach_penalty'],'baseline_max_fold_dd':maxdd(b),'corrected_max_fold_dd':maxdd(c),'wins':sum(f['delta_pnl']>0 for f in stats['folds']),'remote_baseline_exact_fold_metrics_curve_hash_parity':control,'screen_pass':pct>=2 and (stats['t'] or 0)>=2 and cm['breach_penalty']<=bm['breach_penalty'] and maxdd(c)<=maxdd(b)}
  summary['status']='completed-local';save(d/'summary.json',summary)
  print(name,json.dumps(summary['local']),flush=True)
if __name__=='__main__':main()
