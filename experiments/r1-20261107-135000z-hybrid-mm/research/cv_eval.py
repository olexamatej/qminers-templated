"""5-fold CV trading evaluation on the full public tape.

    from cv_eval import cv_jobs, summarize
Each config runs on folds f0..f4 (cold start, book from prefix). With lofo=True the
strategy gets the forecast fitted without that fold (research/cv/coef_cv_f{k}.json).
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import run_many

R = Path(__file__).resolve().parent
S = str(R.parent / 'strategy.py')
CV = [json.load(open(R / 'cv' / f'coef_cv_f{k}.json')) for k in range(5)]


def cv_jobs(tag, params, strategy=S, lofo=True, latency_ms=None):
    jobs = []
    for k in range(5):
        p = dict(params)
        if lofo:
            p['COEF'] = CV[k]['coef']
            p['INTERCEPT'] = CV[k]['intercept']
        j = {'strategy': strategy, 'params': p, 'window': f'f{k}', 'tag': tag}
        if latency_ms is not None:
            j['latency_ms'] = latency_ms
        jobs.append(j)
    return jobs


def summarize(results, base_tag=None, out=None):
    tab = {}
    for r in results:
        r['params'].pop('COEF', None)
        tab.setdefault(r['tag'], {})[r['window']] = r
        if out:
            out.write(json.dumps(r) + '\n')
    rows = []
    for tag, folds in tab.items():
        pn = [folds[f'f{k}'].get('pnl', float('nan')) for k in range(5)]
        pen = sum(folds[f'f{k}'].get('breach_penalty', 0) or 0 for k in range(5))
        rows.append((tag, sum(pn), pn, pen))
    base = dict((t, (s, p)) for t, s, p, _ in rows).get(base_tag)
    for tag, s, pn, pen in sorted(rows, key=lambda r: -r[1]):
        rel = ''
        if base:
            wins = sum(1 for a, b in zip(pn, base[1]) if a > b)
            rel = f' vs base {s / base[0] - 1:+.2%} wins {wins}/5'
        print(f'{tag:<40} sum={s:>9.0f} folds={[round(x) for x in pn]} pen={pen:.0f}{rel}', flush=True)
    return rows
