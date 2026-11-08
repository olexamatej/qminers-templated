"""For take fills: does mid reach px + sign*k (proxy for a passive TP fill) within W s, and what is the hold markout otherwise?"""
import pickle, sys
import numpy as np
data = pickle.load(open(sys.argv[1], 'rb'))
for gated in (1, 0):
    print('gated' if gated else 'ungated', 'takes')
    for k in (1, 2, 3):
        for W in (1, 3, 10):
            hit_n = lots = 0; tp_val = hold_val = 0.0
            for f in data:
                t, mid = f['cb'][:, 0], f['cb'][:, 1]
                for r in f['fills']:
                    if r[4] != 1 or r[7] != gated: continue
                    ts, sg, px, q = r[0], r[1], r[2], r[3]
                    i0 = np.searchsorted(t, ts, side='right'); i1 = np.searchsorted(t, ts + W * 1e6, side='right')
                    i30 = min(np.searchsorted(t, ts + 30e6, side='left'), len(t) - 1)
                    path = sg * (mid[i0:i1] - px)
                    hold = sg * (mid[i30] - px)
                    lots += q; hold_val += q * hold
                    # passive ask at px+k fills once mid exceeds px+k (ask moved through our level)
                    if len(path) and path.max() >= k + 0.5:
                        hit_n += 1; tp_val += q * k
                    else:
                        tp_val += q * hold
            print(f'  k={k} W={W:2d}s  hit {hit_n:4d}  TP-policy {tp_val/lots:+.2f}/lot vs hold-30s {hold_val/lots:+.2f}/lot  lots {lots:.0f}')
