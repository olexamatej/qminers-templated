"""Decompose passive-fill markouts by spread/role/vol flag/inventory action for R2 refit WF folds.

Input: .npz files from quote_state_replay.py (<dir>/<policy>_f<k>.npz). Optional cross-check of the
fill sequence against the read-only refit full logs (<logs>/<policy>-f<k>/fills.csv).
Definitions (measurement, not realized PnL):
  passive  = order kind < 8 (0 join touch, 1 improve inside by one tick, <0 behind touch)
  spread_send = market-only a1-b1 at the callback that sent the order; spread_fill = same at the last
                callback strictly before the fill (fills are delivered before that event's public callback)
  flag_send / flag_fill = trailing 10 s sum|dmid| > 21 at those callbacks (VOL21 rule, market-only mid)
  action   = increase / reduce / flip from inventory before the fill (flip: crosses zero)
  edge0    = sign*(mid_pre - price);  mo_h = sign*(mid(t+h) - price), mid(t+h) = last callback <= t+h,
             clipped at fold end;  contributions are per-lot values times lots (tick*lot = PnL units)
Usage: python spread_tox_decomp.py <npz_dir> <out.json> [logs_dir]
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

POL = ['tsl0', 'vol21', 'volred', 'A_e2', 'B_e2vols1', 'C_e2vol', 'noimp']
LOGNAME = {'tsl0': 'tsl0', 'vol21': 'vol21', 'volred': 'vol21red'}
EPI = (2040e6, 2160e6)  # F2 episode named by the lead (absolute tape time)


def load(d, pol, f):
    z = np.load(d / f'{pol}_f{f}.npz')
    meta = json.loads(str(z['meta']))
    cb, sends, fills = z['cb'], z['sends'], z['fills']
    ok = (cb[:, 1] > 0) & (cb[:, 2] > 0)
    t, b1, a1 = cb[ok, 0], cb[ok, 1], cb[ok, 2]
    mid = 0.5 * (b1 + a1)
    # trailing 10 s sum |dmid| at each callback (same rule as VOL21)
    dm = np.abs(np.diff(mid, prepend=mid[0]))
    cum = np.cumsum(dm)
    j = np.searchsorted(t, t - 10e6, side='right') - 1
    vs = cum - np.where(j >= 0, cum[np.clip(j, 0, None)], 0.0)
    return meta, t, b1, a1, mid, vs, sends, fills, cb


def fill_table(d, pol, f):
    meta, t, b1, a1, mid, vs, sends, fills, cb = load(d, pol, f)
    sd = {int(s[0]): s for s in sends}
    end = meta['validation'][1]
    rows = []
    for (tf, oid, sg, px, q, kind, invb) in fills:
        k = np.searchsorted(t, tf, side='left') - 1
        if k < 0:
            continue
        s = sd.get(int(oid))
        sp_send = (s[3] - s[2]) if s is not None and s[2] > 0 and s[3] > 0 else np.nan
        fl_send = bool(s[4] > 21 + 1e-9) if s is not None else None
        def mo(h):
            th = min(tf + h, end - 1)
            kk = np.searchsorted(t, th, side='right') - 1
            return sg * (mid[kk] - px)
        if invb * sg < 0:
            act = 'flip' if q > abs(invb) else 'reduce'
        else:
            act = 'increase'
        role = 'take' if kind == 8 else 'unwind' if kind == 9 else 'improve' if kind >= 1 else 'join' if kind == 0 else 'behind'
        rows.append(dict(t=tf, sign=sg, price=px, q=q, kind=kind, role=role, act=act,
                         sp_send=sp_send, sp_fill=a1[k] - b1[k], fl_send=fl_send, fl_fill=bool(vs[k] > 21 + 1e-9),
                         edge0=sg * (mid[k] - px), mo1=mo(1e6), mo5=mo(5e6), epi=EPI[0] <= tf < EPI[1]))
    return meta, rows, (t, mid, vs, cb)


def agg(rows, key):
    out = defaultdict(lambda: dict(n=0, lots=0.0, edge0=0.0, mo1=0.0, mo5=0.0))
    for r in rows:
        a = out[key(r)]
        a['n'] += 1; a['lots'] += r['q']
        for h in ('edge0', 'mo1', 'mo5'):
            a[h] += r[h] * r['q']
    return {str(k): {kk: round(v, 2) for kk, v in a.items()} for k, a in sorted(out.items(), key=lambda x: str(x[0]))}


def spcls(x):
    return 'na' if x != x else ('s1' if x == 1 else 's2+')


def occupancy(t, mid, vs, b1a1, end):
    # duration-weighted share of time per (spread class, flag) state from callbacks
    tt, b1, a1 = b1a1
    dur = np.diff(np.append(tt, end))
    sp = a1 - b1
    res = {}
    for s_name, sm in (('s1', sp == 1), ('s2+', sp >= 2)):
        for fl_name, fm in (('flag', vs > 21 + 1e-9), ('noflag', vs <= 21 + 1e-9)):
            res[f'{s_name}|{fl_name}'] = round(float(dur[sm & fm].sum() / dur.sum()), 4)
    return res


def crosscheck(rows, logs, pol, f):
    p = Path(logs) / f'{LOGNAME[pol]}-f{f}' / 'fills.csv'
    if not p.exists():
        return None
    lg = [(float(r['t_us']), float(r['sign']), float(r['price']), float(r['qty']), float(r['kind']))
          for r in csv.DictReader(open(p))]
    mine = [(r['t'], r['sign'], r['price'], r['q'], r['kind']) for r in rows]
    return {'log_fills': len(lg), 'replay_fills': len(mine), 'identical_sequence': sorted(lg) == sorted(mine)}


def main():
    d, outp = Path(sys.argv[1]), Path(sys.argv[2])
    logs = sys.argv[3] if len(sys.argv) > 3 else None
    out = {'definitions': __doc__, 'policies': {}}
    allrows = {}
    for pol in POL:
        pr = []
        pinfo = {'folds': {}}
        for f in range(1, 6):
            meta, rows, (t, mid, vs, cb) = fill_table(d, pol, f)
            ok = (cb[:, 1] > 0) & (cb[:, 2] > 0)
            for r in rows:
                r['fold'] = f
            pr += rows
            fi = {'pnl': meta['pnl'], 'penalty': round(meta['penalty'], 2),
                  'occupancy': occupancy(t, mid, vs, (cb[ok, 0], cb[ok, 1], cb[ok, 2]), meta['validation'][1])}
            if logs and pol in LOGNAME:
                fi['crosscheck_refit_log'] = crosscheck(rows, logs, pol, f)
            pinfo['folds'][f] = fi
        allrows[pol] = pr
        pas = [r for r in pr if r['role'] in ('join', 'improve', 'behind')]
        key4 = lambda r: (spcls(r['sp_send']), r['role'], 'flag' if r['fl_send'] else 'noflag', r['act'])
        key3 = lambda r: (spcls(r['sp_send']), r['role'], 'flag' if r['fl_send'] else 'noflag')
        keyf = lambda r: (spcls(r['sp_fill']), r['role'], 'flag' if r['fl_fill'] else 'noflag')
        pinfo['passive_all_by_send_state'] = agg(pas, key3)
        pinfo['passive_all_by_send_state_action'] = agg(pas, key4)
        pinfo['passive_all_by_fill_state'] = agg(pas, keyf)
        pinfo['passive_by_fold_send_state'] = {f: agg([r for r in pas if r['fold'] == f], key3) for f in range(1, 6)}
        pinfo['passive_F2_episode_by_send_state'] = agg([r for r in pas if r['epi']], key3)
        pinfo['passive_F2_episode_by_send_state_action'] = agg([r for r in pas if r['epi']], key4)
        pinfo['takes_unwinds_all'] = agg([r for r in pr if r['role'] in ('take', 'unwind')], lambda r: (r['role'], r['act']))
        pinfo['takes_unwinds_F2_episode'] = agg([r for r in pr if r['role'] in ('take', 'unwind') and r['epi']], lambda r: (r['role'], r['act']))
        out['policies'][pol] = pinfo
    outp.write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
