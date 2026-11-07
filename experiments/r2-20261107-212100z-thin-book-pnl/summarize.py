"""Check protocol/source identity, paired folds and the fixed economic decision."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WINDOWS = [[1350000041,1800000032],[1800000032,2250000024],
           [2250000024,2700000016],[2700000016,3150000008],[3150000008,3600000000]]


def main():
    configs = json.loads((ROOT/'configs.json').read_text())
    loaded = {}
    for cfg in configs:
        name=cfg['name']
        receipt=json.loads((ROOT/'receipts'/f'{name}.json').read_text())
        assert receipt['state']=='accepted'
        assert receipt['sha256']==cfg['sha256']==hashlib.sha256((ROOT/cfg['source']).read_bytes()).hexdigest()
        outcome=json.loads((ROOT/'results'/f'{name}.json').read_text())['outcome']
        assert outcome['status']=='completed' and outcome['exit_code']==0
        assert outcome['backend']=='simulator._engine_native'
        assert [f['validation'] for f in outcome['folds']]==WINDOWS
        loaded[name]=outcome
    baseline=loaded['baseline']
    assert loaded['disabled_parity']['metrics']==baseline['metrics']
    assert [f['metrics'] for f in loaded['disabled_parity']['folds']]==[f['metrics'] for f in baseline['folds']]
    rows=[]
    for cfg in configs:
        name=cfg['name'];result=loaded[name]
        assert result['execution_config']==baseline['execution_config']
        deltas=[a['metrics']['pnl']-b['metrics']['pnl'] for a,b in zip(result['folds'],baseline['folds'])]
        total=sum(f['metrics']['pnl'] for f in result['folds'])
        assert abs(total-result['metrics']['pnl'])<1e-7
        gain=total-baseline['metrics']['pnl']
        penalty=result['metrics']['breach_penalty']
        rows.append(dict(name=name,params=cfg['params'],pnl=total,gain=gain,
                         gain_fraction=gain/baseline['metrics']['pnl'],paired_deltas=deltas,
                         paired_wins=sum(v>0 for v in deltas),penalty=penalty,
                         initial_criteria=bool(gain>=2000 and gain/baseline['metrics']['pnl']>=.03
                                               and sum(v>0 for v in deltas)>=3
                                               and penalty<=baseline['metrics']['breach_penalty']+2000)))
    output=dict(parity='exact on every metric in every fold', rows=rows,
                qualifying_before_neighbor_and_random=[r['name'] for r in rows if r['initial_criteria']],
                decision='no_promotion' if not any(r['initial_criteria'] for r in rows) else 'review_robustness')
    (ROOT/'results/summary.json').write_text(json.dumps(output,indent=2)+'\n')
    for r in rows:
        print(r['name'],r['pnl'],'gain',r['gain'],'wins',r['paired_wins'])
    print(output['decision'])


if __name__=='__main__':
    main()
