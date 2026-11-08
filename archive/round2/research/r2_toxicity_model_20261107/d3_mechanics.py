"""D3 mechanics probe (design only): how the slow signal and the per-side limit controller behave.

Not a benchmark and not a tuning run: PnL is deliberately NOT printed or stored. One native replay of
the TSL0+VOL21 strategy file on an R2 *prefix* window (default [67 us, 1350 s), i.e. before fold 1's
validation window), with a recorder subclass that only reads state. Reports:
  * slow-signal statistics for several EMA time constants (sign switches/min, |slow| quantiles,
    time share above a deadband, overlap with the VOL21 flag, forward market-mid move in the
    direction of the signal at 1/10/30 s);
  * passive fill roles (increase / reduce / flip) and inventory sign changes;
  * when the D3 limit flags are on: how often the per-side limit is active, and "leaks"
    (passive fills that leave inventory beyond the per-side limit, i.e. old resting orders).
Usage (cwd outside the repo):
  python d3_mechanics.py <strategy.py> <coef: r1|fit.json> <params-json> <out.json> [start_us end_us]
"""
import json
import sys
from bisect import bisect_right
from pathlib import Path

import os
ROOT = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get('D3_DATA', ROOT / 'data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'))
TAUS = (3_000_000, 10_000_000, 30_000_000)
TRAIN_END = 3_600_000_000


def main():
    strat_path, coef_src, params, out = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]), Path(sys.argv[4])
    start = int(sys.argv[5]) if len(sys.argv) > 5 else 67
    end = int(sys.argv[6]) if len(sys.argv) > 6 else 1_350_000_041
    assert end <= TRAIN_END
    from simulator.main import load_strategy_from_file
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    from simulator.models import OrderStatus
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    cls = load_strategy_from_file(strat_path, parameters={}).__class__
    FILL = (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED)
    cb = []      # t, mid, pred, slow(own), vsum, inv, lim_b, lim_s, ema3, ema10, ema30
    fills = []   # t, sign, qty, kind, inv_before, lim_b, lim_s, slow, vsum

    class Rec(cls):
        def on_order_book_change(self, snapshot, trades):
            cls.on_order_book_change(self, snapshot, trades)
            now = snapshot.timestamp_us
            b1 = a1 = 0
            for o in snapshot.bids:
                if o.owner == 'market':
                    b1 = o.price
                    break
            for o in snapshot.asks:
                if o.owner == 'market':
                    a1 = o.price
                    break
            if not (b1 and a1 and a1 > b1):
                return
            e = self._e
            for k, tau in enumerate(TAUS):
                dt = now - e['t']
                a = dt / (dt + tau) if e['t'] else 1.0
                e['v'][k] += a * (self.pred - e['v'][k])
            e['t'] = now
            cb.append((now, 0.5 * (a1 + b1), self.pred, self.slow, self.vsum, self.inv,
                       self.lim[0], self.lim[1], *e['v']))

        def on_private_order_update(self, event):
            o = self.orders.get(event.order_id)
            if o is not None and event.status in FILL:
                fills.append((event.timestamp_us, o[0], event.filled_quantity, o[4], self.inv,
                              self.lim[0], self.lim[1], self.slow, self.vsum, event.fill_price,
                              self._e['v'][1]))
            cls.on_private_order_update(self, event)

    s = Rec()
    s._e = {'t': 0, 'v': [0.0] * len(TAUS)}
    for k, v in params.items():
        setattr(s, k, v)
    if coef_src != 'r1':
        fit = json.load(open(coef_src))
        s.COEF, s.INTERCEPT = tuple(fit['coef']), fit['intercept']
    cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                           max_potential_position=1000, position_breach_penalty_per_second=10000.)
    ExchangeSimulator(s, cfg).run(DATA, start_us=start, end_us=end)   # result (PnL) intentionally ignored

    T = [r[0] for r in cb]
    M = [r[1] for r in cb]
    dur = (T[-1] - T[0]) / 1e6

    def w(i):  # duration weight of callback i
        return (T[i + 1] - T[i]) / 1e6 if i + 1 < len(T) else 0.0

    def mid_at(t):
        j = bisect_right(T, t) - 1
        return M[j]

    rep = {'window_us': [start, end], 'params': params, 'coef': coef_src, 'callbacks': len(cb),
           'duration_s': dur}
    flag = [r[4] > 21.0 + 1e-9 for r in cb]
    rep['vol_flag_time_share'] = sum(w(i) for i in range(len(cb)) if flag[i]) / dur
    sigs = {'pred': 2}
    sigs.update({f'ema{tau // 1_000_000}s': 8 + k for k, tau in enumerate(TAUS)})
    sig_rep = {}
    for name, col in sigs.items():
        x = [r[col] for r in cb]
        ax = sorted(abs(v) for v in x)
        q = {p: ax[int(p / 100 * (len(ax) - 1))] for p in (50, 80, 90, 95)}
        sw = sum(1 for i in range(1, len(x)) if (x[i] > 0) != (x[i - 1] > 0))
        d = {}
        for p in (80, 90):
            th = q[p]
            on = [abs(v) > th for v in x]
            share = sum(w(i) for i in range(len(x)) if on[i]) / dur
            onflag = sum(w(i) for i in range(len(x)) if on[i] and flag[i])
            flagt = sum(w(i) for i in range(len(x)) if flag[i])
            entries = sum(1 for i in range(1, len(x)) if on[i] and not on[i - 1])
            # sign switches of the *active direction* (enter on one side after the other)
            last, dirsw = 0, 0
            for i in range(len(x)):
                if on[i]:
                    sg = 1 if x[i] > 0 else -1
                    if last and sg != last:
                        dirsw += 1
                    last = sg
            fwd = {}
            for h in (1_000_000, 10_000_000, 30_000_000):
                acc, n, hit = 0.0, 0, 0
                nxt = T[0]
                for i in range(len(x)):
                    if T[i] < nxt or T[i] + h >= T[-1]:
                        continue
                    nxt = T[i] + 1_000_000          # sample at most once per second
                    if not on[i]:
                        continue
                    dm = (mid_at(T[i] + h) - M[i]) * (1 if x[i] > 0 else -1)
                    acc += dm
                    n += 1
                    hit += dm > 0
                fwd[f'{h // 1_000_000}s'] = {'n': n, 'mean_ticks': acc / n if n else None,
                                             'hit': hit / n if n else None}
            d[f'p{p}'] = {'threshold': th, 'time_share': share, 'entries_per_min': entries / dur * 60,
                          'dir_switches_per_min': dirsw / dur * 60,
                          'P(flag|on)': onflag / share / dur if share else None,
                          'P(on|flag)': onflag / flagt if flagt else None, 'fwd_mid_in_signal_dir': fwd}
        pos = sum(w(i) for i in range(len(x)) if x[i] > 0) / dur
        mean = sum(w(i) * x[i] for i in range(len(x))) / dur
        sig_rep[name] = {'abs_q': q, 'sign_switches_per_min': sw / dur * 60, 'time_share_positive': pos,
                         'time_mean': mean, 'deadband': d}
    rep['signals'] = sig_rep
    # online == offline: strategy's own slow (col 3) vs the recorder's independent EMA of the same pred
    if params.get('SLOW_EMA_US') in TAUS:
        k = TAUS.index(params['SLOW_EMA_US'])
        g = params.get('SLOW_GAIN', 1.0)
        rep['max_abs_online_slow_minus_offline_ema'] = max(abs(r[3] - g * r[8 + k]) for r in cb)
        lk, l0, lo = params.get('LIM_K', 0.0), params.get('LIM0', 1.0), params.get('LIM_LO', -1.0)
        if lk:
            bad = 0
            for r in cb:
                x = lk * r[3]
                fb = min(1.0, max(lo, l0 + x))
                fs = min(1.0, max(lo, l0 - x))
                bad += (int(100 * fb), int(100 * fs)) != (r[6], r[7])
            rep['callbacks_with_limit_mismatch_vs_offline_formula'] = bad
    rep['mid_drift_ticks'] = M[-1] - M[0]
    rep['mean_1s_mid_move_ticks'] = rep['mid_drift_ticks'] / dur
    if os.environ.get('D3_SIGNAL_ONLY'):   # fold windows: signal mechanics only, no fill/markout output
        rep.pop('passive_markouts_by_role_and_ema10', None)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rep, indent=1))
        return

    roles = {'increase': [0, 0], 'reduce': [0, 0], 'flip': [0, 0], 'take': [0, 0], 'unwind': [0, 0]}
    leaks = [0, 0]
    flagged_passive = [0, 0]
    against_slow_flip = [0, 0]
    D10 = float(params.get('_D10', 0.15))   # |ema10| deadband used only for the markout split
    mk = {}
    for t, sg, q, kind, ib, lb, ls, slow, vs, px, e10 in fills:
        if kind in (8, 9):
            continue
        ia = ib + sg * q
        r = 'increase' if sg * ib >= 0 else ('reduce' if sg * ia <= 0 else 'flip')
        al = 'strong_with' if (abs(e10) > D10 and sg * e10 > 0) else (
            'strong_against' if abs(e10) > D10 else 'weak')
        fl = 'flag' if vs > 21.0 + 1e-9 else 'calm'
        for key in ((r, al), (r, al, fl)):
            k = '|'.join(key)
            m = mk.setdefault(k, {'fills': 0, 'lots': 0, 'mk1s': 0.0, 'mk5s': 0.0, 'mk30s': 0.0})
            m['fills'] += 1
            m['lots'] += q
            for h in (1, 5, 30):
                th = min(t + h * 1_000_000, T[-1])
                m[f'mk{h}s'] += q * sg * (mid_at(th) - px)
    for m in mk.values():
        for h in (1, 5, 30):
            m[f'mk{h}s_per_lot'] = round(m.pop(f'mk{h}s') / m['lots'], 3)
    rep['passive_markouts_by_role_and_ema10'] = dict(sorted(mk.items()))
    for t, sg, q, kind, ib, lb, ls, slow, vs, px, e10 in fills:
        ia = ib + sg * q
        if kind == 8:
            r = 'take'
        elif kind == 9:
            r = 'unwind'
        elif sg * ib >= 0:
            r = 'increase'
        elif sg * ia <= 0:
            r = 'reduce'
        else:
            r = 'flip'
        roles[r][0] += 1
        roles[r][1] += q
        if kind not in (8, 9):
            if vs > 21.0 + 1e-9:
                flagged_passive[0] += 1
                flagged_passive[1] += q
            if sg * ia > (lb if sg > 0 else ls):
                leaks[0] += 1
                leaks[1] += q
            if r == 'flip' and sg * slow < 0:
                against_slow_flip[0] += 1
                against_slow_flip[1] += q
    inv = [r[5] for r in cb]
    rep['fills'] = {'roles_count_lots': roles, 'passive_lots_with_vol_flag': flagged_passive,
                    'passive_fills_beyond_side_limit(leaks)': leaks,
                    'flip_fills_against_own_slow_sign': against_slow_flip,
                    'inventory_sign_changes_per_min': sum(1 for i in range(1, len(inv))
                                                          if (inv[i] > 0) != (inv[i - 1] > 0)
                                                          and inv[i] != 0) / dur * 60}
    lim_act = sum(w(i) for i in range(len(cb)) if cb[i][6] < 100 or cb[i][7] < 100) / dur
    lim_sw = sum(1 for i in range(1, len(cb))
                 if (cb[i][6] < 100, cb[i][7] < 100) != (cb[i - 1][6] < 100, cb[i - 1][7] < 100))
    rep['limits'] = {'time_share_any_side_limited': lim_act, 'limit_state_changes_per_min': lim_sw / dur * 60}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: rep[k] for k in ('callbacks', 'duration_s', 'vol_flag_time_share', 'limits')}))


if __name__ == '__main__':
    main()
