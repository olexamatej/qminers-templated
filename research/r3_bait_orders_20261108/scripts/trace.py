import json, sys, numpy as np
d=dict(np.load('/tmp/r3bait/inserts.npz'))
t0,t1=float(sys.argv[1]),float(sys.argv[2])
Rt=d['R_t']; i0=np.searchsorted(Rt,t0); i1=np.searchsorted(Rt,t1)
rows=[]
for i in range(i0,i1):
    k=d['R_rec'][i]; op='INS' if d['R_op'][i]==0 else 'CXL'
    if k<0: continue
    side='B' if d['I_side'][k] else 'A'; ioc='F' if d['I_ioc'][k] else 'G'
    rows.append((Rt[i],f"mkt {op} {side}{ioc} {d['I_vol'][k]:>4}@{d['I_px'][k]}  -> bb {d['R_bb'][i]} ba {d['R_ba'][i]}"))
for line in open(sys.argv[3]):
    j=json.loads(line); ts=j['timestamp_us']/1e6
    if not (t0<=ts<t1): continue
    k=j['kind']; p=j['payload']
    if k=='strategy_order_submitted': rows.append((ts,f"   US send {p['order_id']} {p['request']['side']} {p['request']['quantity']}@{p['request']['price']} {p['request']['order_type']}"))
    elif k=='strategy_cancel_submitted': rows.append((ts,f"   US cancel {p['order_id']}"))
    elif k in ('private_order_update','order_update') or 'fill' in k: rows.append((ts,f"   US {k} {p}"))
for ts,s in sorted(rows,key=lambda r:r[0]): print(f"{ts:.6f} {s}")
