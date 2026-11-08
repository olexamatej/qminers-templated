"""Fixed-fit deltas of the rerun jobs vs their group control (per fold, folds won, paired t). usage: python table.py"""
import json, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(HERE, 'results.jsonl'))]
ctl = {(r['group'], r['name']): r for r in rows if r.get('refit_job') is None}
def control(r):
    g, n = r['group'], r['name']
    if g == 'P': return ctl[('P', {'P': 'P00', 'Q': 'P00', 'B': 'B00', 'H': 'H00'}[n[0]])]
    if g == 'B': return ctl[('B', 'base')]
    if g == 'L': return ctl[('L', 'c006_base' if n.startswith('c006') else 'c003_base')]
    return ctl[('O', 'parity')]
print('controls:', {k[1]: v['pnl'] for k, v in ctl.items()})
out = []
for r in rows:
    if r.get('refit_job') is None or r['status'] != 'completed': continue
    c = control(r); d = [a - b for a, b in zip(r['folds'], c['folds'])]
    sd = st.stdev(d) if len(set(d)) > 1 else 0
    t = st.mean(d) / (sd / 5 ** .5) if sd else 0
    out.append(dict(group=r['group'], name=r['name'], control=c['name'], fixed=r['pnl'], fixed_delta=sum(d), folds=d,
                    won=sum(x > 0 for x in d), t=t, refit_delta=r['delta'], penalty=r['penalty'], ctrl_penalty=c['penalty'], run=r['run']))
out.sort(key=lambda x: -x['fixed_delta'])
json.dump(out, open(os.path.join(HERE, 'table.json'), 'w'), indent=1)
for x in out:
    print(f"{x['group']} {x['name']:<26} vs {x['control']:<9} fixed {x['fixed']:>10.2f} Δ {x['fixed_delta']:>8.0f} won {x['won']}/5 t {x['t']:>5.2f} | refit Δ {x['refit_delta']:>7.0f} pen {x['penalty']:.0f}/{x['ctrl_penalty']:.0f} {[round(v) for v in x['folds']]}")
