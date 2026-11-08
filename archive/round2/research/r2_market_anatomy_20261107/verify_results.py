"""Validate actual saved artifacts, cutoff correspondence and ledger identities."""
import json
from pathlib import Path
import csv
from analyze import digest,HASH,END,EDGES

HERE=Path(__file__).resolve().parent

def verify():
    read=lambda name:json.loads((HERE/'results'/name).read_text())
    summary=read('summary.json');audit=read('independent-fifo.json');tails=read('tails.json');execution=read('execution.json')
    assert summary['receipt']['source_sha256']==digest(HERE/'analyze.py')
    for result,source in [(audit,'audit_fifo.py'),(tails,'tails.py'),(execution,'execution.py')]:
        assert result['source_sha256']==digest(HERE/source),source
    assert execution['fifo_tool_sha256']==digest(HERE/'fifo_accounting.py')
    assert summary['receipt']['dataset_sha256']==audit['dataset_sha256']==HASH
    assert summary['receipt']['window_us']==[67,END]
    assert summary['last_us']<END and summary['rows']==audit['rows']==1_313_720
    assert summary['receipt']['market_sha256']==audit['market_sha256']==tails['market_sha256']
    assert summary['grid_valid_fraction']>.99
    assert audit['conservation_residual']==0
    assert audit['volume']['matched']==summary['traded_lots']==4_128_560
    assert audit['counts']['matches']==summary['native_trade_matches']==115_352
    assert audit['checked_touch_events']==audit['checked_volume_events']==summary['rows']
    assert summary['raw']['volume']['matched_G']==0
    with (HERE/'results/folds.csv').open() as stream:
        for fold in csv.DictReader(stream):assert int(fold['grid_points'])>22_000
    fits=read('coefficients.json');assert len(fits)==60
    for fit in fits:
        lo,hi=EDGES[fit['fold']-1:fit['fold']+1]
        assert fit['last_train_label_us']<lo<=fit['first_score_us']
        assert fit['last_score_label_us']<hi<=END
    models=read('models.json');assert len(models)==60
    assert max(m['touch_roundtrip_proxy'] for m in models)<0
    for a in execution['accounts']:
        assert a['window'][1]<=END
        assert a['result']['traded_volume']==a['fills']['traded_lots']
        assert a['result']['fills']==a['fills']['distinct_filled_order_ids']
        for mo in a['markouts']:assert mo['eligible_lots']<=mo['total_lots']
    assert len(read('signals.json'))==225
    assert len(read('conditional.json'))==100
    print('PASS: source correspondence, native/FIFO agreement, all 60 purged fits, representative fold coverage, actual ledger results and all saved counts')

if __name__=='__main__':verify()
