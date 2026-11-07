"""One-pass actual reservation audit; no replay or market economics."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

def audit(root, run, cap=20):
    log=root/'logs/experiments'/run
    outcome=json.loads((root/'experiments/runs'/run/'outcome.json').read_text())
    sends={}; confirmations=[]; cancel_requests=Counter()
    with (log/'events.csv').open() as f:
        for index,row in enumerate(csv.DictReader(f)):
            if row['source']!='user': continue
            op=row['operation']; oid=row['order_id']; t=int(row['timestamp_us'])
            if op=='add_sent':
                assert oid not in sends
                sends[oid]=(index,t,row['side'],int(row['price']),int(row['quantity']))
            elif op in ('cancel','cancel_failed'): confirmations.append((t,index,op,oid,int(row['quantity'] or 0)))
            elif op=='cancel_sent': cancel_requests[(t,oid)]+=1
            else: assert op=='add',op
    assert confirmations==sorted(confirmations)
    orders={}; totals={'B':0,'A':0}; inventory=0; cash=0; peak=0; ci=0
    checks=0; violations=[]; cancels=Counter(); matches=Counter(); seen_cancels=Counter()
    extrema={'buy_upper':0,'sell_lower':0}; last_seq=0; last_time=0
    def confirm_before(t,anchor=-1):
        nonlocal ci
        while ci<len(confirmations):
            ct,index,op,oid,q=confirmations[ci]
            if not (ct<t or (ct==t and index<anchor)): break
            order=orders[oid]
            if op=='cancel':
                assert q==order[1],('cancel quantity mismatch',ct,oid,q,order)
                totals[order[0]]-=order[1];order[1]=0
            cancels[op]+=1;ci+=1
    with (log/'run.jsonl').open() as f:
        for line in f:
            event=json.loads(line);seq=event['seq'];t=event['timestamp_us'];kind=event['kind'];p=event['payload']
            assert seq>last_seq and t>=last_time
            last_seq=seq;last_time=t
            if kind not in ('strategy_order_submitted','strategy_cancel_submitted','trade'):continue
            confirm_before(t)
            if kind=='strategy_order_submitted':
                oid=p['order_id'];req=p['request'];anchor,st,side,price,q=sends[oid]
                assert (t,req['side'],req['price'],req['quantity'])==(st,side,price,q)
                confirm_before(t,anchor)
                assert oid not in orders
                orders[oid]=[side,q];totals[side]+=q;checks+=1
                upper=inventory+totals['B'];lower=inventory-totals['A']
                extrema['buy_upper']=max(extrema['buy_upper'],upper)
                extrema['sell_lower']=min(extrema['sell_lower'],lower)
                if upper>cap or lower < -cap:
                    violations.append(dict(seq=seq,timestamp_us=t,order_id=oid,inventory=inventory,buy_remaining=totals['B'],sell_remaining=totals['A'],upper=upper,lower=lower))
            elif kind=='strategy_cancel_submitted':
                assert p['order_id'] in orders
                seen_cancels[(t,p['order_id'])]+=1
                # A request releases no reservation.
            else:
                oid=p['maker_order_id'] if p['maker_owner']=='user' else p['taker_order_id'] if p['taker_owner']=='user' else None
                if oid is None:continue
                side,remaining=orders[oid];q=p['quantity'];price=p['price']
                assert 0<q<=remaining,(seq,oid,q,remaining)
                orders[oid][1]-=q;totals[side]-=q
                sign=1 if side=='B' else -1
                inventory+=sign*q;cash-=sign*q*price;peak=max(peak,abs(inventory))
                matches[(t,oid,price,q)]+=1
    confirm_before(10**30)
    assert checks==len(sends) and seen_cancels==cancel_requests
    with (log/'fills.csv').open() as f:
        fills=Counter((int(r['timestamp_us']),r['order_id'],int(r['price']),int(r['quantity'])) for r in csv.DictReader(f))
    assert fills==matches
    m=outcome['metrics'];assert (inventory,cash)==(m['inventory'],m['cash'])
    book={'B':0,'A':0}
    with (log/'book_deltas.csv').open() as f:
        for row in csv.DictReader(f):
            if row['owner']=='user':book[row['side']]+=int(row['qty_diff'])
    assert totals==book,(totals,book)
    hashes={}
    for name in ['run.jsonl','events.csv','fills.csv','book_deltas.csv']:
        h=hashlib.file_digest((log/name).open('rb'),'sha256').hexdigest()
        expected=outcome['output_sha256'].get(name)
        assert expected==h,(name,expected,h)
        hashes[name]=h
    return dict(run=run,status='FAIL' if violations else 'PASS',cap=cap,checks=checks,extrema=extrema,peak_abs_filled_inventory=peak,violations=violations,cancel_counts=dict(cancels),terminal_remaining=totals,terminal_inventory=inventory,terminal_cash=cash,hashes=hashes,rule='Reserve at submission; fills transfer remaining to inventory; release cancels only on confirmed event; no release on cancel_failed. Verify at every send; other transitions cannot increase directional worst-case bounds.',same_timestamp='Own fills follow run seq; confirmed cancels preceding add_sent in events row order apply before that submission. Cancel quantities reconcile exactly.')

if __name__=='__main__':
    root=Path(sys.argv[1]);run=sys.argv[2];out=Path(sys.argv[3])
    result=audit(root,run);out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
