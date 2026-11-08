"""Public-only aggressor residual diagnostic; no economic actions."""
import csv
from collections import Counter
import importlib.util
import json
from pathlib import Path
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'research/ifj_niche_wave_20261107/baseline_181377.py'
spec = importlib.util.spec_from_file_location('baseline', BASE)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def detect(snapshot, trades, previous, max_id):
    takers = {}
    for t in trades:
        if t.taker_owner == 'market':
            takers[t.taker_order_id] = takers.get(t.taker_order_id, 0) + t.quantity
    rows = []
    ids = set()
    new_max = max_id
    for side, orders in ((1, snapshot.bids), (-1, snapshot.asks)):
        for o in orders:
            if o.owner != 'market':
                continue
            ids.add(o.order_id)
            k = int(o.order_id)
            new_max = max(new_max, k)
            if o.order_id in previous:
                continue
            kind = 1 if o.order_id in takers else (0 if k > max_id else 2)
            rows.append((side, kind, o.price, o.quantity, takers.get(o.order_id, 0)))
    return rows, ids, new_max


class Recorder(m.InsertFairMM):
    def __init__(self):
        super().__init__()
        self.QUOTE = self.TAKE_TH = self.SNIPE = self.IMPJ_K = 0
        self.events = []
        self.market_taker_ids = set()
        self.trade_count = 0
        self.all_rest_join_count = 0
        self.callback_count = 0
        self.public_previous = set()
        self.public_max = -1
        self.start_recording()

    def send_order(self, request):
        raise AssertionError('no-action send')

    def cancel_order(self, oid):
        raise AssertionError('no-action cancel')

    def modify_order(self, oid, quantity):
        raise AssertionError('no-action modify')

    def on_order_book_change(self, snapshot, trades):
        self.callback_count += 1
        takers = {t.taker_order_id for t in trades if t.taker_owner == "market"}
        self.market_taker_ids.update(takers)
        self.trade_count += len(trades)
        self.all_rest_join_count += sum(o.owner == "market" and o.order_id in takers for o in snapshot.bids + snapshot.asks)
        rows, self.public_previous, self.public_max = detect(snapshot, trades, self.public_previous, self.public_max)
        super().on_order_book_change(snapshot, trades)
        if not snapshot.bids or not snapshot.asks or self.a1 <= self.b1:
            return
        for row in rows:
            self.events.append((snapshot.timestamp_us, self.last_mid, self.pred, self.a1-self.b1) + row)


def analyze(events, mids):
    t, mid, pred, spread, sign, kind = (events[:, i] for i in range(6))
    valid = (t >= 60e6) & (t + 500000 < mids[-1, 0])
    late = mids[np.searchsorted(mids[:, 0], t+5000, side='right')-1, 1]
    end = mids[np.searchsorted(mids[:, 0], t+500000, side='right')-1, 1]
    y = sign*(end-late)
    early = sign*(late-mid)
    bins = np.round(sign*pred*2).astype(int)
    blocks = []
    all_diff = []
    summary = {}
    for k, name in ((0,'passive'), (1,'sweep_rest'), (2,'depth_reveal')):
        mask = valid & (kind == k)
        summary[name] = dict(n=int(mask.sum()), signed_5ms=float(early[mask].mean()) if mask.any() else None,
                             signed_5_to_500ms=float(y[mask].mean()) if mask.any() else None)
    for start in (0,450,900):
        mask = valid & (t >= start*1e6) & (t < (start+450)*1e6)
        controls = {}
        for i in np.flatnonzero(mask & (kind == 0)):
            controls.setdefault((bins[i],spread[i]), []).append(y[i])
        diffs = []
        for i in np.flatnonzero(mask & (kind == 1)):
            c = controls.get((bins[i],spread[i]), [])
            if len(c) >= 10:
                diffs.append(float(y[i]-np.mean(c)))
        all_diff.extend(diffs)
        blocks.append(dict(start_s=start, matched=len(diffs), excess_ticks=float(np.mean(diffs)) if diffs else None))
    excess = float(np.mean(all_diff)) if all_diff else None
    passed = (summary['sweep_rest']['n'] >= 200 and len(all_diff) >= 100 and excess >= .1
              and sum(b['excess_ticks'] is not None and b['excess_ticks'] > 0 for b in blocks) >= 2
              and blocks[-1]['excess_ticks'] is not None and blocks[-1]['excess_ticks'] > 0)
    return dict(kind='prefix_diagnostic_not_pnl', counts=summary, blocks=blocks, matched=len(all_diff),
                excess_ticks=excess, passed=bool(passed), label='signed mid(t+500ms)-mid(t+5ms)',
                fixed_parent_weights_not_independent=True, full_replay=False)


if __name__ == '__main__':
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    s = Recorder()
    cfg = SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,
                           position_breach_penalty_per_second=10000,order_accept_delay_ms=5)
    data = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-toxicity-model/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv')
    result = ExchangeSimulator(s,cfg).run(data,end_us=1350000000)
    assert result.fills == result.traded_volume == result.pnl == 0
    e, mids = np.array(s.events), np.array(s.rec_mid)
    np.savez_compressed('/tmp/aggressor-residual-prefix.npz',events=e,mids=mids)
    report = analyze(e,mids)
    report['no_action_verified'] = True
    order_types, traded_types = Counter(), Counter()
    with data.open() as stream:
        for row in csv.DictReader(stream):
            if round(float(row['Time'])*1e6) >= 1350000000:
                break
            if row['Operation'] == 'Insert':
                order_types[row['Lifespan']] += 1
                if row['OrderId'] in s.market_taker_ids:
                    traded_types[row['Lifespan']] += 1
    report['all_prefix_audit'] = dict(callbacks=s.callback_count, trade_matches=s.trade_count,
        unique_market_taker_ids=len(s.market_taker_ids), any_visible_taker_rest_joins=s.all_rest_join_count,
        csv_insert_lifespan_counts=dict(order_types), csv_matched_taker_lifespan_counts=dict(traded_types),
        csv_used_only_for_after_replay_audit=True)
    report['all_valid_book_event_counts'] = dict(Counter({str(k):int((e[:,5]==k).sum()) for k in (0,1,2)}))
    (HERE/'evidence/diagnostic.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
