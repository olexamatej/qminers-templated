import numpy as np, pandas as pd
d=dict(np.load('/tmp/r3bait/inserts.npz'))
pd.set_option('display.width',220)
for m in ['probe_penny','probe_join','joint6']:
    u=pd.read_pickle(f'/tmp/r3bait/{m}_fills.pkl'); rec=u.rec.astype(int).values
    u['spread']=np.where((d['I_bb'][rec]>0)&(d['I_ba'][rec]>0),d['I_ba'][rec]-d['I_bb'][rec],-1)
    u['grp']=np.where(u.cls.str.contains('IOC\\)'),'hidden IOC',np.where(u.cls.str.contains('LIMIT would'),'trap LIMIT',np.where(u.passive,'other passive','aggressive')))
    g=u.groupby(['grp',pd.cut(u.spread,[-2,1,2,3,100])],observed=True).agg(fills=('lots','size'),lots=('lots','sum'),pnl1=('m1.0','sum'),pnl30=('m30.0','sum'))
    g['tk/lot@1s']=(g.pnl1/g.lots).round(2); g['tk/lot@30s']=(g.pnl30/g.lots).round(2)
    print('=====',m,' (spread = no-us market spread when the counterparty arrived)'); print(g.to_string())
