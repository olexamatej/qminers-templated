"""Read shared outputs as a consumer; never opens the source market tape."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path


def verify(out):
    summary=json.loads((out/'summary.json').read_text())
    for name,metadata in summary['artifacts'].items():
        with (out/name).open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest()==metadata['sha256'],name
    counters=dict(events=0,grid=0,inserted=0,matched=0,cancelled=0,discarded=0,signed_volume=0,missing=0)
    previous_time=-1
    previous_sequence=0
    last=None

    def consume(row):
        nonlocal previous_time,previous_sequence,last
        t=int(row['timestamp_us'])
        sequence=int(row['sequence'])
        assert 8661<=t<7200000000
        assert t>=previous_time and sequence>previous_sequence
        previous_time,previous_sequence=t,sequence
        counters['events']+=1
        counters['inserted']+=int(row['volume'] or 0)
        counters['matched']+=int(row['matched_quantity'])
        counters['cancelled']+=int(row['removed_quantity'])
        counters['discarded']+=int(row['ioc_discarded'])
        counters['signed_volume']+=int(row['signed_volume'])
        assert int(row['signed_volume_cumulative'])==counters['signed_volume']
        last=row

    with gzip.open(out/'events.csv.gz','rt') as ef,(out/'grid_100ms.csv').open() as gf:
        events=iter(csv.DictReader(ef))
        pending=next(events,None)
        previous_grid=0
        for grid in csv.DictReader(gf):
            t=int(grid['timestamp_us'])
            assert t==previous_grid+100000 and t<7200000000
            previous_grid=t
            while pending is not None and int(pending['timestamp_us'])<=t:
                consume(pending)
                pending=next(events,None)
            assert last is not None
            assert int(grid['source_timestamp_us'])==int(last['timestamp_us'])<=t
            for key in ['mid','bid','ask','bid_qty','ask_qty','ofi_cumulative','signed_volume_cumulative']:
                assert grid[key]==last[key],(t,key)
            assert int(grid['bid_missing'])==int(grid['bid']=='')
            assert int(grid['ask_missing'])==int(grid['ask']=='')
            counters['missing']+=bool(int(grid['bid_missing']) or int(grid['ask_missing']))
            for side in ['bid','ask']:
                depths=[int(grid[f'{side}_depth_{k}']) for k in range(1,6)]
                assert depths==sorted(depths)
                assert depths[0]==int(grid[f'{side}_qty'])
            counters['grid']+=1
        while pending is not None:
            consume(pending)
            pending=next(events,None)
    assert counters['events']==2646627==summary['receipt']['train_rows']
    assert counters['grid']==71999==summary['grid_rows']
    assert counters['missing']==summary['missing_grid_rows']
    ledger=summary['volume_ledger']
    for key in ['inserted','matched','cancelled']:
        assert counters[key]==ledger[key]
    assert counters['discarded']==ledger['ioc_discarded']
    assert counters['inserted']-2*counters['matched']-counters['cancelled']-counters['discarded']==ledger['terminal_resting']
    with (out/'terminal_orders.csv').open() as f:
        assert sum(int(row['remaining_quantity']) for row in csv.DictReader(f))==ledger['terminal_resting']
    return dict(status='pass',checks='Artifact hashes, every grid as-of source and features, timestamp bounds/order, cumulative signed flow, depth/missingness, raw-event volume ledger, terminal orders',**counters)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('directory',type=Path)
    args=parser.parse_args()
    print(json.dumps(verify(args.directory),indent=2))
