"""One no-action prefix pass and the registered anchor residual screen."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--original-record', required=True)
    args = ap.parse_args()
    root = Path(__file__).resolve().parent
    parent = root.parent / 'r2-20261107-222100z-insert-information'
    fit = load(parent / 'diagnose.py', 'information_fit').fit_correction
    cls = load(root / 'strategy.py', 'anchor_strategy').InsertFairMM
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'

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
            n = len(self.rec)
            super().on_order_book_change(snapshot, trades)
            if len(self.rec) != n:
                self.extra.append(tuple(self.info_x))

    s = Recorder()
    cfg = SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,
                           position_breach_penalty_per_second=10000,order_accept_delay_ms=5)
    result = ExchangeSimulator(s,cfg).run(Path(args.data),end_us=1350000000)
    assert result.pnl == result.fills == result.traded_volume == 0
    rec = np.array(s.rec)
    extra = np.array(s.extra)
    mids = np.array(s.rec_mid)
    original = np.load(args.original_record)
    np.testing.assert_array_equal(rec, original['rec'])
    np.testing.assert_array_equal(mids, original['mids'])
    t, x = rec[:,0], rec[:,5:]
    y = mids[np.searchsorted(mids[:,0],t+500000,side='right')-1,1]-rec[:,1]
    valid = (t >= 60e6) & (t + 500000 < mids[-1,0])
    screens = []
    for end in (900,1050,1200):
        train = valid & (t+500000 < end*1e6)
        test = valid & (t >= end*1e6) & (t+500000 < (end+150)*1e6)
        pred, delta, _ = fit(x,extra,y,train)
        old = float(np.mean((y[test]-pred[test])**2))
        new = float(np.mean((y[test]-pred[test]-delta[test])**2))
        screens.append({'fit_end_s':end,'test_rows':int(test.sum()),'baseline_mse':old,
                        'candidate_mse':new,'relative_improvement':1-new/old})
    passed = sum(r['candidate_mse'] < r['baseline_mse'] for r in screens) >= 2 and screens[-1]['candidate_mse'] < screens[-1]['baseline_mse']
    _,delta,weights = fit(x,extra,y,valid)
    evidence = {'kind':'no_action_prefix_anchor_diagnostic','member':'Dominik Huml','model':'gpt-6.1-sol','effort':'xhigh',
                'source_sha256':hashlib.sha256((root/'strategy.py').read_bytes()).hexdigest(),
                'dataset_sha256':'88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4',
                'rows':len(rec),'fit_rows':int(valid.sum()),'same_original_features_and_mids':True,'no_action_trace':True,
                'screens':screens,'passed':bool(passed),'correction_std_prefix':float(np.std(delta[valid])),
                'info_coef':weights.tolist(),'new_economic_pnl':None}
    out = Path(args.out)
    out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out/'prefix.npz',rec=rec,extra=extra,mids=mids)
    (out/'diagnostic.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps({k:v for k,v in evidence.items() if k != 'info_coef'},indent=2))


if __name__ == '__main__':
    main()
