"""Synthetic IFJ continuation probe; no market data or economic inference."""
import copy
import hashlib
import json
import runpy
from pathlib import Path
from checkpoint_probe import ROOT, engine, event, step, state, fork, B, A, F, norm

SOURCE = ROOT / 'evidence/source/baseline_181377.py'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == 'e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e'
Policy = runpy.run_path(str(SOURCE))['InsertFairMM']

class ObservedIFJ(Policy):
    def __init__(self):
        super().__init__()
        self.trace = []
    def on_order_book_change(self,snapshot,trades):
        self.trace.append(['public', self.now_us(), norm(snapshot), norm(trades)])
        super().on_order_book_change(snapshot,trades)
    def on_private_order_update(self,event):
        self.trace.append(['private',self.now_us(),norm(event)])
        super().on_private_order_update(event)

def opening_trim(q, inventory, sign):
    reducing = min(q,max(0,-sign*inventory))
    return q-min(50,q-reducing)

for inv, sign, q, expected in [(0,1,100,50),(-80,1,100,80),(80,-1,100,80),(-100,1,50,50),(100,-1,50,50),(80,1,20,0)]:
    assert opening_trim(q,inv,sign)==expected

e = engine(ObservedIFJ())
# Seed a full synthetic book without callbacks, as at a replay-window boundary.
for row in [event(0,1,B,99,500), event(0,2,A,101,100), event(0,3,A,102,500)]:
    e._process_market_event(row)
e._trades.clear()
step(e,event(1000,4,B,98,500))
identical = fork(e)
checkpoint = state(e)
rows=[event(11000,5,B,101,70,F),event(21000,6,A,99,70,F),event(31000,7,B,100,100),event(101000,8,A,103,100),event(501000,9,B,98,100),event(2001000,10,A,104,100)]
for row in rows:
    step(identical,row)
assert state(e)==checkpoint
for row in rows:
    step(e,row)
assert state(e)==state(identical)
# A fresh identical checkpoint; intervene exactly once before _take creates pending order.
a=engine(ObservedIFJ())
for row in [event(0,1,B,99,500),event(0,2,A,101,100),event(0,3,A,102,500)]:
    a._process_market_event(row)
a._trades.clear()
step(a,event(1000,4,B,98,500))
b=fork(a)
a.strategy._take(1,101,a.current_ts_us)
base_max=b.strategy.TAKE_MAX
q=min(base_max,b.strategy.MAX_POS-b.strategy.inv)
b.strategy.TAKE_MAX=opening_trim(q,b.strategy.inv,1)
b.strategy._take(1,101,b.current_ts_us)
b.strategy.TAKE_MAX=base_max
# Stored policy order quantities and pending quantities agree before continuation.
for eng in [a,b]:
    for item in eng._pending:
        if hasattr(item,'request'):
            assert eng.strategy.orders[item.order_id][2] == item.request.quantity
for row in rows:
    step(a,row)
    step(b,row)
assert a.current_ts_us == b.current_ts_us == 2001000

def summary(e):
    market_pairs=[]
    for row in e.strategy.trace:
        if row[0]=='public':
            for trade in row[3]:
                market_pairs.append(trade)
    return {'timestamp_us':e.current_ts_us,'pending_count':len(e._pending),'inventory':e._inventory,'policy_inventory':e.strategy.inv,'cash':e._cash,'penalty':e._breach_penalty,'value':e._mark_to_market_pnl(),'volume':e._user_traded_volume,'n_take':e.strategy.n_take,'n_impj':e.strategy.n_impj,'public_callbacks':sum(r[0]=='public' for r in e.strategy.trace),'private_callbacks':sum(r[0]=='private' for r in e.strategy.trace),'trades':market_pairs}
sa,sb=summary(a),summary(b)
assert sa['inventory']==sa['policy_inventory'] and sb['inventory']==sb['policy_inventory']
assert sa['volume']-sb['volume']==100 and sa['value']==sb['value']
assert sa['inventory']==sb['inventory']==30
result={'baseline_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'actual_IFJ_identity_continuation':True,'reducing_preserved_examples':6,'first_q':q,'trimmed_q':opening_trim(q,0,1),'a':sa,'b':sb,'synthetic_paired_value_delta_A_minus_B':sa['value']-sb['value'],'limitation':'Constructed synthetic fixture, not empirical reward or trained policy; intervention forced once by test, subsequent callbacks use full frozen IFJ.'}
(ROOT/'evidence'/'ifj-pair.json').write_text(json.dumps(result,indent=2)+'\n')
(ROOT/'evidence'/'ifj-traces.json').write_text(json.dumps({'a':a.strategy.trace,'b':b.strategy.trace},indent=2)+'\n')
print(json.dumps(result,indent=2))
