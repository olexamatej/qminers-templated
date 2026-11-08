"""Summaries for spread_vs_toxicity_confound.md from decomp.json (spread_tox_decomp.py output)
and the instrumented replays (episode PnL decomposition). Usage: python summarize.py <npz_dir> <decomp.json>"""
import json, sys
from pathlib import Path
import numpy as np

d = json.load(open(sys.argv[2]))['policies']
npz = Path(sys.argv[1])
H = ('mo1', 'mo5')


def grp(cells, flag=None, sp=None, role=None):
    s = {h: 0.0 for h in ('lots',) + H}
    for k, v in cells.items():
        kk = eval(k)
        if (sp is None or kk[0] == sp) and (role is None or kk[1] in role) and (flag is None or kk[2] == flag):
            for h in s:
                s[h] += v[h]
    return s


def split(pa, pb, sec, fold=None):
    ca = d[pa][sec] if fold is None else d[pa][sec][str(fold)]
    cb = d[pb][sec] if fold is None else d[pb][sec][str(fold)]
    res = {}
    for name, kw in (('s1|flag|join', dict(sp='s1', flag='flag', role=('join',))),
                     ('s1|flag|behind', dict(sp='s1', flag='flag', role=('behind',))),
                     ('s2+|flag|join+improve', dict(sp='s2+', flag='flag', role=('join', 'improve'))),
                     ('s2+|flag|behind', dict(sp='s2+', flag='flag', role=('behind',))),
                     ('noflag(all)', dict(flag='noflag')), ('total', {})):
        a, b = grp(ca, **kw), grp(cb, **kw)
        res[name] = {h: round(b[h] - a[h]) for h in H}
    return res


print('## Avoided passive markout (cand - base, tick*lots; + = cand loses less), cells by SEND state')
for pa, pb, lab in (('tsl0', 'vol21', 'VOL21-TSL0'), ('A_e2', 'C_e2vol', 'C-A'), ('A_e2', 'B_e2vols1', 'B-A'),
                    ('tsl0', 'A_e2', 'A-TSL0'), ('tsl0', 'noimp', 'noimp-TSL0'), ('tsl0', 'volred', 'VOLRED-TSL0')):
    print(lab, 'ALL', split(pa, pb, 'passive_all_by_send_state'))
    print(lab, 'F2-episode', split(pa, pb, 'passive_F2_episode_by_send_state'))
    for f in range(1, 6):
        print('   ', lab, 'F%d' % f, split(pa, pb, 'passive_by_fold_send_state', f))
print()
print('## Within-policy per-lot markout (mo1, mo5) by send state, flag vs noflag; per fold')
for pol in ('tsl0', 'A_e2', 'noimp'):
    for f in ['all', 1, 2, 3, 4, 5]:
        cells = d[pol]['passive_all_by_send_state'] if f == 'all' else d[pol]['passive_by_fold_send_state'][str(f)]
        row = []
        for sp, role in (('s1', ('join',)), ('s1', ('behind',)), ('s2+', ('join',)), ('s2+', ('improve',))):
            for fl in ('flag', 'noflag'):
                g = grp(cells, flag=fl, sp=sp, role=role)
                row.append('%s/%s/%s %5.0fL %+.2f %+.2f' % (sp, role[0][:4], fl[:2], g['lots'],
                           g['mo1'] / g['lots'] if g['lots'] else 0, g['mo5'] / g['lots'] if g['lots'] else 0))
        print(pol, f, ' | '.join(row))

print()
print('## F2 episode [2040,2160) s: PnL and mid-based decomposition per policy')
for pol in ('tsl0', 'vol21', 'volred', 'A_e2', 'B_e2vols1', 'C_e2vol', 'noimp'):
    z = np.load(npz / f'{pol}_f2.npz')
    cb, fills = z['cb'], z['fills']
    ok = (cb[:, 1] > 0) & (cb[:, 2] > 0)
    t, mid, inv = cb[ok, 0], 0.5 * (cb[ok, 1] + cb[ok, 2]), cb[ok, 3]
    w = (t >= 2040e6) & (t < 2160e6)
    idx = np.where(w)[0]
    mtm = float(np.sum(inv[idx[:-1]] * np.diff(mid[idx])))
    fw = fills[(fills[:, 0] >= 2040e6) & (fills[:, 0] < 2160e6)]
    k = np.searchsorted(t, fw[:, 0], side='left') - 1
    edge = float(np.sum(fw[:, 2] * (mid[k] - fw[:, 3]) * fw[:, 4]))
    tk = fw[:, 5] >= 8
    flips = int(np.sum(np.sign(inv[idx[1:]]) * np.sign(inv[idx[:-1]]) < 0))
    at_lim = float(np.mean(np.abs(inv[idx]) >= 100))
    print(pol, 'mid %.1f->%.1f' % (mid[idx[0]], mid[idx[-1]]), 'edge_at_fill %.0f' % edge, 'inv_mtm %.0f' % mtm,
          'sum %.0f' % (edge + mtm), 'take_edge %.0f' % float(np.sum(fw[tk, 2] * (mid[k[tk]] - fw[tk, 3]) * fw[tk, 4])),
          'lots %d' % fw[:, 4].sum(), 'sign_changes_cb %d' % flips, 'share|inv|>=100 %.2f' % at_lim,
          'mean_inv*sign(dmid_window) %.1f' % float(np.mean(inv[idx]) * np.sign(mid[idx[-1]] - mid[idx[0]])))
