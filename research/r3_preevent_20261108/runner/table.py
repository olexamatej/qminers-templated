"""Lane P runner table: WF sum, delta vs P00, folds won, penalty, full-tape PnL.

python3 research/r3_preevent_20261108/runner/table.py <runner_results.jsonl> [base=P00] [reference.jsonl]
The base row may come from the reference file (e.g. P00 from wave 1).
"""
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
bname = sys.argv[2] if len(sys.argv) > 2 else 'P00'
ref = [json.loads(l) for l in open(sys.argv[3])] if len(sys.argv) > 3 else []
def folds(d):
    return [f['metrics']['pnl'] for f in d['outcome']['folds']]
base = next(r for r in rows + ref if r['name'] == bname); bp = base['outcome']['metrics']['pnl']; bf = folds(base)
print(f'| var | WF | Δ vs P00 | Δ % | folds won | penalty | full tape | Δ folds |')
print('| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |')
for r in rows:
    m = r['outcome']['metrics']; p = m['pnl']; f = folds(r)
    ft = (r['full_tape'].get('metrics') or {}).get('pnl', float('nan'))
    won = sum(a > b for a, b in zip(f, bf))
    df = ' / '.join(f'{a - b:+.0f}' for a, b in zip(f, bf))
    print(f"| {r['name']} | {p:,.0f} | {p - bp:+,.0f} | {100 * (p - bp) / bp:+.2f} | {won}/5 | {m['breach_penalty']:.0f} | {ft:,.0f} | {df} |")
