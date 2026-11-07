"""Falsification diagnostics on logged replays (read-only on lead logs). Usage: analyse.py <mid.npz> <logdir>..."""
import json, sys
import numpy as np
z = np.load(sys.argv[1]); t = z['t']; b = z['b1'].astype(float); a = z['a1'].astype(float); m = (a + b) / 2
FOLDS = [(1350000041, 1800000032), (1800000032, 2250000024), (2250000024, 2700000016), (2700000016, 3150000008), (3150000008, 3600000000)]
W = 10_000_000; TH = 21.0
cum = np.r_[0, np.cumsum(np.abs(np.diff(m)))]
j = np.searchsorted(t, t - W, side='right') - 1; j = np.maximum(j, 0)
vol = cum - cum[j]                       # path over (t-W, t] as in strategy (drops changes with ts <= now-W)
net = m - m[j]
cumb = np.r_[0, np.cumsum(np.abs(np.diff(b)))]; volb = cumb - cumb[j]
out = {}
dt = np.diff(np.r_[t, 3600000000])
for k, (lo, hi) in enumerate(FOLDS, 1):
    s = (t >= lo) & (t < hi)
    on = vol[s] > TH + 1e-9
    out[f'F{k}'] = dict(duty_time=float((dt[s] * on).sum() / dt[s].sum()),
                        abs_net_move_10s_mean_on=float(np.abs(net[s][on]).mean()), path_per_hour=float((cum[s][-1] - cum[s][0]) / ((hi - lo) / 3.6e9)),
                        mid_start=float(m[s][0]), mid_end=float(m[s][-1]))
print(json.dumps(out, indent=1))
def at(x, tt):  # value of state x just before/at tt (last callback with t <= tt)
    i = np.searchsorted(t, tt, side='right') - 1
    return x[np.maximum(i, 0)]
def mo(tt, h):
    return at(m, tt + h)
res = {}
for d in sys.argv[2:]:
    f = np.genfromtxt(d + '/fills.csv', delimiter=',', names=True)
    pas = (f['kind'] <= 1)
    ft = f['t_us']; sg = f['sign']; q = f['qty']; p = f['price']
    vf = at(vol, ft - 1); flag = vf > TH + 1e-9           # state before the fill
    nt = np.abs(at(net, ft - 1)); sp = f['a1'] - f['b1']
    r = {}
    for h, nm in ((1e6, '1s'), (5e6, '5s'), (30e6, '30s')):
        r['mo' + nm] = sg * (mo(ft, h) - p)
    r['edge0'] = sg * (at(m, ft - 1) - p)
    def summ(sel):
        L = q[sel].sum()
        return dict(lots=int(L), **{k2: (float((v[sel] * q[sel]).sum() / L) if L else None) for k2, v in r.items()},
                    lot_mo30_total=float((r['mo30s'][sel] * q[sel]).sum()))
    inc = np.abs(f['inv_before'] + sg * q) > np.abs(f['inv_before'])
    rr = dict(passive_on=summ(pas & flag), passive_off=summ(pas & ~flag), take_on=summ(~pas & flag), take_off=summ(~pas & ~flag),
              passive_on_increase=summ(pas & flag & inc), passive_on_reduce=summ(pas & flag & ~inc))
    # trend strata within passive
    for lo_, hi_, nm in ((0, 1.01, 'trend<=1'), (1.01, 3.01, 'trend1-3'), (3.01, 1e9, 'trend>3')):
        st = pas & (nt >= lo_) & (nt < hi_)
        rr[nm] = dict(on=summ(st & flag), off=summ(st & ~flag))
    for spv in (1, 2):
        st = pas & ((sp == 1) if spv == 1 else (sp > 1))
        rr[f'spread{"1" if spv == 1 else ">1"}'] = dict(on=summ(st & flag), off=summ(st & ~flag))
    fb = at(volb, ft - 1) > TH / 2
    rr['bidonly_vol>10.5'] = dict(on=summ(pas & fb), off=summ(pas & ~fb))
    # inventory exposure while flag on
    bk = np.genfromtxt(d + '/book.csv', delimiter=',', names=True)
    bt = bk['t_us']; bon = at(vol, bt) > TH + 1e-9; bdt = np.diff(np.r_[bt, bt[-1]])
    rr['abs_inv_time_mean_on'] = float((np.abs(bk['inv']) * bdt * bon).sum() / (bdt * bon).sum())
    rr['abs_inv_time_mean_off'] = float((np.abs(bk['inv']) * bdt * ~bon).sum() / (bdt * ~bon).sum())
    # MTM of inventory accrued during flag-on vs off: inv * dmid between book callbacks
    dm = np.diff(np.r_[(bk['b1'] + bk['a1']) / 2])
    pnl_inv = bk['inv'][:-1] * dm
    rr['inv_mtm_on'] = float(pnl_inv[bon[:-1]].sum()); rr['inv_mtm_off'] = float(pnl_inv[~bon[:-1]].sum())
    res[d.rstrip('/').split('/')[-1]] = rr
print(json.dumps(res, indent=1))
