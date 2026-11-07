import numpy as np, pandas as pd, sys
z=np.load('logs/hmm/tape_train.npz'); d=z['data']; cols=list(z['columns'])
c={k:d[:,i].astype(float) for i,k in enumerate(cols)}
ok=(c['bid']>0)&(c['ask']>0)
for k in c: c[k]=c[k][ok]
ts=c['ts']; mid=(c['bid']+c['ask'])/2
qi=(c['bq']-c['aq'])/(c['bq']+c['aq'])
tr=pd.read_csv(sys.argv[1])
u=tr[(tr.maker_owner=='user')|(tr.taker_owner=='user')].copy()
u['maker']=u.maker_owner=='user'
# user side: if user is maker, user side opposite of taker_side; taker_side 'A' means taker was ask (seller)?
# taker_side is the taker's side: B buy / A sell
u['sign']=np.where(u.maker, np.where(u.taker_side=='A',1,-1), np.where(u.taker_side=='B',1,-1))
t=u.timestamp_us.values
pre=np.searchsorted(ts,t,side='left')-1
u['qi_pre']=qi[pre]*u.sign  # >0 means imbalance favours our side (our fill side queue bigger)
u['sp_pre']=(c['ask']-c['bid'])[pre]
u['mid_pre']=mid[pre]
for h in [0.1,1,5,30]:
    idx=np.searchsorted(ts,t+int(h*1e6),side='right')-1
    u[f'mo{h}']=u.sign*(mid[idx]-u.price)*u.quantity
print('fills',len(u),'vol',u.quantity.sum(),'maker vol',u[u.maker].quantity.sum())
print('total markout per lot', {h: round(u[f'mo{h}'].sum()/u.quantity.sum(),3) for h in [0.1,1,5,30]})
print('edge vs pre mid per lot', (u.sign*(u.mid_pre-u.price)*u.quantity).sum()/u.quantity.sum())
u['qbin']=pd.cut(u.qi_pre,[-1.01,-.8,-.5,-.2,.2,.5,.8,1.01])
g=u.groupby('qbin',observed=True).agg(vol=('quantity','sum'),mo1=('mo1','sum'),mo5=('mo5','sum'),mo30=('mo30','sum'))
for h in ['mo1','mo5','mo30']: g[h+'_pl']=g[h]/g.vol
print(g)
