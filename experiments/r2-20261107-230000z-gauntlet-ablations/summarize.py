"""Verify completed run artifacts and retain exact paired comparison outputs."""
from pathlib import Path
import hashlib, json, subprocess, sys
P=Path(__file__).resolve().parent
R=P.parents[1]
names=[n for n in json.loads((P/'predeclared.json').read_text()) if (P/('run-'+n+'.stdout')).exists()]
rows=[]
for name in names:
    response=json.loads((P/('run-'+name+'.stdout')).read_text())
    rid=response['run']
    d=R/'experiments/runs'/rid
    o=json.loads((d/'outcome.json').read_text())
    request=json.loads((d/'request.json').read_text())
    assert o['status']=='completed' and o['completed_folds']==5 and o['backend']=='simulator._engine_native'
    assert request['evaluation']['scope']=='train-only' and request['evaluation']['fit']=='fixed'
    assert request['evaluation']['model_available_us']==1350000000
    assert request['attribution']['member']=='Dominik Huml'
    for fold in o['folds']:
        original=json.loads((d/'folds'/str(fold['fold'])/'result.json').read_text())
        for k,v in original.items():
            assert v==fold['metrics'][k], (name,k)
    assert sum(f['metrics']['pnl'] for f in o['folds'])==o['metrics']['pnl']
    row={'name':name,'run_id':rid,'source_sha256':hashlib.sha256((P/(name+'.py')).read_bytes()).hexdigest(), 'metrics':o['metrics'],'folds':o['folds'],'runtime_seconds':o['runtime_seconds']}
    rows.append(row)
baseline=rows[0]
assert baseline['source_sha256']=='e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e'
for row in rows[1:]:
    command=[sys.executable,str(R/'experiment.py'),'compare',row['run_id'],'--baseline',baseline['run_id'],'--json']
    result=subprocess.run(command,cwd=R,capture_output=True,text=True)
    (P/('compare-'+row['name']+'.json')).write_text(result.stdout)
    (P/('compare-'+row['name']+'.stderr')).write_text(result.stderr)
    assert result.returncode==0,result.stderr
    row['compare_command']=command
    row['delta']=row['metrics']['pnl']-baseline['metrics']['pnl']
    row['fold_deltas']=[f['metrics']['pnl']-b['metrics']['pnl'] for f,b in zip(row['folds'],baseline['folds'])]
    row['winning_folds']=sum(d>0 for d in row['fold_deltas'])
    row['passes_improvement_gate']=row['delta']>0 and row['winning_folds']>=4 and row['metrics']['breach_penalty']<=baseline['metrics']['breach_penalty'] and row['metrics']['drawdown_sampled']<=1.1*baseline['metrics']['drawdown_sampled']
verdict={'member':'Dominik Huml','model':'gpt-6-astra','reasoning_effort':'high','decision':'archive wrong-target evidence; source correction superseded this experiment','historical_181377_reproduced':baseline['metrics']['pnl']==181377,'coefficient_provenance':'Original [0,1350)s claim retained; extraction/fit mismatch unresolved; fixed model, no coefficient OOS refit claim.','verification':'6/6 synthetic consumer/property tests; completed native receipts checked against fold originals; all completed candidate compare calls accepted; take-only interrupted by source correction.','rows':rows}
(P/'verdict.json').write_text(json.dumps(verdict,indent=2)+'\n')
for row in rows: print(row['name'],row['run_id'],row['metrics'],row.get('fold_deltas'))
