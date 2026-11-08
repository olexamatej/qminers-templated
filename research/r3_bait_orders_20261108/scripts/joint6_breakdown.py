import numpy as np, pandas as pd
d=dict(np.load('/tmp/r3bait/inserts.npz'))
u=pd.read_pickle('/tmp/r3bait/joint6_fills.pkl')
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
rec=u.rec.astype(int).values
u['m_ins_t']=d['I_t'][rec]; u['age_ms']=(u.t-u.m_ins_t)*1e3
u['m_vol']=d['I_vol'][rec]; u['m_ioc']=d['I_ioc'][rec]
s=np.where(d['I_side'][rec],1,-1); own=np.where(d['I_side'][rec],d['I_bb'][rec],d['I_ba'][rec]); opp=np.where(d['I_side'][rec],d['I_ba'][rec],d['I_bb'][rec])
u['m_rel']=(d['I_px'][rec]-own)*s; u['m_through']=(d['I_px'][rec]-opp)*s
H=['m1.0','m5.0','m30.0']
def summ(x,by):
    g=x.groupby(by,observed=True); o=g.agg(fills=('lots','size'),lots=('lots','sum'),**{h:(h,'sum') for h in H})
    for h in H: o[h+'/lot']=(o[h]/o.lots).round(2)
    return o
print('== P0 LIMIT (market limit that would rest, crossed our quote) ==')
p0=u[u.cls.str.startswith('P0 hidden')&u.cls.str.contains('LIMIT')]
print(summ(p0,pd.cut(p0.m_rel,[-100,0,1,2,5,100])).to_string())
print('big ones:'); print(p0.sort_values('m30.0').head(8)[['t','price','sgn','lots','m_rel','m_through','m_vol','m1.0','m30.0']].to_string())
print('\n== A0 (we took a market order that never fills without us), by maker age at our fill ==')
a0=u[u.cls.str.startswith('A0')]; a1=u[u.cls.str.startswith('A1')]
bins=[-1,5,10,50,250,1000,5000,1e9]
print(summ(a0,pd.cut(a0.age_ms,bins)).to_string())
print('A1 for reference'); print(summ(a1,pd.cut(a1.age_ms,bins)).to_string())
print('\n== A0 by maker placement at its insert (rel to own best; + improves) ==')
print(summ(a0,pd.cut(a0.m_rel,[-100,-2,-1,0,1,100])).to_string())
print('\n== P2 (displaced) by taker type ==')
p2=u[u.cls.str.startswith('P2')]
p2=p2.assign(kind=np.where(p2.m_ioc,'IOC','LIMIT'),thr=pd.cut(-p2.m_through,[-100,0,1,2,5,1000]))
print(summ(p2,['kind','thr']).to_string())
