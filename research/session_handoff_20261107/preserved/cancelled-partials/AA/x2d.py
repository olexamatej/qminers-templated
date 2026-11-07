import numpy as np, sys
sys.path.insert(0, '/tmp/push1m/AA')
from decomp8 import midf
for w in sys.argv[1:]:
    d = np.load(f'/tmp/push1m/AA/hb8_{w}.npz'); ev = d['ev']; D = d['diag']
    ok = (ev[:, 1] > 0) & (ev[:, 2] > ev[:, 1]); ev = ev[ok]
    t, m, before, at = midf(ev)
    ft, fs, fp, fq, fah, fpred, finv, fk, fb1, fa1 = D.T
    i = np.clip(np.searchsorted(ev[:, 0], ft, 'left') - 1, 0, len(ev) - 1); S = ev[i]
    b1, a1, bq, aq = S[:, 1], S[:, 2], S[:, 3], S[:, 4]
    lvl = np.where(fs > 0, b1 - fp, fp - a1); ownq = np.where(fs > 0, bq, aq); sp = a1 - b1
    zp = fs * S[:, 7]; red = fs * S[:, 8] < 0
    mk1 = fs * (at(ft + 1e6) - fp); mk5 = fs * (at(ft + 5e6) - fp); cap = fs * (before(ft) - fp)
    pas = (fk < 8) & (lvl == 0) & (sp == 1)
    print(f'== {w}: passive lvl0 spread1 fills; cells = lots / mk1 / mk5  (state = last event before fill)')
    qe = [0, 50, 150, 300, 600, 1200, 1e9]; ze = [-9, -0.6, -0.3, -0.1, 0.1, 0.3, 0.6, 9]
    print('ownq\\zp'.ljust(12) + ''.join(f'{f"[{ze[j]},{ze[j+1]})":>22}' for j in range(len(ze)-1)))
    for k in range(len(qe)-1):
        line = f'[{qe[k]:.0f},{qe[k+1]:.0f})'.ljust(12)
        for j in range(len(ze)-1):
            mm = pas & (ownq >= qe[k]) & (ownq < qe[k+1]) & (zp >= ze[j]) & (zp < ze[j+1])
            Q = fq[mm].sum()
            line += f'{Q:>8.0f}{(fq[mm]@mk1[mm]/Q if Q else 0):>7.2f}{(fq[mm]@mk5[mm]/Q if Q else 0):>7.2f}'
        print(line)
    print('by ahead (our market lots ahead at last snapshot), passive lvl0 s1: lots mk1 mk5')
    for lo, hi in [(-1, 0), (0, 1), (1, 50), (50, 200), (200, 600), (600, 1e9)]:
        mm = pas & (fah >= lo) & (fah < hi); Q = fq[mm].sum()
        print(f'  [{lo},{hi})  {Q:8.0f} {(fq[mm]@mk1[mm]/Q if Q else 0):6.2f} {(fq[mm]@mk5[mm]/Q if Q else 0):6.2f}  red-share {(fq[mm&red].sum()/Q if Q else 0):.2f}')
