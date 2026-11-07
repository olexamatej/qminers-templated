"""Diagnostic refit replay that logs fair per public callback (fair is inventory-independent: INV_SKEW=0).
Usage: replay_fair.py <strategy.py> <fold> <outdir>. Writes bookfair.csv (t,b1,a1,inv,fair) and fills.csv."""
import csv, json, sys
from array import array
from pathlib import Path
import numpy as np
LEAD = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
sys.path.insert(0, str(LEAD / 'research/r2_information_first_20261107'))
from instrument import instrumented, config, FOLDS, TRAIN_END
from simulator.simulator import ExchangeSimulator

path, k, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
fit = json.loads((LEAD / 'experiments/runs/20261107T183344112005Z-a7af836057c5/folds' / str(k) / 'fit.json').read_text())
lo, hi = FOLDS[k - 1]; assert hi <= TRAIN_END
base = instrumented(path)

class F(base):
    def __init__(self):
        super().__init__(); self.r_fair = array('d'); self.d_fair = float('nan')
    def on_order_book_change(self, snapshot, trades):
        self.d_fair = float('nan')
        super().on_order_book_change(snapshot, trades)
        self.r_fair.append(self.d_fair)

s = F(); s.COEF = tuple(fit['coef']); s.INTERCEPT = fit['intercept']
r = ExchangeSimulator(s, config()).run(LEAD / 'data/round2.csv', start_us=lo, end_us=hi)
out.mkdir(parents=True, exist_ok=True)
b = np.frombuffer(s.r_book, dtype=np.float64).reshape(-1, 8)
fr = np.frombuffer(s.r_fair, dtype=np.float64)
assert len(fr) == len(b)
np.save(out / 'bookfair.npy', np.column_stack([b[:, :4], fr]))
np.save(out / 'fills.npy', np.frombuffer(s.r_fill, dtype=np.float64).reshape(-1, 9))
d = r.model_dump(); (out / 'result.json').write_text(json.dumps(d))
print(json.dumps({'fold': k, 'pnl': d.get('pnl'), 'window': [lo, hi]}))
