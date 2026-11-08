import sys, pandas as pd, numpy as np
df=pd.read_pickle('/tmp/r2jump/tape.pkl')
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
t0=float(sys.argv[1]); a=float(sys.argv[2]); b=float(sys.argv[3])
w=df[(df.Time>=t0-a)&(df.Time<=t0+b)].copy()
w['dt_ms']=((w.Time-t0)*1000).round(2)
w['mid']=(w.bid+w.ask)/2
# for cancels, attach the original order's side/price/volume
ins=df[df.Operation=='Insert'].set_index('OrderId')
c=w.Operation=='Cancel'
w.loc[c,'Side']=ins.loc[w.loc[c,'OrderId'],'Side'].values
w.loc[c,'Price']=ins.loc[w.loc[c,'OrderId'],'Price'].values
w.loc[c,'Volume']=ins.loc[w.loc[c,'OrderId'],'Volume'].values
w['age_s']=np.nan
w.loc[c,'age_s']=(w.loc[c,'Time'].values-ins.loc[w.loc[c,'OrderId'],'Time'].values).round(3)
print(w[['dt_ms','Operation','OrderId','Side','Volume','Price','Lifespan','age_s','bid','bv','ask','av']].to_string(index=False))
