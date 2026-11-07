"""Paired fold comparison of runs against reference runs (own or concurrent-campaign records)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
OTHER = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs')
REFS = {'VOL21': '20261107T200914766696Z-cacbe697918a', 'TSL0': '20261107T200419379116Z-856547763c07',
        'A': '20261107T202913430924Z-283e0ac760ad', 'NOIMP': '20261107T203420243873Z-54d732f88709',
        'C': '20261107T202913449699Z-f4362ab1a83e', 'NNF': '20261107T203857195521Z-9384d1d9921f'}

def load(run):
    for base in (ROOT / 'experiments/runs', OTHER):
        p = base / run / 'outcome.json'
        if p.exists():
            return json.loads(p.read_text())
    raise FileNotFoundError(run)

def main():
    out = {}
    for run in sys.argv[1:]:
        o = load(run)
        if o['status'] != 'completed':
            out[run] = {'status': o['status']}
            continue
        c = [f['metrics']['pnl'] for f in o['folds']]
        plan = json.loads((ROOT / 'experiments/runs' / run / 'request.json').read_text())['evaluation']['plan_sha256']
        row = {'candidate': json.loads((ROOT / 'experiments/runs' / run / 'request.json').read_text())['candidate']['candidate'],
               'plan': plan[:8], 'total': round(sum(c), 2), 'folds': [round(x, 2) for x in c],
               'penalty': round(o['metrics']['breach_penalty'], 2), 'lots': o['metrics']['traded_volume'],
               'worst': round(min(c), 2), 'vs': {}}
        for k, r in REFS.items():
            b = [f['metrics']['pnl'] for f in load(r)['folds']]
            d = [x - y for x, y in zip(c, b)]
            row['vs'][k] = {'delta': round(sum(d), 2), 'fold_delta': [round(x) for x in d], 'wins': sum(x > 0 for x in d)}
        out[run] = row
    print(json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
