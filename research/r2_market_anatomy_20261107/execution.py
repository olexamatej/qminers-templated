"""Audit immutable prior fixed-HB5 receipts and actual flat-start ledgers."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from analyze import END,digest,asof
from fifo_accounting import read_fills,analyze

LEAD=Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
RUNS={'hb5':'20261107T193230405380Z-56e89ae94031','zero':'20261107T195721509522Z-23b03c962304','noskew':'20261107T195721517284Z-aca7ee7d5ea0'}


def collect():
    receipts={};base=None
    for name,run in RUNS.items():
        path=LEAD/'experiments/runs'/run;req=json.loads((path/'request.json').read_text());out=json.loads((path/'outcome.json').read_text())
        if base is None:base=req
        for k in ('evaluation','dataset','environment','expected_backend'):assert req[k]==base[k],k
        assert req['candidate']['params']==base['candidate']['params']
        for k,v in base['candidate']['source_sha256'].items():
            if not k.startswith('strategies/'):assert req['candidate']['source_sha256'][k]==v,k
        assert out['completed_folds']==5 and out['status']=='completed' and out['backend']=='simulator._engine_native'
        for f in out['folds']:assert f['validation'][1]<=END
        receipts[name]=dict(run=run,request_sha256=digest(path/'request.json'),outcome_sha256=digest(path/'outcome.json'),
            evaluation=req['evaluation'],execution_config=out['execution_config'],metrics=out['metrics'],
            fold_pnl=[f['metrics']['pnl'] for f in out['folds']])
    for name in receipts:assert receipts[name]['execution_config']==receipts['hb5']['execution_config']
    accounts=[]
    for fold in (1,2,3):
        directory=LEAD/'logs/r2if'/f'hb5-f{fold}'
        summary=json.loads((directory/'summary.json').read_text());result=json.loads((directory/'result.json').read_text())
        assert result==json.loads((directory/'plain_result.json').read_text())
        assert summary['end_us_exclusive']<=END
        fills=list(read_fills(directory/'trades.csv'))
        fifo=analyze(fills,summary['start_us'],summary['engine_final_us'])
        for a,b in [(fifo['final_inventory'],result['inventory']),(fifo['cash'],result['cash']),
            (fifo['fills']['traded_lots'],result['traded_volume']),(fifo['fills']['distinct_filled_order_ids'],result['fills'])]:assert a==b
        book=pd.read_csv(directory/'book.csv');t=book.t_us.to_numpy(dtype=np.int64)
        valid=(book.b1>0)&(book.a1>book.b1);mid=np.where(valid,(book.b1+book.a1)/2,np.nan)
        ft=np.array([v['time'] for v in fills]);fs=np.array([v['sign'] for v in fills]);fp=np.array([v['price'] for v in fills]);fq=np.array([v['quantity'] for v in fills])
        inv=np.r_[0,np.cumsum(fs*fq)[:-1]];role=np.array([f['role'] for f in fills])
        markouts=[]
        for horizon in (100000,1000000,5000000):
            targets=ft+horizon;j=asof(t,targets)
            ok=(j>=0)&(targets<=t[-1])&(targets<summary['end_us_exclusive'])&np.isfinite(mid[np.maximum(j,0)])
            for name,mask in {'maker':role=='maker','taker':role=='taker',
                'maker_increase':(role=='maker')&(inv*fs>=0),'maker_reduce_or_flip':(role=='maker')&(inv*fs<0)}.items():
                m=ok&mask;den=int(fq[m].sum())
                markouts.append(dict(horizon_ms=horizon/1000,group=name,eligible_lots=den,total_lots=int(fq[mask].sum()),
                    markout_ticks_per_lot=float(np.sum(fs[m]*fq[m]*(mid[j[m]]-fp[m]))/den) if den else None))
        accounts.append(dict(fold=fold,result=result,window=[summary['start_us'],summary['engine_final_us']],
            fifo=fifo['fifo'],mean_abs_inventory=fifo['mean_abs_inventory'],edge_time_fraction=fifo['edge_time_fraction'],
            fills=fifo['fills'],markouts=markouts,files={n:digest(directory/n) for n in ('summary.json','result.json','plain_result.json','trades.csv','book.csv')},
            reconciliation='cash/inventory/volume/distinct filled IDs exact; instrumented result equals plain result'))
    return dict(receipts=receipts,accounts=accounts,source_sha256=digest(__file__),fifo_tool_sha256=digest(Path(__file__).with_name('fifo_accounting.py')),
        caveats=['Fixed historical weights differ from the refitted R2 top-three baseline; these tables are separate cohorts.',
        'Markout reference is recorded strategy-observed market midpoint excluding user orders. Strategy may retain last quote during one-sided snapshots; this is not a guaranteed instantaneous full-book midpoint.',
        'Fills are endogenous; fill-conditioned markout is not a causal attribution. Missing future horizons are censored, never clipped.',
        'Only fixed HB5 F1-F3 have supplied full logs here. Do not combine with refitted F4/F5 reports.',
        'FIFO source reused byte-for-byte from sibling r2_diagnostic_tools_20261107/analyze.py (Dominik Huml, gpt-6.1-sol, low).'])

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args();out=collect();Path(a.out).write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
