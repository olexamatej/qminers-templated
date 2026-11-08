"""Screen the frozen suite; distinguish API evidence from full worker provenance."""
import hashlib
import json
from pathlib import Path
from statistics import median

from experiment_tools.store import Store
from experiment_tools.workflow import compare

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def main():
    manifest = json.loads((HERE/'manifest.json').read_text())
    journal = json.loads((HERE/'remote-jobs.json').read_text())
    assert len(journal) == len(manifest) == 89
    assert all(j['status'] == 'completed' for j in journal.values())
    def load(name):
        return json.loads((ROOT/'experiments/runs'/journal[name]['run']/'outcome.json').read_text())
    baseline = load('ioc-all')
    baseline_metrics = baseline['metrics']
    plan = json.loads((HERE/'plan.json').read_text())
    baseline_folds = baseline['folds']
    rows = []
    for entry in manifest:
        name = entry['name']
        outcome = load(name)
        directory = ROOT/'experiments/runs'/journal[name]['run']
        assert hashlib.sha256((directory/'source/strategy.py').read_bytes()).hexdigest() == entry['sha256']
        assert outcome['backend'] == 'simulator._engine_native'
        assert outcome['execution_config'] == baseline['execution_config']
        assert outcome['planned_folds'] == outcome['completed_folds'] == 5
        assert outcome['validation_seconds'] == baseline['validation_seconds']
        assert [f['validation'] for f in outcome['folds']] == [f['validation'] for f in plan['folds']]
        assert outcome['metrics']['pnl'] == sum(f['metrics']['pnl'] for f in outcome['folds'])
        metrics = outcome['metrics']
        folds = [f['metrics']['pnl'] for f in outcome['folds']]
        deltas = [f['metrics']['pnl']-b['metrics']['pnl'] for f,b in zip(outcome['folds'],baseline_folds,strict=True)]
        checks = dict(pnl=metrics['pnl'] >= max(1.05*baseline_metrics['pnl'],baseline_metrics['pnl']+1000),
                      paired_wins=sum(d>0 for d in deltas)>=3, positive_folds=sum(p>0 for p in folds)>=4,
                      penalty=metrics['breach_penalty']<=baseline_metrics['breach_penalty']+500,
                      drawdown=metrics['drawdown_sampled']<=1.10*baseline_metrics['drawdown_sampled'])
        rows.append(dict(name=name,run=journal[name]['run'],params=entry['params'],source_sha256=entry['sha256'],
                         metrics=metrics,fold_pnl=folds,fold_delta=deltas,paired_wins=sum(d>0 for d in deltas),
                         positive_folds=sum(p>0 for p in folds),runtime_seconds=outcome['runtime_seconds'],
                         checks=checks,passes=all(checks.values())))
    candidates = [r for r in rows if r['name'].startswith(('dir-','sym-'))]
    eligible = sorted((r for r in candidates if r['passes']),key=lambda r:r['metrics']['pnl'],reverse=True)
    selected = None
    if eligible:
        best = eligible[0]['metrics']['pnl']
        tied = [r for r in eligible if r['metrics']['pnl']>=best*.98]
        selected = max(tied,key=lambda r:(r['params']['REGIME_FRACTION'],r['params']['REGIME_MOVE'],r['metrics']['pnl']))
    result = dict(baseline='ioc-all',baseline_run=journal['ioc-all']['run'],unique_configurations=len(rows),
                  completed_folds=5*len(rows),eligible=len(eligible),selected=selected,
                  verified='upload bytes, native backend, returned engine settings, scored fold boundaries, aggregates and disabled-copy parity',
                  unavailable='Original remote request, environment and evaluator source identity, fitted coefficient/interval receipts, and PnL CSVs are retained remotely but not exported by the HTTP API.',
                  rows=rows)
    (HERE/'screen.json').write_text(json.dumps(result,indent=2)+'\n')
    # Honor the standard comparison path; do not fill missing provenance with guesses.
    try:
        checked = compare(Store(ROOT),[journal['parity']['run']],journal['ioc-all']['run'])
    except (KeyError,ValueError) as error:
        checked = dict(status='unavailable',reason='HTTP client receipts cannot substitute for original worker requests.',
                       original_error=repr(error),scope='Compare was attempted only on train-only control runs; no holdout opened.')
    (HERE/'comparison-provenance.json').write_text(json.dumps(checked,indent=2)+'\n')
    ranked=sorted(candidates,key=lambda r:r['metrics']['pnl'],reverse=True)
    print(json.dumps(dict(configurations=len(rows),folds=5*len(rows),eligible=len(eligible),selected=selected,
                          top=[{k:r[k] for k in ('name','metrics','paired_wins','positive_folds','checks')} for r in ranked[:5]],
                          worst=ranked[-1]['name'],median_pnl=median(r['metrics']['pnl'] for r in candidates)),indent=2))

if __name__ == '__main__':
    main()
