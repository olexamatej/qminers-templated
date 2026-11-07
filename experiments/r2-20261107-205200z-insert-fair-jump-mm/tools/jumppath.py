import numpy as np, json
d = np.load('r2_l1.npz')
t, b, a = d['t'], d['bid'], d['ask']
jumps = json.load(open('jumps.json'))
offs = [-0.5, -0.1, -0.02, 0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.0, 5.0]
print('offsets(s):', offs)
for j in jumps[1:]:
    t0 = j['t0']
    row = []
    for o in offs:
        i = np.searchsorted(t, t0 + o, side='right') - 1
        row.append(f"{b[i]}/{a[i]}")
    print(f"{t0:9.3f} {j['move']:+6.1f}: " + ' '.join(row))
