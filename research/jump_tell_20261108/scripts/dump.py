import sys, numpy as np, pandas as pd
sys.path.insert(0,'/tmp/r2jump'); from load import tape, l1
df=tape(); L=l1()
df['bid']=L['bid']; df['ask']=L['ask']; df['bv']=L['bv']; df['av']=L['av']
df.to_pickle('/tmp/r2jump/tape.pkl')
print(df.head()); print(df.Operation.value_counts(), df.Lifespan.value_counts())
print('volume quantiles', df[df.Operation=='Insert'].Volume.quantile([.5,.9,.99,.999,1]).to_dict())
