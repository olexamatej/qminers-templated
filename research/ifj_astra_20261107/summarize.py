"""Derive comparable campaign tables from immutable remote outcome receipts."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = Path(__file__).resolve().parent


def collect():
    base = json.loads((ROOT / 'experiments/runs/client-ifj-baseline/outcome.json').read_text())
    rows = []
    for directory in sorted((ROOT / 'experiments/runs').glob('client-ifj-*')):
        if not (directory / 'request.json').exists():
            continue
        request = json.loads((directory / 'request.json').read_text())
        outcome = json.loads((directory / 'outcome.json').read_text()) if (directory / 'outcome.json').exists() else {'status': 'pending'}
        row = dict(name=request['candidate']['candidate'], experiment=request['hypothesis']['id'],
                   status=outcome['status'], sha256=request['strategy_sha256'], job=request.get('job'), run=request.get('run_id'),
                   full_tape_pnl=None, full_tape_status='unavailable: remote API only WF; full-mode work deferred by user',
                   transport_errors=len(request['transport_errors']), pnl=None, delta=None, wins=None,
                   penalty=None, drawdown=None, volume=None, qualified=False)
        assert hashlib.sha256((directory / 'source/strategy.py').read_bytes()).hexdigest() == row['sha256']
        if outcome['status'] == 'completed':
            folds = outcome['folds']
            assert outcome['backend'] == base['backend'] == 'simulator._engine_native'
            assert outcome['execution_config'] == base['execution_config']
            assert len(folds) == 5
            assert [f['validation'] for f in folds] == [f['validation'] for f in base['folds']]
            m = [f['metrics'] for f in folds]
            deltas = [a['pnl'] - b['metrics']['pnl'] for a, b in zip(m, base['folds'])]
            row.update(pnl=sum(f['pnl'] for f in m), wins=sum(d > 0 for d in deltas),
                       penalty=sum(f['breach_penalty'] for f in m), drawdown=max(f['drawdown_sampled'] for f in m),
                       volume=sum(f['traded_volume'] for f in m))
            assert abs(row['pnl'] - outcome['metrics']['pnl']) < 1e-6
            row['delta'] = row['pnl'] - base['metrics']['pnl']
            row['qualified'] = (row['pnl'] >= 1.02 * base['metrics']['pnl'] and row['wins'] >= 4
                                and row['penalty'] <= base['metrics']['breach_penalty'] + 250
                                and row['drawdown'] <= 1.15 * base['metrics']['drawdown_sampled'])
            for i, f in enumerate(m, 1):
                row[f'fold{i}_pnl'] = f['pnl']
                row[f'fold{i}_delta'] = deltas[i-1]
                row[f'fold{i}_inventory'] = f['inventory']
                row[f'fold{i}_abs_inventory_q95'] = f['abs_inventory_q95']
        rows.append(row)
    return base, rows


def main():
    base, rows = collect()
    columns = list(dict.fromkeys(key for r in rows for key in r))
    with (CAMPAIGN / 'RESULTS.csv').open('w') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)
    completed = [r for r in rows if r['status'] == 'completed']
    ranked = sorted(completed, key=lambda r: r['pnl'], reverse=True)
    lines = ['# IFJ execution campaign — remote development results', '',
             'Generated from client-received runner records; not original server filesystem receipts.',
             'Attribution: Dominik Huml / gpt-6-astra / high. Dataset `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`.',
             'Native backend and identical execution settings/window boundaries are asserted for every ranked result.', '',
             f'{len(rows)} captured candidates, {len(completed)} completed, {sum(r["status"] == "pending" for r in rows)} pending; {sum(r["qualified"] for r in rows)} meet preregistered numeric gates before exact-repeat confirmation.', '',
             'Full-tape PnL: **unavailable for these new candidates**. Verified remote API exposes only WF; user deferred full-mode infrastructure. No extrapolation or fold sum is a continuous replay. The historical submitted IFJ full result 469088 is prior evidence only, not a fresh comparison.', '',
             '## Protocol', '',
             'Five reset accounts, expanding plan, initial fraction .375, train [67,3600000000) microseconds. Original fixed IFJ coefficients; B adds causal online state reset per fold. Policy selection on these public folds is development tuning, not independent holdout evidence.', '',
             '| Fold | Scored interval, microseconds [start,end) | Baseline PnL |', '| --- | --- | ---: |']
    for f in base['folds']:
        lines.append(f'| {f["fold"]} | {f["validation"]} | {f["metrics"]["pnl"]:g} |')
    lines += ['', '## Ranked results', '', '| Candidate | WF PnL | Delta | Wins | Penalty | Max fold DD | Lots | Numeric gates | Full PnL |', '| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |']
    for r in ranked:
        lines.append(f'| [{r["name"]}](../../experiments/runs/client-ifj-{r["name"]}/request.json) | {r["pnl"]:g} | {r["delta"]:+g} | {r["wins"]}/5 | {r["penalty"]:g} | {r["drawdown"]:g} | {r["volume"]} | {"pass; repeat required" if r["qualified"] else "fail"} | unavailable |')
    lines += ['', 'Complete paired-fold deltas, ending inventories, q95 inventories, hashes, jobs and all errors/pending records are in [RESULTS.csv](RESULTS.csv). Raw fold responses remain in each linked run directory.', '']
    (CAMPAIGN / 'RESULTS.md').write_text('\n'.join(lines))
    print(json.dumps({'captured': len(rows), 'completed': len(completed), 'qualified': sum(r['qualified'] for r in rows), 'top': [{k:r[k] for k in ('name','pnl','delta','wins','penalty','drawdown','qualified')} for r in ranked[:8]]}, indent=2))


if __name__ == '__main__':
    main()
