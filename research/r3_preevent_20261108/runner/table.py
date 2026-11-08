"""Lane P runner table: WF sum, delta vs P00, folds won, penalty, full-tape PnL.

python3 research/r3_preevent_20261108/runner/table.py <runner_results.jsonl>
"""
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
def folds(d):
    return [f['metrics']['pnl'] for f in d['outcome']['folds']]
base = next(r for r in rows if r['name'] == 'P00'); bp = base['outcome']['metrics']['pnl']; bf = folds(base)
print(f'| var | WF | Δ vs P00 | Δ % | folds won | penalty | full tape | Δ folds |')
print('| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |')
for r in rows:
    m = r['outcome']['metrics']; p = m['pnl']; f = folds(r)
    ft = (r['full_tape'].get('metrics') or {}).get('pnl', float('nan'))
    won = sum(a > b for a, b in zip(f, bf))
    df = ' / '.join(f'{a - b:+.0f}' for a, b in zip(f, bf))
    print(f"| {r['name']} | {p:,.0f} | {p - bp:+,.0f} | {100 * (p - bp) / bp:+.2f} | {won}/5 | {m['breach_penalty']:.0f} | {ft:,.0f} | {df} |")
