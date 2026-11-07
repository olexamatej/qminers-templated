"""Derive compact results without modifying immutable measurements."""
from bisect import bisect_left
import csv
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from finalization_tools.learn import h, ROOT

D=Path(__file__).resolve().parent
records=[json.loads(p.read_text()) for p in sorted(D.glob('*-run.json'))]
assert len(records)==27 and all(r['exit_code']==0 for r in records)
reference=None
for r in records:
    run=ROOT/r['run']; provenance=json.loads((run/'provenance.json').read_text())
    context={k:provenance[k] for k in ('data','window','endpoint','settings','simulator_sha256','lock_sha256')}
    reference=context if reference is None else reference
    assert context==reference, 'Unmatched engine/data/settings/window'
    assert json.loads((run/'backend.json').read_text())['backend']=='simulator._engine_native'
    assert h.sha(run/'source.py')==r['source_sha256']
    with (run/'pnl.csv').open() as f: points=[(float(v['elapsed_s']),float(v['pnl'])) for v in csv.DictReader(f)]
    times=[t for t,_ in points]; before=0; blocks=[]
    for end in (1200,2400,3600,4800,6000):
        index=bisect_left(times,end-provenance['data']['first_us']/1e6)-1
        value=points[index][1] if index>=0 else 0
        blocks.append(value-before);before=value
    blocks.append(r['metrics']['pnl']-before)
    r['sampled_20min_pnl_increments']=blocks
    assert sum(blocks)==r['metrics']['pnl']
controls={'qi-withdrawal':'passive-inventory-skew','l1-ofi':'passive-inventory-skew',
    'market-trade-flow':'passive-inventory-skew','qas-inventory-price':'qas-zero-skew',
    'qas-alpha-price':'qas-inventory-price','glft-passive-comparison':'glft-ofi-off',
    'l1-ridge':'l1-zero','l1-qi':'l1-zero','top3-ridge':'top3-zero','top3-qi':'top3-zero'}
by_name={r['method']:r for r in records}
for name,control in controls.items():
    by_name[name]['control']=control
    by_name[name]['delta_pnl']=by_name[name]['metrics']['pnl']-by_name[control]['metrics']['pnl']
a,b=[by_name[n]['metrics'] for n in ('l1-zero','top3-zero')]
assert {k:v for k,v in a.items() if k!='runtime_s'}=={k:v for k,v in b.items() if k!='runtime_s'}
(D/'results.json').write_text(json.dumps({'context':reference,'runs':records,
    'blocks':'Differences of last available 1s PnL samples before absolute 20min boundaries; final EOF-drained endpoint. Not isolated window replays.',
    'commit_note':'Different Git HEADs contain tooling/docs merges; engine sources, data, settings and windows match by hashes.'},indent=2)+'\n')
rows=['| Metóda | Train PnL | Δ matched control | DD sampled | Pokuta | Fills / lots | Final I | Runtime s |',
      '| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |']
for r in records:
    m=r['metrics'];delta=str(r['delta_pnl']) if 'delta_pnl' in r else '—'
    rows.append(f"| [{r['method']}]({Path(r['run']).relative_to(D.relative_to(ROOT))}/result.json) | {m['pnl']:g} | {delta} | {m['sampled_max_drawdown']:g} | {m['breach_penalty']:g} | {m['fills']} / {m['traded_volume']} | {m['inventory']} | {m['runtime_s']:.2f} |")
(D/'results.md').write_text('\n'.join(rows)+'\n')
# The original strict compare refused unrelated HEAD changes while diagnostics ran.
diags=[];diagnostic_context=None
for p in sorted((D/'diagnostics').glob('*/provenance.json')):
    value=json.loads(p.read_text());context={k:value[k] for k in ('data','prefix','window','endpoint','settings','simulator_sha256','lock_sha256')}
    diagnostic_context=context if diagnostic_context is None else diagnostic_context
    assert context==diagnostic_context
    endpoint=json.loads((p.parent/'endpoint-observer.json').read_text())
    assert endpoint['official_cli_parity']
    diags.append({'run':str(p.parent.relative_to(D)),'source_sha256':value['source_sha256'],
        'metrics':json.loads((p.parent/'summary.json').read_text()),
        'diagnostics':json.loads((p.parent/'diagnostics.json').read_text()),'endpoint':endpoint})
assert len(diags)==7
(D/'diagnostic-summary.json').write_text(json.dumps({'runs':diags,
    'comparison_note':'Original strict comparison failed on simulator_commit during unrelated main merges; all seven CLI/observer runs passed. This derived receipt checks identical engine/data/prefix/settings/lock hashes, retaining the original failure.'},indent=2)+'\n')
