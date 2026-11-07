"""Read immutable lead receipts; never replay or mutate shared campaign state."""
import json
from pathlib import Path

ROOT = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
RUNS = ROOT / 'experiments/runs'
BASE = RUNS / '20261107T193230405380Z-56e89ae94031'
TARGETS = {'zero': '20261107T195721509522Z-23b03c962304',
           'noskew': '20261107T195721517284Z-aca7ee7d5ea0'}

def read(path):
    return json.loads(path.read_text())

base_request = read(BASE/'request.json')
rows = {}
for name, directory in {'hb5': BASE, **{k: RUNS/v for k,v in TARGETS.items()}}.items():
    request = read(directory/'request.json')
    assert request['evaluation'] == base_request['evaluation']
    assert request['dataset'] == base_request['dataset']
    assert request['candidate']['params'] == base_request['candidate']['params']
    assert request['environment'] == base_request['environment']
    assert request['expected_backend'] == base_request['expected_backend']
    for key, value in base_request['candidate']['source_sha256'].items():
        if not key.startswith('strategies/'):
            assert request['candidate']['source_sha256'][key] == value, key
    folds = [read(p) for p in sorted((directory/'folds').glob('*/outcome.json'))]
    outcome = read(directory/'outcome.json') if (directory/'outcome.json').exists() else None
    if outcome:
        assert outcome['status'] == 'completed' and outcome['completed_folds'] == 5
        assert outcome['execution_config'] == read(BASE/'outcome.json')['execution_config']
        assert outcome['backend'] == 'simulator._engine_native'
    rows[name] = {'directory': str(directory), 'completed_folds': len(folds),
                  'folds': folds, 'outcome': outcome}
Path(__file__).with_name('receipts.json').write_text(json.dumps(rows, indent=2)+'\n')
for name,row in rows.items():
    print(name, row['completed_folds'], row['outcome']['metrics'] if row['outcome'] else 'pending')
