"""No-action native prefix recorder and forward residual-information screen.

Inference sees only public snapshots/trades. CSV insert times are diagnostic
ground truth after the replay and are never passed to the feature tracker.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig


def load_class(path):
    spec = importlib.util.spec_from_file_location('candidate_information', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.InsertFairMM


def fit_correction(x, z, y, mask):
    a = np.column_stack([x, np.ones(len(x))])
    projection = np.linalg.lstsq(a[mask], z[mask], rcond=None)[0]
    residual_z = z - a @ projection
    scale = np.std(residual_z[mask], axis=0)
    scale[scale < 1e-9] = 1.0
    features = residual_z / scale
    baseline = x @ np.array([.435258,.501816,.131635,-.20362,-.013393,.163929,-.05156,-.11485,.400293,.019527,-.142691,.019071,.002751,-.053276,-.009895]) - .047524
    target = y - baseline
    b = features[mask]
    beta = np.linalg.solve(b.T @ b / mask.sum() + .001 * np.eye(b.shape[1]), b.T @ target[mask] / mask.sum())
    weights = beta / scale
    return baseline, residual_z @ weights, np.r_[-projection[:-1] @ weights, weights, -projection[-1] @ weights]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    root = Path(__file__).resolve().parent
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    cls = load_class(root / 'strategy.py')

    class Recorder(cls):
        def __init__(self):
            super().__init__()
            self.INFO_MODE = 1
            self.QUOTE = self.TAKE_TH = self.SNIPE = self.IMPJ_K = 0
            self.extra = []
            self.start_recording()

        def send_order(self, request):
            raise AssertionError('no-action recorder attempted send')

        def cancel_order(self, oid):
            raise AssertionError('no-action recorder attempted cancel')

        def modify_order(self, oid, quantity):
            raise AssertionError('no-action recorder attempted modify')

        def on_order_book_change(self, snapshot, trades):
            before = len(self.rec)
            super().on_order_book_change(snapshot, trades)
            if len(self.rec) != before:
                self.extra.append(tuple(self.info_x))

    s = Recorder()
    cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                           position_breach_penalty_per_second=10000, order_accept_delay_ms=5)
    result = ExchangeSimulator(s, cfg).run(Path(args.data), end_us=1_350_000_000)
    assert result.fills == 0 and result.traded_volume == 0 and result.pnl == 0
    rec = np.array(s.rec)
    extra = np.array(s.extra)
    mids = np.array(s.rec_mid)
    t, mid, x = rec[:, 0], rec[:, 1], rec[:, 5:]
    yi = np.searchsorted(mids[:, 0], t + 500000, side='right') - 1
    y = mids[yi, 1] - mid
    valid = (t >= 60e6) & (t + 500000 < mids[-1, 0])
    observations = []
    models = {}
    for name, columns in [('lifecycle', list(range(8))), ('origin', list(range(8, 12))), ('combined', list(range(12)))]:
        z = extra[:, columns]
        screens = []
        for end in (900, 1050, 1200):
            tr = valid & (t + 500000 < end * 1e6)
            test = valid & (t >= end * 1e6) & (t + 500000 < (end + 150) * 1e6)
            baseline, delta, weights = fit_correction(x, z, y, tr)
            old = float(np.mean((y[test] - baseline[test]) ** 2))
            new = float(np.mean((y[test] - baseline[test] - delta[test]) ** 2))
            screens.append({'fit_end_s': end, 'test_rows': int(test.sum()), 'baseline_mse': old,
                            'candidate_mse': new, 'relative_improvement': 1-new/old})
        passed = sum(r['candidate_mse'] < r['baseline_mse'] for r in screens) >= 2 and screens[-1]['candidate_mse'] < screens[-1]['baseline_mse']
        _, _, weights = fit_correction(x, z, y, valid)
        expanded = np.zeros(28)
        expanded[:15] = weights[:15]
        expanded[15+np.array(columns)] = weights[15:-1]
        expanded[-1] = weights[-1]
        models[name] = {'info_coef': expanded.tolist(), 'passed': bool(passed)}
        observations.append({'family': name, 'forward_prefix_screens': screens, 'passed': bool(passed)})

    truth = {}
    with Path(args.data).open() as f:
        for row in csv.DictReader(f):
            ts = int(round(float(row['Time']) * 1e6))
            if ts >= 1_350_000_000:
                break
            if row['Operation'] == 'Insert':
                truth[row['OrderId']] = ts
    journal = s.info_journal
    stale = [row for row in journal if truth.get(row[1], row[0]) < row[0]]
    counts = {'accepted_insert_messages': len(journal), 'older_than_callback_ground_truth': len(stale),
              'older_inside_prior_view': sum(row[-1] == 0 for row in stale),
              'older_reveal_or_reappearance': sum(row[-1] == 1 for row in stale),
              'observable_uncertain_origin': sum(row[-1] == 1 for row in journal)}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / 'prefix.npz', rec=rec, extra=extra, mids=mids)
    evidence = {'attribution': {'member':'Dominik Huml','model':'gpt-6.1-sol','effort':'xhigh'},
                'kind':'train_prefix_diagnostic_not_economic_backtest','source_sha256':hashlib.sha256((root/'strategy.py').read_bytes()).hexdigest(),
                'rows':len(rec),'fit_rows':int(valid.sum()),'last_market_us':int(mids[-1,0]),
                'no_action_trace':True,'counts':counts,'screens':observations,'models':models,
                'new_economic_pnl':None,'dataset_sha256':'88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'}
    (out/'diagnostic.json').write_text(json.dumps(evidence, indent=2)+'\n')
    print(json.dumps({k:v for k,v in evidence.items() if k != 'models'},indent=2))


if __name__ == '__main__':
    main()
