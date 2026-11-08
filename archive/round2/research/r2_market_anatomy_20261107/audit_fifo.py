"""Independent heap/OrderedDict FIFO reconstruction and volume conservation."""
from collections import OrderedDict, Counter
import csv
import heapq
import json
from pathlib import Path
import time
import numpy as np
from analyze import START,END,HASH,digest,stats


def audit(data,market,expected_hash=HASH):
    data_hash=digest(data)
    if expected_hash is not None: assert data_hash==expected_hash, "Wrong dataset"
    d=np.load(market,mmap_mode='r');book={};levels={'B':{},'A':{}};heaps={'B':[],'A':[]}
    sums=Counter(); life={'cancel':[],'filled':[]}; maker_ages=[];maker_qty=[]; cancelled_sizes=[]
    removed=set();count=Counter(); born_ids=set();rows=0
    def best(side):
        heap=heaps[side]
        while heap and (-(heap[0]) if side=='B' else heap[0]) not in levels[side]:heapq.heappop(heap)
        return (-heap[0] if side=='B' else heap[0]) if heap else 0
    def remove(oid):
        side,p,q,born=book.pop(oid); level=levels[side][p];del level[oid]
        if not level:del levels[side][p]
        removed.add(oid)
        return side,p,q,born
    started=time.time()
    with Path(data).open() as stream:
        for row in csv.DictReader(stream):
            t=round(float(row['Time'])*1e6)
            if t>=END:break
            oid=row['OrderId'];matched=0
            if row['Operation']=='Cancel':
                if oid in book:
                    side,p,q,born=remove(oid);sums['cancelled']+=q
                    cancelled_sizes.append(q);life['cancel'].append((t-born)/1e6);count['cancel_live']+=1
                else:count['cancel_already_removed']+=1
            else:
                side=row['Side'];p=int(row['Price']);q=int(row['Volume']);born_ids.add(oid)
                sums['inserted']+=q;count['insert_'+row['Lifespan']]+=1
                opp='A' if side=='B' else 'B'
                while q:
                    touch=best(opp)
                    if not touch or (p<touch if side=='B' else p>touch):break
                    maker=next(iter(levels[opp][touch]));old=book[maker];amount=min(q,old[2])
                    q-=amount;old[2]-=amount;matched+=amount;sums['matched']+=amount;count['matches']+=1
                    maker_ages.append((t-old[3])/1e6);maker_qty.append(amount)
                    if not old[2]:
                        life['filled'].append((t-old[3])/1e6);remove(maker);count['fully_filled_resting']+=1
                if q and row['Lifespan']=='G':
                    if p not in levels[side]:
                        levels[side][p]=OrderedDict();heapq.heappush(heaps[side],-p if side=='B' else p)
                    levels[side][p][oid]=None;book[oid]=[side,p,q,t]
                else:sums['discarded']+=q
                assert matched==int(d[rows,11]+d[rows,12]), ('match mismatch',rows)
                if matched: assert (side=='B')==(d[rows,11]>0)
            assert t==d[rows,0]
            b,a=best('B'),best('A')
            assert b==d[rows,1] and a==d[rows,2],('touch mismatch',rows)
            if rows%1000==0:
                bq=sum(book[k][2] for k in levels['B'].get(b,{}));aq=sum(book[k][2] for k in levels['A'].get(a,{}))
                assert bq==d[rows,3] and aq==d[rows,4],('quantity mismatch',rows)
                for side,touch,col in [('B',b,9),('A',a,10)]:
                    total=sum(o[2] for o in book.values() if o[0]==side and abs(o[1]-touch)<20)
                    assert total==d[rows,col],('depth mismatch',rows)
            rows+=1
    assert rows==len(d)
    remaining=sum(o[2] for o in book.values())
    residual=sums['inserted']-2*sums['matched']-sums['cancelled']-sums['discarded']-remaining
    assert residual==0
    assert count['matches']==d[:,15].sum()
    terminal_ages=[(END-o[3])/1e6 for o in book.values()]
    return dict(rows=rows,checked_touch_events=rows,checked_volume_events=rows,checked_depth_every_n_events=1000,
        counts=dict(count),volume=dict(sums),remaining_quantity=remaining,remaining_orders=len(book),conservation_residual=residual,
        lifecycle_seconds={k:stats(v) for k,v in life.items()},
        executed_maker_age_seconds_lot_weighted=stats(maker_ages,maker_qty),
        executed_lots_on_makers_younger_5ms_fraction=float(np.sum(np.array(maker_qty)[np.array(maker_ages)<.005])/sum(maker_qty)),
        cancelled_live_quantity=stats(cancelled_sizes),terminal_age_seconds_censored=stats(terminal_ages),
        elapsed_s=time.time()-started,source_sha256=digest(__file__),market_sha256=digest(market),dataset_sha256=data_hash,
        caveat='Natural market order lifetimes, not counterfactual fill probabilities of our orders. End-of-train resting orders are right censored.')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--market',required=True);p.add_argument('--out',required=True)
    a=p.parse_args();result=audit(a.data,a.market);Path(a.out).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
