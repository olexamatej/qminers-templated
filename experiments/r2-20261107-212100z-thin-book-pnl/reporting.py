"""Report continuous tape and reset-fold results as distinct measurements."""
import hashlib
import json
from pathlib import Path

DATASET = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
FULL_PENDING = 'Verified remote API currently supports only expanding-walk-forward-v1; no documented continuous full-tape mode.'


def report(root):
    root = Path(root)
    rows = []
    for cfg in json.loads((root/'configs.json').read_text()):
        source = root/cfg['source']
        assert hashlib.sha256(source.read_bytes()).hexdigest() == cfg['sha256']
        result_path = root/'results'/f"{cfg['name']}.json"
        out = json.loads(result_path.read_text()).get('outcome',{}) if result_path.exists() else {}
        folds = [dict(fold=f['fold'],start_us=f['validation'][0],end_us_exclusive=f['validation'][1],
                      pnl=f['metrics']['pnl'],account='independent reset account with market-prefix replay')
                 for f in out.get('folds',[])]
        wf = dict(status=out.get('status','pending'),protocol='expanding-walk-forward-v1',
                  train_window_us=[67,3600000000],scored_window_us=[1350000041,3600000000],
                  initial_train_fraction=.375,folds=folds,
                  aggregate_pnl=sum(f['pnl'] for f in folds) if len(folds)==5 and out.get('status')=='completed' else None,
                  aggregate_kind='sum of five reset accounts; not continuous tape PnL')
        full = dict(status='pending',pnl=None,first_event_us=67,last_event_us_inclusive=5999996014,
                    csv_rows=2193064,account='one continuous replay of every CSV row, no fold resets',
                    reason=FULL_PENDING)
        historical = root/'full'/f"{cfg['name']}.json"
        if historical.exists():
            full.update(json.loads(historical.read_text()))
        rows.append(dict(name=cfg['name'],source=cfg['source'],strategy_sha256=cfg['sha256'],
                         dataset_csv_sha256=DATASET,wf=wf,full_tape=full))
    result=dict(user_directive='2026-11-07: explicitly report and measure full public R2 tape as well as WF; full tape is explored development data, not an independent holdout. Selection protocol remains train-only WF; no competition submission.',
                baseline=dict(strategy_sha256='1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c',
                              wf_parent='../r2-20261107-212100z-thin-book-pnl/results/baseline.json',
                              wf_pnl=97133,full_tape_matching='Pending remote full-tape mode; historical baseline is labeled separately.'),
                candidates=rows)
    (root/'results').mkdir(exist_ok=True)
    (root/'results/reporting.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    import sys
    value=report(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parent)
    print('reported',len(value['candidates']),'candidates with separate WF and full-tape fields')
