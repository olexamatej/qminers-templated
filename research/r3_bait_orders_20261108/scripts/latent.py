"""R3 TRAIN ONLY. 'Latent' market flow that trades nothing (or less) in the tape but would fill a quote of ours:
non-crossing IOCs, IOC residuals, touch-improving limits. Markout for a hypothetical passive counterparty filled at the
order's limit price (best case for that counterparty). Ticks per lot, sign: + = counterparty earns."""
import sys, numpy as np, pandas as pd
d = dict(np.load(sys.argv[1] if len(sys.argv) > 1 else '/tmp/r3bait/inserts.npz'))
t=d['I_t'];side=d['I_side'];px=d['I_px'];vol=d['I_vol'];ioc=d['I_ioc'];bb=d['I_bb'];ba=d['I_ba'];taken=d['I_taken']
Rt=d['R_t']; ok=(d['R_bb']>0)&(d['R_ba']>0); Rt=Rt[ok]; mid=((d['R_bb']+d['R_ba'])/2.0)[ok]
def mid_at(ts):
    j=np.searchsorted(Rt,ts,side='right')-1; return mid[np.clip(j,0,len(mid)-1)]
s=np.where(side,1,-1); own=np.where(side,bb,ba); opp=np.where(side,ba,bb)
both=(bb>0)&(ba>0); spread=np.where(both,ba-bb,-1)
rel=(px-own)*s; short=(opp-px)*s
cats={
 'nonX IOC at/behind own best':  ioc&(taken==0)&both&(rel<=0),
 'nonX IOC inside spread':       ioc&(taken==0)&both&(rel>0),
 'IOC residual (swept, leftover)':ioc&(taken>0)&(taken<vol),
 'LIMIT improving touch (rests)': (~ioc)&(taken==0)&both&(rel>0),
 'ref: crossing IOC (all)':      ioc&(taken>0),
 'ref: LIMIT joining touch':     (~ioc)&(taken==0)&both&(rel==0),
}
H=[0.005,0.05,0.25,1.0,5.0,30.0]
rows=[]
for name,m in cats.items():
    q=np.where(ioc&(taken>0),vol-taken,vol)[m] if 'residual' in name else vol[m]
    r=dict(cat=name,n=int(m.sum()),per_min=round(m.sum()/60,1),lots=int(q.sum()),med_lots=float(np.median(q)) if m.any() else 0,
           buy_share=round(side[m].mean(),3), med_spread=float(np.median(spread[m])) if m.any() else 0)
    for h in H:
        # counterparty sold to a buyer at px (s=+1) -> earns px - mid(t+h); bought from seller -> mid - px
        mk=-s[m]*(mid_at(t[m]+h)-px[m])
        r[f'{h}s']=round(float(np.average(mk,weights=q)),3)
        r[f'{h}s/order']=round(float(mk.mean()),3)
    rows.append(r)
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
df=pd.DataFrame(rows).set_index('cat')
print('lot-weighted ticks/lot for a passive counterparty at the order limit price:')
print(df[['n','per_min','lots','med_lots','buy_share','med_spread']+[f'{h}s' for h in H]].to_string())
print('\nequal-weight per order:')
print(df[[f'{h}s/order' for h in H]].to_string())
