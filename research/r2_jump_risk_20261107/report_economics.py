"""Always report continuous full-tape PnL separately from reset walk-forward PnL."""
import json
from pathlib import Path

EVIDENCE=Path('experiments/evidence/r2-jump-risk')


def summarize(name, mapping, outcome, manifest, authorization):
    folds=[{'fold':f['fold'],'interval_us':f['validation'],'pnl':f['metrics']['pnl'],
            'account_mode':'independent-reset-replay','measurement':'standalone-section-replay'}
           for f in outcome['folds']]
    total=sum(f['pnl'] for f in folds)
    if abs(total-outcome['metrics']['pnl'])>1e-6:
        raise ValueError('Walk-forward aggregate does not equal its fold results')
    return {'policy':name,'dataset_sha256':manifest['id'],
            'strategy_upload_sha256':mapping['upload_sha256'],'wf_run':mapping['run'],
            'full_tape':{'status':'unavailable','pnl':None,
                         'interval_us':[manifest['first_us'],manifest['last_us']+1],
                         'account_mode':'one-continuous-replay','measurement':'final-net-pnl-from-one-account',
                         'reason':'Verified remote API supports only five train expanding folds; no documented continuous/full replay mode.',
                         'authorization':'full-public-r2-user-exception-20261107',
                         'planned_fit':authorization['planned_full_replay_fit'],
                         'independent_holdout':False},
            'measured_segment':{'status':'completed-http-summary','protocol':'expanding-walk-forward-v1',
                                'interval_us':[folds[0]['interval_us'][0],folds[-1]['interval_us'][1]],
                                'account_mode':'independent-reset-per-fold','aggregate_pnl':total,
                                'aggregate_is_continuous_pnl':False,'folds':folds,
                                'fit':'hb25-ols-v1 causal expanding prefix before each scored window'},
            'comparison_baseline':'baseline','provenance':'HTTP-client-receipt; original worker fit/build archive unavailable'}


def main():
    mapping=json.loads((EVIDENCE/'remote-map.json').read_text())
    authorization=json.loads((EVIDENCE/'full-tape-authorization.json').read_text())
    manifest=json.loads(Path('experiments/datasets/'+authorization['dataset_sha256']+'.json').read_text())
    result={}
    for name,record in mapping.items():
        outcome=json.loads(Path(record['outcome']).read_text())
        result[name]=summarize(name,record,outcome,manifest,authorization)
    (EVIDENCE/'economic-summary-v2.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({name:{'full_tape_pnl':r['full_tape']['pnl'],
                           'full_tape_status':r['full_tape']['status'],
                           'wf_aggregate_pnl':r['measured_segment']['aggregate_pnl']}
                      for name,r in result.items()},indent=2))


if __name__=='__main__':
    main()
