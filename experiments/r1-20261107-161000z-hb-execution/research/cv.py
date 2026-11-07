"""Full-tape 5-fold CV sweeps for the hb-execution experiment (copied from hybrid-ladder), reusing the parent's harness.

    uv run python <this> --tag NAME --grid '{"L2_FRAC": [0.3, 0.5]}' [--params '{...}']

Each config runs on folds f0..f4 (40 min each, cold start, book rebuilt from the prefix)
with the parent's leave-one-fold-out v3 forecast (research/cv/v3_coef_cv_f{k}.json).
Paths resolve against the main checkout given by QMINERS_MAIN (default: the shared repo),
because data/ and the native build are not present in experiment worktrees.
"""
import argparse
import itertools
import json
import os
import sys
from pathlib import Path

MAIN = Path(os.environ.get('QMINERS_MAIN', '/Users/Matyas.Krejza/Documents/hackathons/qminers-templated'))
PARENT = MAIN / 'experiments' / 'r1-20261107-135000z-hybrid-mm' / 'research'
sys.path.insert(0, str(PARENT))
from harness import run_many  # noqa: E402

HERE = Path(__file__).resolve().parent
STRATEGY = str(HERE.parent / 'strategy.py')
CV = {'v3': [json.loads((PARENT / 'cv' / f'v3_coef_cv_f{k}.json').read_text()) for k in range(5)],
      **{p.name.split('_coef_cv_f')[0]: [json.loads((HERE / 'cv' / p.name.replace('_f0.', f'_f{k}.')).read_text())
                                          for k in range(5)] for p in (HERE / 'cv').glob('v4*_coef_cv_f0.json')}}


# HB3 parity folds on this machine (v3 LOFO coefficients); used when --base is not run.
HB3_FOLDS = [110881, 116187, 119722, 118002, 113288]


def jobs_for(tag: str, params: dict, strategy: str = STRATEGY, coef: str = 'v3') -> list[dict]:
    out = []
    for k in range(5):
        p = dict(params, COEF=tuple(CV[coef][k]['coef']), INTERCEPT=CV[coef][k]['intercept'])
        out.append({'strategy': strategy, 'params': p, 'window': f'f{k}', 'tag': tag})
    return out


def summarize(results: list[dict], base: str | None, ledger: Path) -> None:
    tab: dict[str, dict[str, dict]] = {}
    with ledger.open('a') as fh:
        for r in results:
            r['params'].pop('COEF', None)
            r['params'].pop('INTERCEPT', None)
            fh.write(json.dumps(r) + '\n')
            tab.setdefault(r['tag'], {})[r['window']] = r
    rows = []
    for tag, folds in tab.items():
        if any('error' in folds[f'f{k}'] for k in range(5)):
            print(tag, 'ERROR', next(folds[f'f{k}']['error'] for k in range(5) if 'error' in folds[f'f{k}']))
            continue
        pn = [folds[f'f{k}']['pnl'] for k in range(5)]
        pen = sum(folds[f'f{k}']['breach_penalty'] for k in range(5))
        vol = sum(folds[f'f{k}']['traded_volume'] for k in range(5))
        rows.append((tag, sum(pn), pn, pen, vol))
    ref = {t: p for t, _, p, _, _ in rows}.get(base, HB3_FOLDS)
    for tag, s, pn, pen, vol in sorted(rows, key=lambda r: -r[1]):
        rel = ''
        if ref:
            wins = sum(a > b for a, b in zip(pn, ref))
            rel = f' {s / sum(ref) - 1:+.2%} wins {wins}/5'
        print(f'{tag:<44} sum={s:>8.0f} folds={[round(x) for x in pn]} pen={pen:.0f} vol={vol}{rel}', flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='')
    ap.add_argument('--grid', default='{}')
    ap.add_argument('--params', default='{}')
    ap.add_argument('--base', action='store_true', help='also run the HB3 baseline (all new flags off)')
    ap.add_argument('--coef', default='v3', choices=sorted(CV))
    ap.add_argument('--workers', type=int, default=10)
    ap.add_argument('--ledger', default=str(HERE / 'ledger' / 'cv.jsonl'))
    a = ap.parse_args()
    grid, fixed = json.loads(a.grid), json.loads(a.params)
    jobs = []
    if a.base:
        jobs += jobs_for('HB3', {})
    keys = list(grid)
    for combo in itertools.product(*(grid[k] for k in keys)):
        p = dict(fixed, **dict(zip(keys, combo)))
        label = ' '.join(f'{k}={v}' for k, v in p.items()) or 'cfg'
        jobs += jobs_for(f'{a.tag} {label}'.strip(), p, coef=a.coef)
    results = run_many(jobs, a.workers)
    summarize(results, 'HB3', Path(a.ledger))


if __name__ == '__main__':
    main()
