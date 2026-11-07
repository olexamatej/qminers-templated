import numpy as np, sys
d = np.load('r2_l1.npz')
t, b, a = d['t'], d['bid'].astype(float), d['ask'].astype(float)
# forward-fill sides when empty
bf = b.copy(); af = a.copy()
for arr in (bf, af):
    bad = arr <= 0
    idx = np.where(~bad, np.arange(len(arr)), 0); np.maximum.accumulate(idx, out=idx); arr[:] = arr[idx]
mid = (bf + af) / 2
lines = open('../qminers-templated/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv').read().split('\n')[1:]
def show(t0, w=1.0):
    i0 = np.searchsorted(t, t0 - w); i1 = np.searchsorted(t, t0 + w)
    # biggest cumulative move over 30 ms window
    best = (0, i0)
    for j in range(i0, i1):
        k = np.searchsorted(t, t[j] + 0.03)
        mv = mid[min(k, len(t)-1)] - mid[j]
        if abs(mv) > abs(best[0]): best = (mv, j)
    mv, j0 = best
    print(f'==== near {t0}: 30ms move {mv:+.1f} starting t={t[j0]:.6f} mid {mid[j0]}')
    for j in range(max(0, j0 - 12), min(len(t), j0 + 28)):
        print(f'   {lines[j]:48s} | bid {b[j]:6.0f} ({d["bv"][j]:4d}) ask {a[j]:6.0f} ({d["av"][j]:4d}) mid {mid[j]:7.1f}')
for t0 in [float(x) for x in sys.argv[1:]]:
    show(t0)
