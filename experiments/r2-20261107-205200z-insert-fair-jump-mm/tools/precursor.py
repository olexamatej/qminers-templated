import numpy as np, json
F='../qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'
import pandas as pd
df = pd.read_csv(F)
d = np.load('r2_l1.npz'); t = d['t']; b = d['bid']; a = d['ask']; bv=d['bv']; av=d['av']
# order side lookup for cancels
side_of = dict(zip(df.OrderId[df.Operation=='Insert'], df.Side[df.Operation=='Insert']))
price_of = dict(zip(df.OrderId[df.Operation=='Insert'], df.Price[df.Operation=='Insert']))
cs = df.OrderId.map(side_of)
df['cside'] = np.where(df.Operation=='Cancel', cs, None)
# was cancelled order at the touch (price == best before event)?
prevb = np.concatenate([[0], b[:-1]]); preva = np.concatenate([[0], a[:-1]])
cp = df.OrderId.map(price_of).values
df['c_touch_b'] = (df.Operation=='Cancel') & (df.cside=='B') & (cp == prevb)
df['c_touch_a'] = (df.Operation=='Cancel') & (df.cside=='A') & (cp == preva)
df['ioc_b'] = ((df.Operation=='Insert') & (df.Lifespan=='F') & (df.Side=='B')) * df.Volume.fillna(0)
df['ioc_a'] = ((df.Operation=='Insert') & (df.Lifespan=='F') & (df.Side=='A')) * df.Volume.fillna(0)
tt = df.Time.values
cb = np.cumsum(df.c_touch_b.values); ca = np.cumsum(df.c_touch_a.values)
ib = np.cumsum(df.ioc_b.values); ia = np.cumsum(df.ioc_a.values)
def win(cum, t0, w):
    i1 = np.searchsorted(tt, t0, side='left') - 1; i0 = np.searchsorted(tt, t0 - w, side='left') - 1
    return cum[max(i1,0)] - cum[max(i0,0)]
jumps = json.load(open('jumps.json'))[1:]
# Define jump start more precisely: first time mid has moved >=10 from pre level
mid = (np.where(b>0,b,np.nan)+np.where(a>0,a,np.nan))/2
print('dir   t0       | sflow10s sflow1s sflow0.1s | touchcxl(stale-other) 1s  0.1s 0.03s | imb')
for j in jumps:
    s = np.sign(j['move']); t0 = j['t0']
    # refine start: first event after t0 where touch on stale side vanishes far
    for w in (10, 1, 0.1):
        pass
    sf = [s*(win(ib,t0+0.1,w)-win(ia,t0+0.1,w)) for w in (10,1,0.1)]
    stale = cb if s<0 else ca; other = ca if s<0 else cb
    cx = [(win(stale,t0+0.1,w), win(other,t0+0.1,w)) for w in (1,0.1,0.03)]
    i = np.searchsorted(t, t0) - 1
    imb = (bv[i]-av[i])/(bv[i]+av[i]+1e-9)*s
    print(f"{s:+.0f} {t0:9.3f} | {sf[0]:7.0f} {sf[1]:7.0f} {sf[2]:7.0f} | {cx[0]} {cx[1]} {cx[2]} | {imb:+.2f}")
# base rates
rng = np.random.default_rng(0)
ts = rng.uniform(100, 5900, 3000)
print('base: touch cancels per 1s side B mean', np.mean([win(cb,x,1) for x in ts]), 'per 0.1s', np.mean([win(cb,x,0.1) for x in ts]))
print('base: |flow| 1s', np.mean([abs(win(ib,x,1)-win(ia,x,1)) for x in ts]), ' 10s', np.mean([abs(win(ib,x,10)-win(ia,x,10)) for x in ts]))
