"""Paired comparison of the two server 1 s PnL curves stored next to this script (same hidden R3 tape, markPrice 10034)."""
import csv, numpy as np, os
H=os.path.dirname(os.path.abspath(__file__))
def curve(d):
    r=list(csv.DictReader(open(os.path.join(H,d,'pnl.csv'))))
    return np.array([float(x['elapsed_s']) for x in r]), np.array([float(x['pnl']) for x in r])
t,a=curve('joint6_server'); t2,b=curve('d2_server'); assert np.array_equal(t,t2)
da=np.diff(a); db=np.diff(b); dd=db-da
print('final: joint6 %.2f  d2 %.2f  delta %.2f' % (a[-1], b[-1], b[-1]-a[-1]))
big=da<=-2000
print('joint6 1 s drops <= -2000: %d, sum %.0f; d2 in same seconds %.0f; delta %.0f' % (big.sum(), da[big].sum(), db[big].sum(), dd[big].sum()))
idx=np.where(big)[0]; win=np.zeros(len(dd),bool)
for i in idx: win[max(0,i-5):i+6]=True
print('+-5 s around drops: delta %.0f over %d s; elsewhere: delta %.0f over %d s' % (dd[win].sum(), win.sum(), dd[~win].sum(), (~win).sum()))
for i in idx: print(f'  t={t[i+1]:7.0f}  joint6 {da[i]:8.0f}  d2 {db[i]:8.0f}  delta(+-5 s) {dd[max(0,i-5):i+6].sum():8.0f}')
q=np.argsort(dd); print('largest 1 s deltas:', [(int(t[k+1]), int(dd[k])) for k in list(q[:4])+list(q[-4:])])
