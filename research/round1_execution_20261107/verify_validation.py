"""Verify the fixed three-run cohort and apply its predeclared selection rule."""
import csv
import hashlib
import json
from pathlib import Path

base=Path('research/round1_execution_20261107')
frozen=json.loads((base/'validation.frozen.json').read_text())
routing=json.loads((base/'validation.routing.json').read_text())
runs={'C004':'20261107T132546744911Z-d11c187f0077','T20':'20261107T132546744718Z-3c04f438e125','no-trade':'20261107T132627241843Z-b9dea84bf065'}
rows=[]
for (label,run),f in zip(runs.items(),frozen['cohort']):
    d=Path('experiments/runs')/run
    req=json.loads((d/'request.json').read_text())
    out=json.loads((d/'outcome.json').read_text());m=out['metrics'];c=req['candidate']
    assert req['environment']==frozen['environment']
    assert {k:req['segment'][k] for k in ['name','start_us','end_us']}==frozen['split']
    assert req['dataset']['id']==frozen['dataset'] and req['account_mode']==frozen['account']
    assert c['params']==f['params'] and c['source_sha256'][c['strategy']]==f['strategy_sha256']
    assert out['measured_events']==882283 and out['execution_config']['order_accept_delay_ms']==5
    assert m['cash']+m['terminal_markout']-m['breach_penalty']==m['pnl']
    assert m['inventory']*m['mark_price']==m['terminal_markout']
    assert hashlib.sha256((d/'source'/c['strategy']).read_bytes()).hexdigest()==f['strategy_sha256']
    risk=json.loads((base/'decision-gate'/f'{label}-validation-risk.json').read_text()) if label!='no-trade' else None
    if label=='no-trade':
        assert all(m[k]==0 for k in ['cash','inventory','pnl','breach_penalty','fills','own_fill_events','traded_volume','terminal_markout','drawdown_sampled'])
        with (Path('logs/experiments')/run/'fills.csv').open() as stream:
            assert list(csv.DictReader(stream))==[]
        passed=out['status']=='completed' and out['exit_code']==0
    else:
        passed=(out['status']=='completed' and out['exit_code']==0 and m['breach_penalty']==0
                and risk['status']=='PASS' and risk['extrema']['buy_upper']<=20
                and risk['extrema']['sell_lower']>=-20 and m['pnl']>0
                and m['drawdown_sampled']<=250 and out['runtime_seconds']<=900)
    rows.append({'label':label,'candidate':c['candidate'],'run':run,'metrics':m,
                 'runtime_seconds':out['runtime_seconds'],'passes_frozen_rule':passed,
                 'risk_receipt':str(base/'decision-gate'/f'{label}-validation-risk.json') if risk else 'zero-fill control',
                 'strategy_sha256':f['strategy_sha256'],
                 'request_sha256':hashlib.sha256((d/'request.json').read_bytes()).hexdigest(),
                 'outcome_sha256':hashlib.sha256((d/'outcome.json').read_bytes()).hexdigest()})
assert rows[-1]['passes_frozen_rule']
passing=[r for r in rows[:-1] if r['passes_frozen_rule']]
passing.sort(key=lambda r:(-r['metrics']['pnl'],r['metrics']['drawdown_sampled'],r['label']!='T20'))
winner=passing[0] if passing else rows[-1]
decision={'status':'selected','selected_candidate':winner['candidate'],'selected_validation_run':winner['run'],
          'selection':'Exact frozen PnL ranking after risk/DD/penalty/runtime and zero-control gates. No parameter changes after validation.',
          'frozen_protocol_sha256':routing['frozen_protocol_sha256'],'routing_receipt':'validation.routing.json',
          'cohort':rows,'unique_validation_economic_configurations':3,
          'technical_failed_attempts':['20261107T132352431286Z-14cf355357cc'],
          'test_opened':False,'final_executed':False,'submission_executed':False,
          'provenance':'Team InventoryMarketMaker by LufyCZ, original commit d8f7e02; parameterized audit source frozen by tracker. Coordinator reproduced and verified; no authorship transfer.',
          'limitations':['Single selected validation block; no private or untouched test performance established.',
                         'Sampled drawdown uses one-second samples and may miss intrasecond losses.',
                         'C004 captured unused native.py absent from other TRAIN parents. Active engine hashes match; strict cross-candidate compare is not claimed. T20/control strict compare passed.',
                         'Frozen candidate params are required: source defaults differ from measured lot20/cap20.']}
assert not (Path('experiments/final')/frozen['dataset']).exists()
(base/'validation.decision.json').write_text(json.dumps(decision,indent=2,ensure_ascii=False)+'\n')
print('SELECTED',winner['candidate'],winner['run'])
print('PASS frozen criteria, 3/12 configurations, no-trade zero, test lock absent')
