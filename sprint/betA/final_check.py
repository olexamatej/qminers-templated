from pathlib import Path
import hashlib,json,subprocess
from simulator.simulator import ExchangeSimulator
p=Path('sprint/betA');grid=json.loads((p/'grid.json').read_text());results=json.loads((p/'results.json').read_text())
assert ExchangeSimulator.__module__=='simulator._engine_native'
assert results['complete'] and len(results['rows'])==8
assert results['off_exact_parity']
assert grid['last_fit_label_us']<1350000000
checked=[]
for row in results['rows']:
    cfg=row['cfg'];receipt=json.loads((p/f'{cfg}.receipt.json').read_text())
    assert receipt['exit_code']==0
    assert receipt['elapsed_s']<900
    digest=hashlib.sha256((p/f'{cfg}.py').read_bytes()).hexdigest()
    assert receipt['source_sha256']==row['source_sha256']==digest
    root=Path('sprint/runs')/f'betA-{cfg}'
    metadata=json.loads((root/'metadata.json').read_text())
    assert metadata['data_file'].endswith('/r3-sprint/data/round3_train.csv')
    assert metadata['latency']==.005 and metadata['position_limit']==100 and metadata['max_potential_position']==1000
    assert metadata['position_breach_penalty_per_second']==10000
    checked.append(dict(cfg=cfg,elapsed_s=receipt['elapsed_s'],source_sha256=digest))
record=dict(status='PASS',native_backend=ExchangeSimulator.__module__,completed_grid=8,baseline_pnl=results['baseline']['pnl'],exact_off_parity=True,all_prefix_labels_before_1350s=True,run_settings_match=True,source_hashes_match=True,max_replay_elapsed_s=max(x['elapsed_s'] for x in checked),best=results['best'],runs=checked,walk_forward='not run; delegated to lead by explicit instruction')
(p/'verification.json').write_text(json.dumps(record,indent=2))
print('PASS: 8/8 native replays, exact C003 off control, prefix-only labels, identical risk/data settings, source hashes, replay wall time <900s')
print(json.dumps({k:record[k] for k in ('max_replay_elapsed_s','best')},indent=2))
