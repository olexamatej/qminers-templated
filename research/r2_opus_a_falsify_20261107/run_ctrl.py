"""Diagnostic per-window replays (not benchmark) of control widen modes on R2 train WF scored windows F1-F5.
Forecast = causal HB25 refit of the fold, read from the TSL0 refit WF run fit.json (scope: refit only, no fixed R1 weights)."""
import json, sys, time
from pathlib import Path
import numpy as np
L = Path(sys.argv[1]); sys.path.insert(0, str(L / 'research/r2_information_first_20261107'))
from instrument import FOLDS, TRAIN_END, config
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator
here = Path(__file__).parent
z = np.load(sys.argv[2]); t = z['t']; m = (z['b1'] + z['a1']) / 2
cum = np.r_[0, np.cumsum(np.abs(np.diff(m)))]; j = np.maximum(np.searchsorted(t, t - 10_000_000, side='right') - 1, 0)
vol = cum - cum[j]; dt = np.diff(np.r_[t, TRAIN_END])
def duty_and_inv(lo, hi):
    s = (t >= lo) & (t < hi); v = vol[s]; w = dt[s] / dt[s].sum()
    duty = float(w[v > 21 + 1e-9].sum())
    o = np.argsort(v); cw = np.cumsum(w[o]); th = float(v[o][np.searchsorted(cw, duty)])
    return duty, th, float(w[v <= th + 1e-9].sum())
specs = json.loads(sys.argv[3])
FITRUN = L / 'experiments/runs/20261107T200419379116Z-856547763c07/folds'
import random
res = []
for sp in specs:
    for k in sp['folds']:
        lo, hi = FOLDS[k - 1]; assert hi <= TRAIN_END <= 3600000000
        duty, th, induty = duty_and_inv(lo, hi)
        cls = load_strategy_from_file(str(here / 'ctrl_widen.py'))
        c = cls.__class__ if not isinstance(cls, type) else cls
        inst = cls if not isinstance(cls, type) else cls()
        fit = json.loads((FITRUN / str(k) / 'fit.json').read_text()); assert fit['fold']['validation'] == [lo, hi]
        assert max(h for _, h in fit['fold']['training']) <= lo
        inst.COEF, inst.INTERCEPT = tuple(fit['coef']), fit['intercept']
        random.seed(0); np.random.seed(0)
        bl = np.arange(lo // 10_000_000, (hi - 1) // 10_000_000 + 1); nb = int(round(duty * len(bl)))
        inst.CTRL_BLOCKS = frozenset(int(x) for x in np.random.RandomState(1000 * sp.get('seed', 0) + k).choice(bl, nb, replace=False))
        inst.CTRL_X = float(sp.get('x', 0.0)); inst.CTRL_SPREAD = int(sp.get('spread', 0))
        inst.CTRL_MODE = sp['mode']; inst.CTRL_SEED = sp.get('seed', 0); inst.CTRL_DUTY = duty; inst.CTRL_INV_TH = th
        t0 = time.time(); r = ExchangeSimulator(inst, config()).run(L / 'data/round2.csv', start_us=lo, end_us=hi)
        d = r.model_dump(); row = dict(mode=sp['mode'] + (f"_s{sp['spread']}" if sp.get('spread') else ''), seed=sp.get('seed', 0), fold=k, duty=duty, inv_th=th, inv_duty=induty,
                                     pnl=d.get('pnl', d.get('total_pnl')), result=d, rt=round(time.time() - t0, 1))
        print(json.dumps({x: row[x] for x in ('mode', 'seed', 'fold', 'duty', 'inv_th', 'inv_duty', 'pnl', 'rt')}), flush=True)
        res.append(row)
out = Path(sys.argv[4]); out.write_text(json.dumps(res, indent=1))
