import numpy as np, collections
d=dict(np.load('/tmp/r3bait/inserts.npz'))
t=d['I_t'];side=d['I_side'];px=d['I_px'];vol=d['I_vol'];ioc=d['I_ioc'];bb=d['I_bb'];ba=d['I_ba'];taken=d['I_taken']
print('inserts',len(t),'IOC',ioc.sum(),'LIMIT',(~ioc).sum())
nc = ioc & (taken==0)
print('IOC crossing',(ioc&(taken>0)).sum(),' IOC non-crossing',nc.sum(), ' IOC partial (taken<vol)',(ioc&(taken>0)&(taken<vol)).sum())
# position of non-crossing IOC vs touch, signed so positive = more aggressive. For buy: dist_to_opp = ba - px (>0 ticks short of the ask), rel_own = px - bb
s=np.where(side,1,-1)
opp=np.where(side,ba,bb); own=np.where(side,bb,ba)
short=(opp-px)*s   # ticks short of crossing
over=(px-own)*s    # ticks better than own-side best (>0 inside spread)
spread=ba-bb
for name,m in [('nonX IOC',nc),('crossing IOC',ioc&(taken>0))]:
    print('\n==',name,m.sum())
    print(' side buy share %.3f'%side[m].mean())
    print(' vol quantiles',np.percentile(vol[m],[5,25,50,75,95,99]), 'max',vol[m].max())
    print(' spread at arrival', collections.Counter(spread[m]).most_common(8))
    print(' ticks short of opposite best', collections.Counter(short[m]).most_common(15))
    print(' ticks vs own-side best (+ = inside spread)', collections.Counter(over[m]).most_common(15))
