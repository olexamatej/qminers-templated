import pandas as pd, numpy as np
df=pd.read_pickle('/tmp/r2jump/tape.pkl')
T=df.Time.values; bid=df.bid.values.astype(float); ask=df.ask.values.astype(float)
for arr in (bid,ask):
    bad=arr<=0; idx=np.where(~bad,np.arange(len(arr)),0); np.maximum.accumulate(idx,out=idx); arr[:]=arr[idx]
mid=(bid+ask)/2
ins=df[df.Operation=='Insert'][['OrderId','Time','Side','Volume','Price','Lifespan']].set_index('OrderId')
c=df[df.Operation=='Cancel'].copy()
c=c[c.OrderId.isin(ins.index)]
c['Side']=ins.loc[c.OrderId,'Side'].values; c['Volume']=ins.loc[c.OrderId,'Volume'].values; c['Price']=ins.loc[c.OrderId,'Price'].values
c['age']=c.Time.values-ins.loc[c.OrderId,'Time'].values
i=c.index.values
# distance from own-side best just before cancel (row i-1 state)
pb=np.where(c.Side.values=='B', bid[i-1], ask[i-1])
c['dist']=np.where(c.Side.values=='B', pb-c.Price.values, c.Price.values-pb)
sgn=np.where(c.Side.values=='A',1,-1)  # ask wall pulled -> expect up
def fwd(h):
    k=np.searchsorted(T,T[i]+h,side='right')-1
    return (mid[k]-mid[i])*sgn
for h in (0.05,0.1,0.2,0.5,1,5):
    c[f'f{h}']=fwd(h)
pd.set_option('display.width',250)
print('remaining-volume caveat: Volume is original insert size (may be partly filled)')
for V in (500,1000,2000,5000,10000):
    s=c[(c.Volume>=V)&(c.dist<=20)]
    print(f'V>={V:5d} visible n={len(s):5d} | mean signed fwd mid (ticks): '+' '.join(f'{h}s:{s[f"f{h}"].mean():+6.2f}' for h in (0.05,0.1,0.2,0.5,1,5)),
          '| P(f0.2>=10)=%.3f P(f0.2<=-10)=%.3f'%((s['f0.2']>=10).mean(),(s['f0.2']<=-10).mean()))
c.to_pickle('/tmp/r2jump/cancels.pkl')
