"""Check exact OFF parity, paired screens and frozen-model provenance."""
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PY = str(ROOT / '.venv/bin/python')


def main():
    records = {name: json.loads((HERE / (name + '-result.json')).read_text())
               for name in ('parent', 'off', 'learned', 'reversed')}
    parent = records['parent']
    baseline = parent['run']
    for name, record in records.items():
        assert record['outcome']['status'] == 'completed'
        request = json.loads((ROOT / 'experiments/runs' / record['run'] / 'request.json').read_text())
        assert request['evaluation']['model_available_us'] == 1_350_000_684
        assert request['evaluation']['protocol'] == 'expanding-walk-forward-v1'
        assert all(f['validation'][1] <= 3_600_000_000 for f in record['outcome']['folds'])
    for a, b in zip(parent['outcome']['folds'], records['off']['outcome']['folds'], strict=True):
        assert a['metrics'] == b['metrics']
        assert a['output_sha256']['pnl.csv'] == b['output_sha256']['pnl.csv']
    rows = []
    for name, record in records.items():
        metrics = record['outcome']['metrics']
        paired = None
        if name in ('learned', 'reversed'):
            result = subprocess.run([PY, 'experiment.py', 'paired', record['run'], '--baseline', baseline, '--json'],
                                    cwd=ROOT, capture_output=True, text=True, check=True)
            paired = json.loads(result.stdout)
            (HERE / (name + '-paired.json')).write_text(result.stdout)
        rows.append({'name': name, 'run': record['run'], 'pnl': metrics['pnl'],
                     'delta': metrics['pnl'] - parent['outcome']['metrics']['pnl'],
                     'paired_t': paired['t'] if paired else None,
                     'penalty': metrics['breach_penalty'], 'drawdown_sampled': metrics['drawdown_sampled'],
                     'fold_pnl': [f['metrics']['pnl'] for f in record['outcome']['folds']]})
    result = subprocess.run([PY, 'experiment.py', 'focus', '--baseline', baseline,
                              '--runs', *[r['run'] for r in records.values()]],
                             cwd=ROOT, capture_output=True, text=True, check=True)
    (HERE / 'screen.md').write_text(result.stdout)
    (HERE / 'summary.json').write_text(json.dumps({'off_parity': True, 'rows': rows}, indent=2) + '\n')
    print(json.dumps(rows, indent=2))


if __name__ == '__main__':
    main()
