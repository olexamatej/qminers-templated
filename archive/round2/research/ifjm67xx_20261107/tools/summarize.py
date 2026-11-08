"""Read-only interpretation of immutable HTTP receipts; no selection on full-tape outcomes."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[3];C=R/'research/ifjm67xx_20261107'

def records():
    rows=[]
    for manifest in ['manifest.json','manifest-wave2.json']:
        for r in json.loads((C/manifest).read_text())['candidates']:
            p=C/'remote'/f"{r['name']}.json"
            if not p.exists():continue
            d=json.loads(p.read_text());o=d.get('response',{}).get('outcome',{})
            row={**r,'job':d.get('job'),'run':d.get('response',{}).get('run'),'status':o.get('status','pending'),'metrics':o.get('metrics',{}),'folds':[f['metrics'] for f in o.get('folds',[])]}
            rows.append(row)
    return rows

def rank():
    rows=records();base=next(r for r in rows if r['role']=='baseline');b=base['metrics']
    for r in rows:
        if r['status']!='completed':continue
        m=r['metrics'];r['delta_pnl']=m['pnl']-b['pnl'];r['pnl_per_lot']=m['pnl']/m['traded_volume'] if m['traded_volume'] else None
        r['paired_wins']=sum(f['pnl']>bf['pnl'] for f,bf in zip(r['folds'],base['folds']))
        r['positive_folds']=sum(f['pnl']>0 for f in r['folds'])
        r['qualifies']=m['pnl']>=1.02*b['pnl'] and r['paired_wins']>=4 and r['positive_folds']==5 and m['breach_penalty']<=b['breach_penalty']+250 and m['drawdown_sampled']<=1.15*b['drawdown_sampled']
    return rows

if __name__=='__main__':
 rows=rank();(C/'ranking.json').write_text(json.dumps(rows,indent=2)+'\n')
 for t in ['6701','6702','6703']:
  rs=sorted([r for r in rows if r['track']==t and r['role']=='candidate' and r['status']=='completed'],key=lambda r:r['metrics']['pnl'],reverse=True)
  for r in rs[:3]:print(t,r['name'],r['metrics']['pnl'],r['delta_pnl'],r['paired_wins'],r['qualifies'])
