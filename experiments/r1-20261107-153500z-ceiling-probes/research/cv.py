"""5-fold CV (full public Round 1 tape, cold start per 40-min fold) of the probe strategy with v3 LOFO forecasts.

    .venv/bin/python experiments/r1-20261107-153500z-ceiling-probes/research/cv.py OUT.jsonl '[["tag", {params}], ...]'
The first config is the baseline for the win/loss count. Params override class constants of strategy.py.
"""
import json, sys
from pathlib import Path
HB = Path(__file__).resolve().parents[2] / 'r1-20261107-135000z-hybrid-mm' / 'research'
sys.path.insert(0, str(HB))
from harness import run_many  # noqa: E402
from cv_eval import summarize  # noqa: E402

S = str(Path(__file__).resolve().parents[1] / 'strategy.py')
V3 = [json.load(open(HB / 'cv' / f'v3_coef_cv_f{k}.json')) for k in range(5)]


def jobs(tag, params, strategy=S):
    out = []
    for k in range(5):
        p = dict(params)
        p['COEF'] = V3[k]['coef']
        p['INTERCEPT'] = V3[k]['intercept']
        out.append({'strategy': strategy, 'params': p, 'window': f'f{k}', 'tag': tag})
    return out


if __name__ == '__main__':
    out_path, configs = sys.argv[1], json.loads(sys.argv[2])
    js = [j for tag, p in configs for j in jobs(tag, p)]
    res = run_many(js, workers=min(20, len(js)))
    with open(out_path, 'a') as f:
        summarize(res, base_tag=configs[0][0], out=f)
    for r in res:
        if r.get('stats'):
            pass
    agg = {}
    for r in res:
        st = r.get('stats') or {}
        a = agg.setdefault(r['tag'], {})
        for k in ('banks', 'unwinds', 'cancels', 'sent'):
            a[k] = a.get(k, 0) + (st.get(k) or 0)
        a['vol'] = a.get('vol', 0) + (r.get('traded_volume') or 0)
    for t, a in agg.items():
        print(' ', t, a)
