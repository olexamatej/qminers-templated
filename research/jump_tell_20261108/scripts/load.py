import numpy as np, pandas as pd
F='/home/lufy/hackathons/qminers/qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
def tape():
    df=pd.read_csv(F, dtype={'Operation':'category','Side':'category','Lifespan':'category'})
    return df
def l1():
    d=np.load('/home/lufy/hackathons/qminers/r2work/r2_l1.npz')
    return {k:d[k] for k in d.files}
