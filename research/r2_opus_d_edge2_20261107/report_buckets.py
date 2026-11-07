"""Print bucket tables from analyze.py output. Usage: report_buckets.py <buckets.json> <base> <var> [<var>...]"""
import json, sys

res = json.load(open(sys.argv[1]))
base = sys.argv[2]
vars_ = sys.argv[3:]
F = range(1, 6)
print('PnL per fold')
for v in [base] + vars_:
    p = [res[v][str(k)]['pnl'] for k in F]
    print(f'{v:8s} {sum(p):10.0f} ' + ' '.join(f'{x:9.0f}' for x in p))
print('time share spread=1 / =2 / >=3 (base)')
for k in F:
    t = res[base][str(k)]['time']
    print(k, ' '.join(f'{t[x]:.4f}' for x in ('s1', 's2', 's3p')))
keys = sorted({b for v in [base] + vars_ for k in F for b in res[v][str(k)]['buckets']})
cols = ['n', 'lots', 'edge0', 'jump', 'mo_0ms', 'mo_1000ms', 'mo_5000ms', 'mo_30000ms']
for v in [base] + vars_:
    print(f'\n== {v}: sums over 5 folds (lots-weighted ticks; PnL units)')
    print(f'{"bucket":18s}' + ''.join(f'{c:>11s}' for c in cols) + '   per-fold lots')
    for b in keys:
        tot = {c: sum(res[v][str(k)]['buckets'].get(b, {}).get(c, 0) for k in F) for c in cols}
        pf = [res[v][str(k)]['buckets'].get(b, {}).get('lots', 0) for k in F]
        print(f'{b:18s}' + ''.join(f'{tot[c]:11.0f}' for c in cols) + '   ' + ' '.join(f'{x:6.0f}' for x in pf))
for v in vars_:
    print(f'\n== delta {v} - {base} (5-fold sums) ; per-fold delta mo_30000ms')
    for b in keys:
        d = {c: sum(res[v][str(k)]['buckets'].get(b, {}).get(c, 0) - res[base][str(k)]['buckets'].get(b, {}).get(c, 0)
                    for k in F) for c in cols}
        pf = [res[v][str(k)]['buckets'].get(b, {}).get('mo_30000ms', 0) - res[base][str(k)]['buckets'].get(b, {}).get('mo_30000ms', 0) for k in F]
        print(f'{b:18s}' + ''.join(f'{d[c]:11.0f}' for c in cols) + '   ' + ' '.join(f'{x:7.0f}' for x in pf))
    for k in F:
        a, bb = res[v][str(k)], res[base][str(k)]
        dd = {x: a['decomp'][x] - bb['decomp'][x] for x in ('edge_at_fill_vs_mid', 'inventory_mtm', 'terminal_and_residual', 'penalty')}
        ch = {x: a['churn'][x] - bb['churn'][x] for x in ('takes', 'take_vol', 'unwinds')}
        print(f'  f{k} dPnL {a["pnl"] - bb["pnl"]:8.0f} decomp ' + ' '.join(f'{x}={y:.0f}' for x, y in dd.items()) + ' churn ' + str(ch))
