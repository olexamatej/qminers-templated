"""Read exact paired receipts; never starts a replay or opens tape data."""
import ast
import difflib
import hashlib
import json
from pathlib import Path

lead = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
base = lead / 'experiments/runs/20261107T193230405380Z-56e89ae94031'
variant = lead / 'experiments/runs/20261107T195721509694Z-cfb76df3ec60'
read = lambda p: json.loads(p.read_text())
bq, vq = read(base/'request.json'), read(variant/'request.json')
bs = (base/'source'/bq['candidate']['strategy']).read_text()
vs = (variant/'source'/vq['candidate']['strategy']).read_text()
assert vs == bs.replace('EDGE_RED = 0.1', 'EDGE_RED = 0.0')
assert vs == (Path(__file__).parent/'strategy.py').read_text()
assert bq['evaluation'] == vq['evaluation']
assert bq['dataset'] == vq['dataset']
for name, sha in bq['candidate']['source_sha256'].items():
    if name != bq['candidate']['strategy']:
        assert vq['candidate']['source_sha256'][name] == sha, name
out = {'baseline': str(base), 'variant': str(variant), 'source_and_protocol_match': True,
       'strategy_sha256': hashlib.sha256(vs.encode()).hexdigest(),
       'one_line_diff': list(difflib.unified_diff(bs.splitlines(), vs.splitlines())),
       'status': 'awaiting receipt'}
if (variant/'evaluation_result.json').exists():
    b, v = read(base/'evaluation_result.json'), read(variant/'evaluation_result.json')
    assert b['execution_config'] == v['execution_config']
    assert b['backend'] == v['backend'] == 'simulator._engine_native'
    out['status'] = read(variant/'outcome.json')['status']
    out['folds'] = [{k: f['metrics'][k] for k in ('pnl','traded_volume','breach_penalty','fills')} for f in v['folds']]
    out['baseline_folds'] = [{k: f['metrics'][k] for k in ('pnl','traded_volume','breach_penalty','fills')} for f in b['folds']]
    out['totals'] = {k:sum(f[k] for f in out['folds']) for k in out['folds'][0]}
    out['baseline_totals'] = {k:sum(f[k] for f in out['baseline_folds']) for k in out['baseline_folds'][0]}
    out['delta'] = {k:out['totals'][k]-out['baseline_totals'][k] for k in out['totals']}
    out['fold_wins'] = sum(v['pnl']>b['pnl'] for b,v in zip(out['baseline_folds'],out['folds']))
print(json.dumps(out,indent=2))
