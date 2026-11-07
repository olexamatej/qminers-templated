"""Fire-count replay for the intensity gate (research sanity check, no simulator).

Replays strategy_r2vol.py's _ti counter logic over the extracted market-trade
stream for each fold's validation window with a fresh state (mirroring the
runner's reset account per fold). Reports triggered updates, gate activations
and the gated share of callbacks. Configs: JSON list of {name, params}.
"""
import json
import sys
from math import exp

import numpy as np

LN2 = 0.6931471805599453
TRAIN_START, TRAIN_END = 67, 3_600_000_000
FIRST = TRAIN_START + int((TRAIN_END - TRAIN_START) * 0.375)
FOLDS = [(FIRST + (TRAIN_END - FIRST) * k // 5, FIRST + (TRAIN_END - FIRST) * (k + 1) // 5)
         for k in range(5)]


def gate_stats(row_ts, t_row, t_ask, t_qty, row_lo, row_hi, mode, win, slow_hl, th, imb, hold):
    ti_t = [-1]
    ti_ba = [0]
    ti_bs = [0]
    ca = cb = 0
    i = 1
    slow = 0.0
    slow_t = 0
    pending = 0
    ti_side = 0
    ti_until = -1
    gate = False
    n_fire = n_act = n_gated = n_upd = 0
    was_on = False
    k = np.searchsorted(t_row, row_lo, side='left')
    n_tr = len(t_row)
    for ridx in range(row_lo, row_hi):
        now = int(row_ts[ridx])
        na = nb = 0
        while k < n_tr and t_row[k] == ridx:
            if t_ask[k]:
                na += int(t_qty[k])
            else:
                nb += int(t_qty[k])
            k += 1
        if na or nb:
            ca += na
            cb += nb
            pending += na + nb
            ti_t.append(now)
            ti_ba.append(ca)
            ti_bs.append(cb)
        cut = now - win
        n = len(ti_t)
        while i < n and ti_t[i] <= cut:
            i += 1
        if i > 5000:
            del ti_t[:i - 1]
            del ti_ba[:i - 1]
            del ti_bs[:i - 1]
            i = 1
        wa = ca - ti_ba[i - 1]
        wb = cb - ti_bs[i - 1]
        wv = wa + wb
        since = pending
        pending = 0
        if slow_t:
            dt = now - slow_t
            r = since / dt if dt else 0.0
            slow += (1.0 - exp(-LN2 * dt / slow_hl)) * (r - slow)
        slow_t = now
        gate = False
        trig = False
        if slow > 0.0:
            ratio = (wv / win) / slow
            if ratio > th:
                if mode == 1:
                    trig = True
                elif wb >= imb * wv:
                    ti_side = -1
                    trig = True
                elif wa >= imb * wv:
                    ti_side = 1
                    trig = True
        if trig:
            n_fire += 1
            ti_until = now + hold
        gate = trig or now < ti_until
        n_upd += 1
        if gate:
            n_gated += 1
            if not was_on:
                n_act += 1
            was_on = True
        else:
            was_on = False
    return {'fires': n_fire, 'activations': n_act, 'gated_updates': n_gated, 'updates': n_upd}


def main(npz_path, configs_path):
    d = np.load(npz_path)
    row_ts, t_row = d['row_ts'], d['t_row']
    t_ask, t_qty = d['t_ask'], d['t_qty']
    cfgs = json.load(open(configs_path))
    out = []
    for c in cfgs:
        p = dict(mode=1, win=500_000, slow_hl=30_000_000, th=5.0, imb=0.7, hold=0)
        m = c.get('params', {})
        p.update(mode=int(m.get('TI_MODE', 1)), win=int(m.get('TI_WIN_US', p['win'])),
                 slow_hl=int(m.get('TI_SLOW_US', p['slow_hl'])), th=float(m.get('TI_TH', p['th'])),
                 imb=float(m.get('TI_IMB', p['imb'])), hold=int(m.get('TI_HOLD_US', p['hold'])))
        folds = []
        for lo, hi in FOLDS:
            rl = int(np.searchsorted(row_ts, lo, side='left'))
            rh = int(np.searchsorted(row_ts, hi, side='left'))
            folds.append(gate_stats(row_ts, t_row, t_ask, t_qty, rl, rh, **p))
        tot = {k: sum(f[k] for f in folds) for k in ('fires', 'activations', 'gated_updates', 'updates')}
        tot['gated_share'] = round(tot['gated_updates'] / max(tot['updates'], 1), 4)
        out.append({'name': c['name'], 'params': m, 'total': tot, 'folds': folds})
        print(c['name'], tot, flush=True)
    with open(configs_path.replace('.json', '_fires.json'), 'w') as f:
        json.dump(out, f, indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
