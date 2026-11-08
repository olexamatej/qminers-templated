import sys, numpy as np, pandas as pd
d=dict(np.load('/tmp/r3bait/inserts.npz')); ok=(d['R_bb']>0)&(d['R_ba']>0); Rt=d['R_t'][ok]; sp=(d['R_ba']-d['R_bb'])[ok]
def inv(dr):
    tr=pd.read_csv(f'{dr}/trades.csv',dtype={'taker_order_id':str,'maker_order_id':str}); u=tr[(tr.taker_owner=='user')|(tr.maker_owner=='user')].copy()
    u['t']=u.timestamp_us/1e6; u['sgn']=np.where(u.maker_owner=='user',np.where(u.taker_side=='A',1,-1),np.where(u.taker_side=='B',1,-1)); u['inv']=(u.sgn*u.quantity).cumsum(); return u
for f,on,mv in ((1,1359.684,73),(5,3190.215,52.5),(3,2617.224,-96)):
    a=inv(f'/tmp/r3bait/folds/f{f}_base'); b=inv(f'/tmp/r3bait/folds/f{f}_w5')
    w=(Rt>=on-5)&(Rt<on); first5=Rt[w][sp[w]>=5][:1]; first4=Rt[w][sp[w]>=4][:1]
    at=lambda u,t: int(u[u.t<t].inv.iloc[-1]) if (u.t<t).any() else 0
    print(f'fold {f} jump {on:.1f}s move {mv:+}: spread>=4 first at {first4[0]-on if len(first4) else None:+.2f}s, >=5 at {first5[0]-on if len(first5) else None:+.2f}s')
    for k in (-5,-3,-2,-1,-0.5,-0.005):
        print(f'   t{k:+6.3f}s  C003 inv {at(a,on+k):5d}   w5 inv {at(b,on+k):5d}')
