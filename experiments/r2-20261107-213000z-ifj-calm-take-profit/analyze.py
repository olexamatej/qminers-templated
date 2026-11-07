"""Verify every exported fold against the baseline plan, apply the registered rule, write results.json/RESULTS.md."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
manifest = json.loads((HERE / 'manifest.json').read_text())
jobs = json.loads((HERE / 'remote-jobs.json').read_text())
base = json.loads((ROOT / 'experiments/runs' / jobs['baseline-vol']['run'] / 'outcome.json').read_text())
bm = base['metrics']
expected = [(f['fold'], f['validation']) for f in base['folds']]
rows = []
for entry in manifest:
    name = entry['name']
    job = jobs.get(name)
    if not job or job.get('status') not in ('completed', 'failed'):
        rows.append(dict(name=name, status=(job or {}).get('status', 'not-run'), passed=False))
        continue
    src = (ROOT / entry['strategy']).read_bytes()
    assert hashlib.sha256(src).hexdigest() == entry['sha256'], name
    folder = ROOT / 'experiments/runs' / job['run']
    assert (folder / 'source/strategy.py').read_bytes() == src, name
    out = json.loads((folder / 'outcome.json').read_text())
    row = dict(name=name, run=job['run'], params=entry['params'], status=out['status'])
    if out['status'] == 'completed':
        assert out['backend'] == 'simulator._engine_native', name
        assert [(f['fold'], f['validation']) for f in out['folds']] == expected, name
        assert out['execution_config'] == base['execution_config'], name
        fm = [f['metrics'] for f in out['folds']]
        pnl = [m['pnl'] for m in fm]
        delta = [m['pnl'] - b['metrics']['pnl'] for m, b in zip(fm, base['folds'], strict=True)]
        pen = sum(m['breach_penalty'] for m in fm)
        dd = max(m['drawdown_sampled'] for m in fm)
        passed = (sum(pnl) >= max(1.05 * bm['pnl'], bm['pnl'] + 1000) and sum(d > 0 for d in delta) >= 3
                  and sum(p > 0 for p in pnl) >= 4 and pen <= bm['breach_penalty'] + 500
                  and dd <= 1.10 * bm['drawdown_sampled'])
        row.update(pnl=sum(pnl), delta=sum(delta), fold_pnl=pnl, fold_delta=delta,
                   paired_wins=sum(d > 0 for d in delta), positive_folds=sum(p > 0 for p in pnl), penalty=pen,
                   max_drawdown=dd, fills=sum(m['fills'] for m in fm), volume=sum(m['traded_volume'] for m in fm),
                   passed=passed)
    else:
        row.update(error=out.get('error'), passed=False)
    rows.append(row)
done = [r for r in rows if r['status'] == 'completed']
par = next(r for r in rows if r['name'] == 'disabled-parity')
grid = sorted((r for r in done if r['params']), key=lambda r: -r['pnl'])
summary = dict(baseline=dict(run=jobs['baseline-vol']['run'], pnl=bm['pnl'], penalty=bm['breach_penalty'],
                             drawdown=bm['drawdown_sampled'], folds=[f['metrics']['pnl'] for f in base['folds']]),
               parity_exact=par.get('fold_pnl') == [f['metrics']['pnl'] for f in base['folds']],
               completed=len(done), total=len(rows), passed=[r['name'] for r in grid if r['passed']],
               beat_baseline=sum(r['delta'] > 0 for r in grid), grid=len(grid))
(HERE / 'results.json').write_text(json.dumps(dict(summary=summary, rows=rows), indent=2) + '\n')
lines = ['# Stage-1 results', '', f"Baseline {bm['pnl']:.0f} (folds {', '.join(f'{x:.0f}' for x in summary['baseline']['folds'])}); "
         f"disabled parity exact: {summary['parity_exact']}; completed {len(done)}/{len(rows)}; "
         f"{summary['beat_baseline']}/{len(grid)} beat baseline; passed: {summary['passed'] or 'none'}.", '',
         '| Config | PnL | Δ vs baseline | Paired wins | Positive folds | Penalty | Max DD | Fills | Run |',
         '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
for r in grid:
    lines.append(f"| {r['name']} | {r['pnl']:.0f} | {r['delta']:+.0f} | {r['paired_wins']}/5 | {r['positive_folds']}/5 | "
                 f"{r['penalty']:.0f} | {r['max_drawdown']:.0f} | {r['fills']} | [{r['run'][:22]}](../runs/{r['run']}/outcome.json) |")
(HERE / 'RESULTS.md').write_text('\n'.join(lines) + '\n')
print(json.dumps(summary, indent=2))
