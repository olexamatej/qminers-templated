"""Observation-only reproduction of the frozen joint6 on one saved train fold.

Run from the repository root with python -m experiments.<id>.diagnose_transfer
(the directory contains hyphens, so use runpy.run_path if importing is needed).
No policy changes; parity and an exact cash/inventory identity gate every output.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np

from experiment_tools.time_splits import make_folds
from simulator.main import load_strategy_from_file
from simulator.models import OrderStatus
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT = Path(__file__).resolve().parents[2]
REPORT = Path(__file__).resolve().parent
HASHES = {2: '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4',
          3: '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'}
KINDS = {0: 'quote', 8: 'take', 9: 'jump_or_snipe', 7: 'unwind'}


def run(round_number, fold_number):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    dataset = json.loads((ROOT / 'experiments/datasets' / (HASHES[round_number] + '.json')).read_text())
    train = dataset['segments'][0]
    fold = make_folds('expanding', start_us=train['start_us'], end_us=train['end_us'])[fold_number - 1]
    if round_number == 2:
        old = REPORT.parent / 'r2-20261107-211600z-regime-switch/results/joint7_runner.jsonl'
        expected = next(json.loads(line) for line in old.read_text().splitlines()
                        if json.loads(line)['name'] == 'r_pull0.5')['folds'][fold_number - 1]
    else:
        old = ROOT / 'experiments/runs/20261108T001041609363Z-408918c3879a/outcome.json'
        expected = json.loads(old.read_text())['folds'][fold_number - 1]['metrics']
    source = REPORT / 'regime-ifj-joint6.py'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == '1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780'
    s = load_strategy_from_file(source)
    s.start_recording()
    original_book, original_private = s.on_order_book_change, s.on_private_order_update
    state = {'mid': None, 'cash': 0., 'carry': 0., 'last_sample': -10**18,
             'last_time': None, 'gated': False, 'gated_us': 0, 'total_us': 0}
    edges, lots, fills = defaultdict(float), defaultdict(int), []
    samples = []

    def private(event):
        order = s.orders.get(event.order_id)
        if event.status in (OrderStatus.FILLED, OrderStatus.PARTIALLY_FILLED) and event.filled_quantity:
            assert order is not None and state['mid'] is not None
            sign, price, quantity, kind = order[0], event.fill_price, event.filled_quantity, order[4]
            edges[kind] += sign * quantity * (state['mid'] - price)
            lots[kind] += quantity
            state['cash'] -= sign * quantity * price
            fills.append((event.timestamp_us, sign, price, quantity, kind,
                          state['mid'], s.gated, s.vol, s.pred))
        original_private(event)

    def book(snapshot, trades):
        now = snapshot.timestamp_us
        if state['last_time'] is not None:
            dt = now - state['last_time']
            state['total_us'] += dt
            state['gated_us'] += dt * state['gated']
        original_book(snapshot, trades)
        bids = [o for o in snapshot.bids if o.owner == 'market']
        asks = [o for o in snapshot.asks if o.owner == 'market']
        if bids and asks and asks[0].price > bids[0].price:
            mid = (bids[0].price + asks[0].price) / 2
            if state['mid'] is not None:
                state['carry'] += s.inv * (mid - state['mid'])
            state['mid'] = mid
            if now - state['last_sample'] >= 100000:
                state['last_sample'] = now
                samples.append((now, mid, asks[0].price - bids[0].price, s.inv,
                                s.pred, s.gated, s.vol, s.p_hb))
        state['gated'], state['last_time'] = s.gated, now

    s.on_order_book_change, s.on_private_order_update = book, private
    sim = ExchangeSimulator(s, SimulationConfig(public_depth=20, max_position=100,
        max_potential_position=1000, order_accept_delay_ms=5,
        position_breach_penalty_per_second=10000))
    result = sim.run(ROOT / 'data/snapshots' / (HASHES[round_number] + '.csv'),
                     start_us=fold.validation[0], end_us=fold.validation[1])
    actual = result.model_dump(mode='json')
    for field in ('pnl', 'breach_penalty', 'fills', 'traded_volume', 'inventory'):
        assert np.isclose(actual[field], expected[field], rtol=0, atol=1e-6), (round_number, fold_number, field, actual[field], expected[field])
    assert np.isclose(state['cash'], result.cash) and s.inv == result.inventory
    assert sum(lots.values()) == result.traded_volume
    mid_equity = result.cash + result.inventory * state['mid']
    assert np.isclose(sum(edges.values()) + state['carry'], mid_equity, rtol=0, atol=1e-6)
    terminal_adjustment = result.pnl + result.breach_penalty - mid_equity
    assert np.isclose(sum(edges.values()) + state['carry'] + terminal_adjustment - result.breach_penalty, result.pnl)
    a = np.asarray(samples)
    mids = np.asarray(s.rec_mid)
    forecast = {}
    for gated in (False, True):
        # Fixed offline weights; observe subsequent prices, without fitting anything.
        valid = (a[:, 0] + 505000 <= state['last_time']) & (a[:, 0] >= fold.validation[0] + 60000000) & (a[:, 5] == gated)
        z = a[valid]
        if not len(z):
            continue
        before = np.searchsorted(mids[:, 0], z[:, 0] + 5000, side='right') - 1
        after = np.searchsorted(mids[:, 0], z[:, 0] + 505000, side='right') - 1
        y = mids[after, 1] - mids[before, 1]
        pred = z[:, 4]
        threshold = z[:, 2] / 2 + np.where(gated & (z[:, 6] > 3), .1, .2 if gated else .5)
        take = (np.abs(pred) > threshold) & (z[:, 2] <= 2)
        forecast[str(gated)] = {'samples': len(z), 'correlation': float(np.corrcoef(pred, y)[0, 1]),
            'pred_rms': float(np.sqrt(np.mean(pred**2))), 'target_rms': float(np.sqrt(np.mean(y**2))),
            'take_signal_samples': int(take.sum()),
            'take_signal_gross_edge_ticks': float(np.mean(np.sign(pred[take])*y[take] - z[take, 2]/2)) if take.any() else None}
    fill_summary = {}
    f = np.asarray(fills)
    for kind in lots:
        z = f[f[:, 4] == kind]
        row = {'lots': lots[kind], 'fill_events': len(z), 'previous_public_mid_edge': edges[kind]}
        for horizon in (200000, 1000000):
            z1 = z[z[:, 0] + horizon <= state['last_time']]
            idx = np.searchsorted(mids[:, 0], z1[:, 0] + horizon, side='right') - 1
            value = z1[:, 1] * (mids[idx, 1] - z1[:, 2])
            row[f'markout_{horizon}us_lot_weighted'] = float(np.average(value, weights=z1[:, 3])) if len(z1) else None
            row[f'markout_{horizon}us_lots'] = float(z1[:, 3].sum())
        fill_summary[KINDS.get(kind, str(kind))] = row
    out = REPORT / 'diagnostics'
    out.mkdir(exist_ok=True)
    summary = {'round': round_number, 'fold': fold_number, 'window_us': fold.validation,
        'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'parity_passed': True,
        'result': actual, 'stats': s.stats(), 'gated_time_share': state['gated_us']/state['total_us'],
        'carry': state['carry'], 'fill_edge': dict(edges), 'terminal_sweep_vs_mid': terminal_adjustment,
        'fill_summary': fill_summary, 'forecast': forecast,
        'attribution': {'member': 'LufyCZ', 'model': 'gpt-6.1-sol', 'reasoning_effort': 'high'},
        'mark_convention': 'fills marked to preceding observable public market-only mid; inventory repriced on every valid public mid; exact identity, not an independent causal attribution',
        'label_convention': 'forecast sample after 60s warmup: mid asof t+505ms minus mid asof t+5ms; no future fit; 100ms callback-spaced samples; own-impact replay, not independent market-only labels'}
    target = out / f'r{round_number}-fold{fold_number}.json'
    with target.open('x') as stream:
        json.dump(summary, stream, indent=2)
    raw = ROOT / 'logs/transfer-diagnostics'
    raw.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(raw / f'r{round_number}-fold{fold_number}.npz', samples=a, fills=f, mids=mids)
    print(json.dumps({'round': round_number, 'fold': fold_number, 'pnl': result.pnl, 'parity': True}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--round', type=int, choices=(2, 3), required=True)
    parser.add_argument('--fold', type=int, choices=range(1, 6), required=True)
    args = parser.parse_args()
    run(args.round, args.fold)
