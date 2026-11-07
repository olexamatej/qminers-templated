import numpy as np, sys
sys.path.insert(0, '/tmp/push1m/AA')
from decomp8 import midf, W
o = np.load('/tmp/push1m/B/oracle_labels.npz'); OF = o['fills'].astype(float)
def state(ev, t):
    i = np.clip(np.searchsorted(ev[:, 0], t, 'left') - 1, 0, len(ev) - 1)
    return ev[i]
def tab(title, key, edges, groups):
    print(f'-- {title}')
    hdr = f"{'bucket':<16}" + ''.join(f"{g[0]+' lots':>12}{'mk1':>7}{'mk5':>7}{'val5':>9}" for g in groups)
    print(hdr)
    for lo, hi in edges:
        line = f"[{lo},{hi})".ljust(16)
        for nm, k, q, mk1, mk5 in groups:
            m = (k >= lo) & (k < hi)
            Q = q[m].sum()
            line += f"{Q:>12.0f}{(np.sum(mk1[m]*q[m])/Q if Q else 0):>7.2f}{(np.sum(mk5[m]*q[m])/Q if Q else 0):>7.2f}{np.sum(mk5[m]*q[m]):>9.0f}"
        print(line)
for w in sys.argv[1:]:
    d = np.load(f'/tmp/push1m/AA/hb8_{w}.npz'); ev = d['ev']; D = d['diag']
    ok = (ev[:, 1] > 0) & (ev[:, 2] > ev[:, 1]); ev = ev[ok]
    t, m, before, at = midf(ev)
    lo, hi = W[w]
    ft, fs, fp, fq, fah, fpred, finv, fk, fb1, fa1 = D.T
    om = (OF[:, 0] >= lo * 1e6) & (OF[:, 0] < hi * 1e6) & (OF[:, 4] == 0)
    ot, os_, op, oq = OF[om, 0], OF[om, 1], OF[om, 2], OF[om, 3]
    out = {}
    for nm, (tt, ss, pp, qq, mask) in {'HB8': (ft, fs, fp, fq, fk < 8), 'ORA': (ot, os_, op, oq, np.ones(len(ot), bool))}.items():
        tt, ss, pp, qq = tt[mask], ss[mask], pp[mask], qq[mask]
        S = state(ev, tt)
        b1, a1, bq, aq, bq2, aq2, pred = S[:, 1], S[:, 2], S[:, 3], S[:, 4], S[:, 5], S[:, 6], S[:, 7]
        lvl = np.where(ss > 0, b1 - pp, pp - a1)
        ownq = np.where(ss > 0, bq, aq); oppq = np.where(ss > 0, aq, bq)
        sp = a1 - b1
        zp = ss * pred
        tsl = (tt - S[:, 20]) / 1e3
        mk1 = ss * (at(tt + 1e6) - pp); mk5 = ss * (at(tt + 5e6) - pp)
        out[nm] = dict(lvl=lvl, ownq=ownq, oppq=oppq, sp=sp, zp=zp, tsl=tsl, q=qq, mk1=mk1, mk5=mk5, own2=np.where(ss > 0, bq2, aq2))
    print(f'===================== window {w} (passive/make fills, state = last event before the fill)')
    for L in (0, 1):
        g = [(nm, None, out[nm]['q'][out[nm]['lvl'] == L], out[nm]['mk1'][out[nm]['lvl'] == L], out[nm]['mk5'][out[nm]['lvl'] == L]) for nm in ('HB8', 'ORA')]
        def G(key):
            return [(nm, out[nm][key][out[nm]['lvl'] == L], out[nm]['q'][out[nm]['lvl'] == L], out[nm]['mk1'][out[nm]['lvl'] == L], out[nm]['mk5'][out[nm]['lvl'] == L]) for nm in ('HB8', 'ORA')]
        tab(f'lvl {L} by side*pred', 'zp', [(-9, -0.6), (-0.6, -0.3), (-0.3, -0.1), (-0.1, 0.1), (0.1, 0.3), (0.3, 0.6), (0.6, 9)], G('zp'))
        tab(f'lvl {L} by own-touch market queue (before fill)', 'ownq', [(0, 50), (50, 150), (150, 300), (300, 600), (600, 1200), (1200, 99999)], G('ownq'))
        tab(f'lvl {L} by opposite-touch queue', 'oppq', [(0, 100), (100, 300), (300, 600), (600, 1200), (1200, 99999)], G('oppq'))
        tab(f'lvl {L} by spread', 'sp', [(1, 2), (2, 3), (3, 99)], G('sp'))
        tab(f'lvl {L} by ms since last mid change', 'tsl', [(0, 20), (20, 100), (100, 300), (300, 1000), (1000, 1e9)], G('tsl'))
