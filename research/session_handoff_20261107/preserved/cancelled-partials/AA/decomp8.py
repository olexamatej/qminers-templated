import numpy as np, sys
W = {'a': (0, 2400), 'b': (2400, 4800), 'c': (4800, 7200)}
o = np.load('/tmp/push1m/B/oracle_labels.npz')
OF = o['fills'].astype(float)
def load(w, path=None):
    d = np.load(path or f'/tmp/push1m/AA/hb8_{w}.npz')
    ev = d['ev']; diag = d['diag']
    return d, ev, diag
def midf(ev):
    ok = (ev[:, 1] > 0) & (ev[:, 2] > ev[:, 1])
    t = ev[ok, 0]; m = (ev[ok, 1] + ev[ok, 2]) / 2
    def before(x):  # mid strictly before time x
        i = np.searchsorted(t, x, 'left') - 1
        return m[np.clip(i, 0, len(m) - 1)]
    def at(x):
        i = np.searchsorted(t, x, 'right') - 1
        return m[np.clip(i, 0, len(m) - 1)]
    return t, m, before, at
def rows(name, t, s, px, q, before, at, mend, tot=None):
    m0 = before(t); cap = s * (m0 - px)
    Q = q.sum()
    r = [name, len(t), Q, np.sum(cap * q) / max(Q, 1)]
    for h in (0.2, 1, 5):
        mk = s * (at(t + h * 1e6) - px); r.append(np.sum(mk * q) / max(Q, 1))
    r.append(np.sum(s * q * (mend - px)))  # total contribution to PnL
    r.append(np.sum(cap * q))
    return r
def show(rs):
    print(f"{'bucket':<26}{'fills':>7}{'lots':>9}{'cap/lot':>8}{'mk.2':>7}{'mk1':>7}{'mk5':>7}{'PnL_to_end':>11}{'capture':>10}")
    for r in rs:
        print(f"{r[0]:<26}{r[1]:>7}{r[2]:>9.0f}{r[3]:>8.3f}{r[4]:>7.3f}{r[5]:>7.3f}{r[6]:>7.3f}{r[7]:>11.0f}{r[8]:>10.0f}")
for w in sys.argv[1:]:
    d, ev, D = load(w)
    t, m, before, at = midf(ev)
    mend = m[-1]
    print(f'===== window {w}: HB8 pnl {float(d["pnl"]):.0f} pen {float(d["pen"]):.0f}  events {len(ev)}')
    ft, fs, fp, fq, fah, fpred, finv, fk, fb1, fa1 = D.T
    lvl = np.where(fs > 0, fb1 - fp, fp - fa1)  # vs own-side touch at last callback
    rs = [rows('ALL', ft, fs, fp, fq, before, at, mend)]
    for nm, mk in [('take', fk == 8), ('unwind', fk == 9), ('passive', fk < 8)]:
        rs.append(rows(nm, ft[mk], fs[mk], fp[mk], fq[mk], before, at, mend))
    pm = fk < 8
    for L in (-1, 0, 1, 2):
        mk = pm & (lvl == L) if L < 2 else pm & (lvl >= 2)
        rs.append(rows(f' passive lvl {L}', ft[mk], fs[mk], fp[mk], fq[mk], before, at, mend))
    red = fs * finv < 0
    rs.append(rows(' passive reducing', ft[pm & red], fs[pm & red], fp[pm & red], fq[pm & red], before, at, mend))
    rs.append(rows(' passive increasing', ft[pm & ~red], fs[pm & ~red], fp[pm & ~red], fq[pm & ~red], before, at, mend))
    show(rs)
    tot = rs[0][7]
    cap = rs[0][8]
    # decomposition: capture + sel5 (mk5-cap) + carry beyond 5s
    m5 = np.sum(fs * fq * (at(ft + 5e6) - fp))
    print(f'HB8 decomposition: capture {cap:.0f}  0-5s selection {m5-cap:.0f}  carry>5s {tot-m5:.0f}  gross {tot:.0f}  penalty {float(d["pen"]):.0f} net {tot-float(d["pen"]):.0f} (engine {float(d["pnl"]):.0f})')
    # oracle restricted to the window
    lo, hi = W[w]
    om = (OF[:, 0] >= lo * 1e6) & (OF[:, 0] < hi * 1e6)
    ot, os_, op, oq, ok = OF[om, 0], OF[om, 1], OF[om, 2], OF[om, 3], OF[om, 4]
    curve = o['curve']
    def cv(x):
        i = np.searchsorted(curve[:, 0], x * 1e6, 'right') - 1
        return curve[max(i, 0), 1]
    print(f'--- oracle (continuous train run) on window {w}: curve PnL {cv(hi)-cv(lo):.0f}')
    rs = [rows('ALL', ot, os_, op, oq, before, at, mend)]
    for nm, k in (('make', 0), ('take', 1), ('guard', 2)):
        mk = ok == k
        rs.append(rows(nm, ot[mk], os_[mk], op[mk], oq[mk], before, at, mend))
    ob1 = OF[om, 5]; oa1 = OF[om, 6]
    olvl = np.where(os_ > 0, ob1 - op, op - oa1)
    for L in (-1, 0, 1, 2):
        mk = (ok == 0) & ((olvl == L) if L < 2 else (olvl >= 2))
        rs.append(rows(f' make lvl {L}', ot[mk], os_[mk], op[mk], oq[mk], before, at, mend))
    show(rs)
    # oracle inventory at window start (approx: sum of fills before lo)
    pre = OF[:, 0] < lo * 1e6
    inv0 = np.sum(OF[pre, 1] * OF[pre, 3])
    cap = rs[0][8]; m5 = np.sum(os_ * oq * (at(ot + 5e6) - op)); tot = rs[0][7] + inv0 * (mend - before(lo * 1e6 + 1))
    print(f'oracle decomposition: inv0 {inv0:.0f} capture {cap:.0f}  0-5s selection {m5-cap:.0f}  carry>5s {tot-m5:.0f} gross {tot:.0f}')
