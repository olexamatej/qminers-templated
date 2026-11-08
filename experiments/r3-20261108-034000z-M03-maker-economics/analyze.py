"""Matched full-policy PnL, exact OFF parity and conservative paired blocks."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from experiment_tools.store import Store
from experiment_tools.workflow import compare,comparison_table
from experiment_tools.paired import paired,table

def save(path,obj):path.write_text(json.dumps(obj,indent=2)+'\n')

def main():
 records={label:json.loads((HERE/(label+('-v2-result.json' if label in ('M01','M02') else '-result.json'))).read_text()) for label in ('parent','M00','M01','M02')}
 for r in records.values():assert r['outcome']['status']=='completed'
 parent=records['parent'];base=parent['run'];store=Store(ROOT)
 control=records['M00']
 parity=all(a['metrics']==b['metrics'] and a['output_sha256']==b['output_sha256'] for a,b in zip(parent['outcome']['folds'],control['outcome']['folds'],strict=True))
 if not parity:raise ValueError('OFF failed exact fold metric/curve parity; do not interpret variants')
 comparison=compare(store,[r['run'] for k,r in records.items() if k!='parent'],base)
 save(HERE/'comparison.json',comparison)
 lines=[comparison_table(comparison),'\nOFF exact fold metrics and PnL curves: PASS.'];rows=[]
 maxdd=lambda r:max(f['metrics']['drawdown_sampled'] for f in r['outcome']['folds'])
 for label in ('M00','M01','M02'):
  r=records[label];stats=paired(store,r['run'],base);save(HERE/(label+'-paired.json'),stats);lines.append('\n'+label+'\n'+table(stats))
  m=r['outcome']['metrics'];b=parent['outcome']['metrics'];gain=m['pnl']-b['pnl'];pct=100*gain/abs(b['pnl']);wins=sum(f['delta_pnl']>0 for f in stats['folds'])
  rows.append(dict(policy=label,run=r['run'],pnl=m['pnl'],delta=gain,pct=pct,t=stats['t'],ci95=stats['ci95'],wins=wins,penalty=m['breach_penalty'],max_fold_dd=maxdd(r),delta_without_top3=stats['delta_without_3_largest_blocks'],pass_numeric=pct>=2 and (stats['t'] or 0)>=2 and wins>=3 and m['breach_penalty']<=b['breach_penalty'] and maxdd(r)<=maxdd(parent)))
 reversal=paired(store,records['M01']['run'],records['M02']['run']);save(HERE/'selector-vs-reverse.json',reversal)
 summary=dict(status='completed',off_exact_parity=parity,parent_run=base,parent_pnl=parent['outcome']['metrics']['pnl'],parent_penalty=parent['outcome']['metrics']['breach_penalty'],parent_max_fold_dd=maxdd(parent),rows=rows,selector_vs_reverse=reversal,decision='review concentration before any promotion' if rows[1]['pass_numeric'] else 'archive economic selector; no demonstrated contribution')
 save(HERE/'summary.json',summary);(HERE/'SCREEN.md').write_text('\n'.join(lines)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='selector_vs_reverse'},indent=2))
if __name__=='__main__':main()
