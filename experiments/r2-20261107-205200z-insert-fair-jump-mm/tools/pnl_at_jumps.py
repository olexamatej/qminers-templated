import numpy as np, json, sys
p = np.loadtxt(sys.argv[1], delimiter=',', skiprows=1)
ts, pnl = p[:,0], p[:,1]
jumps = json.load(open('jumps.json'))[1:]
def at(x):
    return pnl[min(np.searchsorted(ts, x), len(ts)-1)]
tot = 0
for j in jumps:
    t0 = j['t0']
    d = at(t0+2) - at(t0-1)
    tot += d
    print(f"{t0:9.1f} move {j['move']:+6.1f}  pnl change [-1s,+2s]: {d:+9.0f}   [+2s,+12s]: {at(t0+12)-at(t0+2):+9.0f}")
print('total across jumps', tot)
for blk in range(0, 6000, 600):
    print(f'{blk}-{blk+600}: {at(blk+600)-at(blk):+.0f}')
