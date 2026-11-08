import json, numpy as np, pandas as pd
u=pd.read_pickle('/tmp/r3bait/c003_fills.pkl')
x=u[u.cls.str.contains('LIMIT would')].copy()
sub={}
for line in open('/tmp/r3bait/c003_train/run.jsonl'):
    if '"strategy_order_submitted"' in line:
        j=json.loads(line); p=j['payload']; sub[p['order_id']]=(j['timestamp_us'],p['request']['side'],p['request']['price'],p['request']['quantity'],p['request']['order_type'])
x['our_oid']=np.where(x.maker_owner=='user',x.maker_order_id,x.taker_order_id)
x['sub_t']=[sub[o][0]/1e6 for o in x.our_oid]; x['age_s']=x.t-x.sub_t
x['req']=[sub[o][1:] for o in x.our_oid]
d=dict(np.load('/tmp/r3bait/inserts.npz'))
j=np.searchsorted(d['R_t'],x.t.values,side='left')-1
x['mkt_bb']=d['R_bb'][j]; x['mkt_ba']=d['R_ba'][j]
pd.set_option('display.width',250)
print(x[['t','price','sgn','lots','age_s','req','mkt_bb','mkt_ba','m1.0','m30.0']].sort_values('t').to_string())
