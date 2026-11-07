"""Market-only R2 train observations and causal pre-jump diagnostics, no orders."""
import argparse
from array import array
from collections import deque
import hashlib
import json
from pathlib import Path
import time

import numpy as np

END = 3_600_000_000
PREFIX = 1_350_000_041
FOLDS = [PREFIX, 1_800_000_032, 2_250_000_024, 2_700_000_016, 3_150_000_008, END]
COLS = ['t', 'mid', 'spread', 'bidq', 'askq', 'biddepth', 'askdepth', 'flow100', 'volume100']


def extract(target):
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    from simulator.strategy import BaseStrategy
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'

    class Observe(BaseStrategy):
        def __init__(self):
            super().__init__()
            self.rows = array('d')
            self.flow = deque()
            self.sf = self.vf = 0

        def on_order_book_change(self, s, trades):
            t = s.timestamp_us
            for tr in trades:
                signed = tr.quantity * (1 if tr.book_side == 'ask' else -1)
                self.flow.append((t, signed, tr.quantity))
                self.sf += signed
                self.vf += tr.quantity
            while self.flow and self.flow[0][0] < t - 100_000:
                _, signed, volume = self.flow.popleft()
                self.sf -= signed
                self.vf -= volume
            bids = [o for o in s.bids if o.owner == 'market']
            asks = [o for o in s.asks if o.owner == 'market']
            b = bids[0].price if bids else 0
            a = asks[0].price if asks else 0
            valid = b > 0 and a > b
            self.rows.extend((t, (a+b)/2 if valid else np.nan, a-b if valid else np.nan,
                              sum(o.quantity for o in bids if o.price == b),
                              sum(o.quantity for o in asks if o.price == a),
                              sum(o.quantity for o in bids), sum(o.quantity for o in asks),
                              self.sf, self.vf))

        def on_private_order_update(self, e):
            raise AssertionError('Observer has no orders')

    obs = Observe()
    cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                           max_potential_position=1000, position_breach_penalty_per_second=10000.)
    start = time.monotonic()
    result = ExchangeSimulator(obs, cfg).run(Path('data/round2.csv'), start_us=67, end_us=END)
    rows = np.frombuffer(obs.rows, dtype=np.float64).reshape(-1, len(COLS))
    np.savez_compressed(target, rows=rows)
    return {'rows': len(rows), 'seconds': time.monotonic()-start, 'engine': ExchangeSimulator.__module__,
            'result': result.model_dump(), 'columns': COLS,
            'dataset_sha256': hashlib.sha256(Path('data/round2.csv').read_bytes()).hexdigest()}


def past_indices(t, lag):
    return np.searchsorted(t, t-lag, side='right')-1


def features(rows):
    t, m, sp, bq, aq, bd, ad, flow, volume = rows.T
    ix = np.maximum(past_indices(t, 100_000), 0)
    qi = (bq-aq)/np.maximum(bq+aq, 1)
    # Ask thinning is upward pressure; bid thinning downward. Level changes remain visible.
    depletion = (aq[ix]-aq)/np.maximum(aq[ix], 1)-(bq[ix]-bq)/np.maximum(bq[ix], 1)
    return {'queue': qi, 'depletion': depletion, 'flow': flow,
            'drift': m-m[ix], 'spread': sp}


def diagnostic(rows):
    t, m = rows[:, 0].astype(np.int64), rows[:, 1]
    valid = np.isfinite(m)
    grid = np.arange(67, END, 5000, dtype=np.int64)
    ix = np.searchsorted(t, grid, side='right')-1
    ix = np.maximum(ix, 0)
    sample = (grid >= t[0]) & valid[ix]
    feat = features(rows)
    prefix = sample & (grid >= 100_067) & (grid+1_000_000 < PREFIX)
    scored = sample & (grid >= PREFIX)
    out = {'callbacks': len(t), 'duplicate_timestamps': int(np.sum(np.diff(t)==0)),
           'invalid_book_callbacks': int((~valid).sum()),
           'callback_gap_us_quantiles': dict(zip(['p50','p90','p99'],np.quantile(np.diff(t), [.5,.9,.99]).tolist())),
           'horizons': {}, 'alarms': {}}
    labels = {}
    for h in [5000, 100_000, 1_000_000]:
        endix = np.maximum(np.searchsorted(t, grid+h, side='right')-1, 0)
        ret = m[endix]-m[ix]
        eligible = prefix & (grid+h < PREFIX) & valid[endix]
        threshold = max(1., float(np.quantile(np.abs(ret[eligible]), .99)))
        eligible_score = scored & (grid+h < END) & valid[endix]
        # Purge endpoints crossing each fold end.
        for boundary in FOLDS[1:]:
            eligible_score &= ~((grid < boundary) & (grid+h >= boundary))
        label = (np.abs(ret) >= threshold) & eligible_score
        labels[h] = (label, ret, eligible_score)
        out['horizons'][str(h)] = {'threshold_ticks': threshold, 'prefix_samples': int(eligible.sum()),
                                  'scored_samples': int(eligible_score.sum()), 'jump_samples': int(label.sum()),
                                  'base_rate': float(label.sum()/eligible_score.sum())}
    label, ret, eligible = labels[100_000]
    pos = np.flatnonzero(label)
    groups = np.split(pos, np.flatnonzero(np.diff(grid[pos]) > 1_000_000)+1)
    groups = [g for g in groups if len(g)]
    # First changing tick AFTER earliest pre-jump anchor defines onset, not threshold crossing.
    changing = np.flatnonzero(valid[1:] & valid[:-1] & (np.diff(m)!=0))+1
    onsets = []
    for g in groups:
        p = int(np.searchsorted(changing, ix[g[0]]+1))
        if p < len(changing):
            j = changing[p]
            if t[j] <= grid[g[0]]+100_000:
                onsets.append((int(j), int(np.sign(ret[g[0]])), int(g[0])))
    out['episodes'] = len(groups)
    out['onsets'] = len(onsets)
    out['episode_start_seconds'] = [round(float(grid[g[0]]/1e6),6) for g in groups]
    for name, values in feat.items():
        score = np.abs(values[ix]) if name != 'spread' else values[ix]
        threshold = float(np.quantile(score[prefix & np.isfinite(score)], .95))
        # Strict > avoids 95th-percentile zero ties producing 100% duty.
        alarm = (np.abs(values) > threshold) if name != 'spread' else values > threshold
        active = alarm[ix] & eligible
        prec = float(np.sum(active & label)/max(active.sum(),1))
        leads, late, matched, already = [], 0, 0, 0
        fold_coverage = [0]*5
        fold_counts = [0]*5
        for j, sign, anchor in onsets:
            fj = min(int(np.searchsorted(FOLDS, t[j], side='right')-1),4)
            fold_counts[fj] += 1
            lo = np.searchsorted(t, t[j]-100_000, side='left')
            hi = np.searchsorted(t, t[j]-5000, side='right')
            # Every selected callback is before onset; exact 5ms activation wins next row.
            cand = np.arange(lo, min(hi,j))
            good = alarm[cand]
            if name != 'spread':
                good &= np.sign(values[cand]) == sign
            if np.any(good):
                first = cand[good][0]
                leads.append(int(t[j]-t[first]))
                fold_coverage[fj] += 1
                # Pressure since before onset may follow an earlier price move.
                before = np.searchsorted(t, t[first]-100_000, side='right')-1
                already += int(before>=0 and m[first] != m[before])
            else:
                cand = np.arange(max(lo,hi), j)
                good = alarm[cand]
                if name != 'spread':
                    good &= np.sign(values[cand]) == sign
                late += int(np.any(good))
            # Comparable nonjump anchors in the same second phase, shifted +5 s.
            control = grid[anchor]+5_000_000
            c = np.searchsorted(t, control, side='right')-1
            if 0 <= c < len(t) and t[c] < END-100_000:
                matched += int(alarm[c] and (name=='spread' or np.sign(values[c])==sign))
        out['alarms'][name] = {'prefix_p95_threshold': threshold,
                               'time_duty': float(active.sum()/eligible.sum()),
                               'forward100ms_precision': prec,
                               'forward100ms_recall': float(np.sum(active & label)/max(label.sum(),1)),
                               'timely_episode_coverage': len(leads)/max(len(onsets),1),
                               'timely_episodes': len(leads), 'late_only_episodes': late,
                               'lead_us_quantiles': np.quantile(leads,[0,.5,1]).tolist() if leads else [],
                               'timely_with_previous100ms_move': already,
                               'shift5s_same_direction_alarm_count': matched,
                               'fold_timely': fold_coverage, 'fold_episodes': fold_counts}
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--extract', action='store_true')
    p.add_argument('--out', default='experiments/evidence/r2-jump-risk/market-diagnostic')
    args = p.parse_args()
    cache = Path('logs/r2_jump_risk/market_train.npz')
    evidence = Path(args.out)
    evidence.mkdir(parents=True, exist_ok=True)
    if args.extract:
        metadata = extract(cache)
        (evidence/'extraction.json').write_text(json.dumps(metadata, indent=2))
    rows = np.load(cache)['rows']
    out = diagnostic(rows)
    (evidence/'diagnostic.json').write_text(json.dumps(out, indent=2))
    print(json.dumps({k:v for k,v in out.items() if k!='episode_start_seconds'},indent=2))


if __name__ == '__main__':
    main()
