"""Summarise remote sweep records for r2-20261107-214500z-gate-tiers.

Reference: frozen shock-guard remote walk-forward 111129 with folds
30941 / 25657 / 17068 / 18734 / 18729 (run recorded in verify_remote.jsonl:off_parity).
Selection rule (pre-registered): best total with >=4/5 folds above the reference folds,
total penalty <= 2400, and parameter neighbours that also beat 111129.
"""
import json
import sys
from pathlib import Path

REF_TOTAL = 111129.0
REF_FOLDS = (30941.0, 25657.0, 17068.0, 18734.0, 18729.0)


def load(paths):
    rows = []
    for p in paths:
        for line in Path(p).read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get('total_pnl') is None:
                print('NON-COMPLETE', r.get('name'), r.get('status'), str(r.get('error'))[:160])
                continue
            rows.append(r)
    return rows


def main():
    paths = sys.argv[1:] or sorted(str(p) for p in Path('.').glob('*_remote.jsonl'))
    rows = load(paths)
    out = []
    for r in rows:
        folds = [f['pnl'] for f in r['folds']]
        wins = sum(f > ref for f, ref in zip(folds, REF_FOLDS))
        out.append((r['total_pnl'], wins, r['name'], r.get('params') or {},
                    r.get('total_penalty'), folds, r.get('run_id')))
    out.sort(reverse=True)
    print(f"{'name':24} {'total':>9} {'wins':>4} {'pen':>6}  folds")
    for total, wins, name, params, pen, folds, run in out:
        star = '*' if total > REF_TOTAL else ' '
        print(f"{name:24} {total:9.0f} {wins:>2}/5 {pen:6.0f} {' '}{folds}")
    print()
    print('eligible (>=4/5 ref-fold wins, penalty <= 2400, total > ref):')
    for total, wins, name, params, pen, folds, run in out:
        if wins >= 4 and pen <= 2400 and total > REF_TOTAL:
            print(f'  {name:24} {total:9.0f} {wins}/5 pen {pen:5.0f} {params} run {run}')


if __name__ == '__main__':
    main()
