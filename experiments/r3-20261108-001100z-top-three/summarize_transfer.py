"""Rebuild the cross-round report data from saved results and parity diagnostics."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .diagnose_transfer import REPORT, ROOT


def summarize(profile_root):
    old = {}
    for file, name, row in [('joint7_runner.jsonl', 'regime-ifj-joint6', 'r_pull0.5'),
                            ('joint6_runner.jsonl', 'regime-ifj-joint5', 'q_calm0.5_hb0.9')]:
        path = REPORT.parent / 'r2-20261107-211600z-regime-switch/results' / file
        old[name] = next(json.loads(line) for line in path.read_text().splitlines()
                         if json.loads(line)['name'] == row)['folds']
    path = ROOT / 'experiments/runs/20261107T220259825131Z-dd3c6fdfe363/outcome.json'
    old['ifj-filltox'] = [f['metrics'] for f in json.loads(path.read_text())['folds']]
    models = []
    for r in json.loads((REPORT / 'results.json').read_text())['results']:
        fs = old[r['name']]
        p2, v2, c2 = (sum(f[k] for f in fs) for k in ('pnl', 'traded_volume', 'breach_penalty'))
        p3, v3, c3 = (r[k] for k in ('pnl', 'traded_volume', 'breach_penalty'))
        volume = (v3-v2)*(p2+c2)/v2
        yield_change = v3*((p3+c3)/v3-(p2+c2)/v2)
        penalty = c2-c3
        assert np.isclose(volume+yield_change+penalty, p3-p2)
        models.append({'name': r['name'], 'r2_pnl': p2, 'r3_pnl': p3,
            'pnl_change_pct': 100*(p3/p2-1), 'r2_lots': v2, 'r3_lots': v3,
            'r2_net_pnl_per_lot': p2/v2, 'r3_net_pnl_per_lot': p3/v3,
            'r2_penalty': c2, 'r3_penalty': c3,
            'net_change_bridge': {'volume_at_r2_gross_yield': volume,
                                 'gross_yield_at_r3_volume': yield_change, 'penalty': penalty},
            'r2_fold_pnl': [f['pnl'] for f in fs], 'r3_fold_pnl': r['fold_pnl']})
    rounds = {}
    for number, tag in [(2, 'round2-train-comparison'), (3, 'round3-train')]:
        directory = profile_root / tag
        manifest = json.loads((directory / 'manifest.json').read_text())
        assert manifest['window_us'] == [0, 3600000000]
        grid_path = directory / 'grid_1s.csv.gz'
        assert hashlib.sha256(grid_path.read_bytes()).hexdigest() == manifest['artifacts_sha256'][grid_path.name]
        (REPORT / 'diagnostics' / f'r{number}-profile-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
        frame = pd.read_csv(grid_path)
        g = frame[(frame.t_s > 1350) & (frame.t_s < 3600)]
        market = {'grid_samples': len(g), 'events_per_second': g.events.mean(),
            'market_lots_per_second': g.volume.mean(), 'mean_spread': g.spread.mean(),
            'one_tick_spread_share': g.spread.eq(1).mean(),
            'median_bid_touch_lots': g.bid_q.median(), 'median_ask_touch_lots': g.ask_q.median(),
            'median_both_touch_lots': (g.bid_q+g.ask_q).median(),
            'mean_visible_lots': (g.bid_visible+g.ask_visible).mean(),
            'one_second_mid_move_rms': np.sqrt(g.mid.diff().pow(2).mean()),
            'one_second_abs_moves_ge10': int(g.mid.diff().abs().ge(10).sum()),
            'mid_min': g.mid.min(), 'mid_max': g.mid.max()}
        diagnostics = [json.loads((REPORT / 'diagnostics' / f'r{number}-fold{i}.json').read_text()) for i in range(1, 6)]
        assert all(d['parity_passed'] for d in diagnostics)
        fills = {}
        for kind in ('quote', 'take', 'jump_or_snipe', 'unwind'):
            values = [d['fill_summary'][kind] for d in diagnostics if kind in d['fill_summary']]
            row = {k: sum(v[k] for v in values) for k in ('lots', 'fill_events', 'previous_public_mid_edge')}
            for horizon in (200000, 1000000):
                key = f'markout_{horizon}us'
                q = sum(v[key+'_lots'] for v in values)
                row[key+'_lot_weighted'] = sum(v[key+'_lot_weighted']*v[key+'_lots'] for v in values)/q
                row[key+'_lots'] = q
            fills[kind] = row
        accounting = {'previous_public_mid_fill_edge': sum(v['previous_public_mid_edge'] for v in fills.values()),
            'inventory_carry': sum(d['carry'] for d in diagnostics),
            'terminal_sweep_vs_mid': sum(d['terminal_sweep_vs_mid'] for d in diagnostics),
            'penalty': sum(d['result']['breach_penalty'] for d in diagnostics),
            'net_pnl': sum(d['result']['pnl'] for d in diagnostics)}
        assert np.isclose(accounting['previous_public_mid_fill_edge']+accounting['inventory_carry']+
                          accounting['terminal_sweep_vs_mid']-accounting['penalty'], accounting['net_pnl'])
        samples = []
        for i, d in enumerate(diagnostics, 1):
            with np.load(REPORT / f'diagnostics/raw/r{number}-fold{i}.npz') as raw:
                a, m = raw['samples'], raw['mids']
                a = a[(a[:, 0] >= d['window_us'][0]+60000000) & (a[:, 0]+505000 <= a[-1, 0])]
                b = np.searchsorted(m[:, 0], a[:, 0]+5000, 'right')-1
                e = np.searchsorted(m[:, 0], a[:, 0]+505000, 'right')-1
                samples.append(np.column_stack([a, m[e, 1]-m[b, 1]]))
        all_samples = np.concatenate(samples)
        prediction = {}
        for gate in ('all', 'calm', 'gated'):
            z = all_samples if gate == 'all' else all_samples[all_samples[:, 5] == (gate == 'gated')]
            y, p = z[:, -1], z[:, 4]
            prediction[gate] = {'n': len(z), 'correlation': float(np.corrcoef(p, y)[0, 1]),
                               'prediction_rms': float(np.sqrt(np.mean(p*p))), 'target_rms': float(np.sqrt(np.mean(y*y)))}
        rounds[str(number)] = {'market_scored_window_1s_grid': market, 'joint6_fills': fills,
            'joint6_gated_time_share_mean_of_equal_length_folds': np.mean([d['gated_time_share'] for d in diagnostics]),
            'joint6_accounting': accounting, 'joint6_forecast': prediction,
            'folds': [{'fold': d['fold'], 'pnl': d['result']['pnl'], 'carry': d['carry'],
                       'gated_time_share': d['gated_time_share']} for d in diagnostics]}
    result = {'models': models, 'rounds': rounds,
        'limits': ['R2 historical reproduction only; R3 train only; no new fits or policy changes.',
                   'Volume/yield bridge is arithmetic, not causal attribution; its order is fixed before use.',
                   'Grid book statistics are one-second sampled, not exact event-time integrals.',
                   'Fill markouts overlap and are diagnostics, not additive profit.',
                   'Forecast samples are own-impact replay, after 60s warmup; label mid(t+505ms)-mid(t+5ms), complete by last sample; no independent signal significance claim.',
                   'Carry/fill-edge split depends on the preceding-public-mid marking convention.'],
        'attribution': {'member': 'LufyCZ', 'model': 'gpt-6.1-sol', 'reasoning_effort': 'high'}}
    (REPORT / 'cross-round-analysis.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'models': models, 'rounds': rounds}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile-root', type=Path, required=True)
    summarize(parser.parse_args().profile_root)
