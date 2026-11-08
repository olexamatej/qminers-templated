from pathlib import Path
import importlib.util
import json
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig

P = Path('sprint/lane5')
parent = Path('sprint/lane2/both-w0.5-f1.py').read_text()
base = parent.replace('    FV_MODE = 3', '    FV_REG_WEIGHT = 0.0\n    FV_WINDOWS = (100000, 500000)\n    FV_MODE = 3', 1)
base = base.replace('enumerate((100000, 500000))', 'enumerate(self.FV_WINDOWS)', 1)
base = base.replace('        if t_th and not (gated', '        if not gated and self.FV_REG_WEIGHT:\n            t_pred += self.fv_signal * (self.FV_REG_WEIGHT / self.FV_WEIGHT)\n        if t_th and not (gated', 1)
# Scientific imports only; integer floor/ceil preserve simulator price types.
base = base.replace('from math import ceil, floor, log1p, sqrt, tanh', 'from numpy import ceil as _ceil, floor as _floor, log1p, sqrt, tanh\n\ndef ceil(x):\n    return int(_ceil(x))\n\ndef floor(x):\n    return int(_floor(x))', 1)
base = '# Lane 5: Dominik Huml / gpt-6.1-sol / high.\n' + base
(P/'off.py').write_text(base)
for cfg, weight, reg in [('w025', .25, 0), ('w075', .75, 0), ('reg025', .5, .25), ('reg050', .5, .5), ('reg075', .5, .75)]:
    text = base.replace('    FV_WEIGHT = 0.5', f'    FV_WEIGHT = {weight}', 1).replace('    FV_REG_WEIGHT = 0.0', f'    FV_REG_WEIGHT = {reg}', 1)
    (P/f'{cfg}.py').write_text(text)

spec = importlib.util.spec_from_file_location('lane5_base', P/'off.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
Base = module.HybridTakeReplace
class Recorder(Base):
    def __init__(self):
        super().__init__()
        self.short = Base()
        self.short.FV_WINDOWS = (50000, 250000)
        self.long = Base()
        self.long.FV_WINDOWS = (200000, 1000000)
        self.times, self.mids, self.rows = [], [], []
        self.sample_last = -1000000
    def on_order_book_change(self, snapshot, trades):
        self._fv_update(snapshot)
        self.short._fv_update(snapshot)
        self.long._fv_update(snapshot)
        bids = [o for o in snapshot.bids if o.owner == 'market']
        asks = [o for o in snapshot.asks if o.owner == 'market']
        if not bids or not asks:
            return
        b, a = bids[0].price, asks[0].price
        if a <= b:
            return
        bq = sum(o.quantity for o in bids if o.price == b)
        aq = sum(o.quantity for o in asks if o.price == a)
        bq2 = sum(o.quantity for o in bids if o.price == b-1)
        aq2 = sum(o.quantity for o in asks if o.price == a+1)
        nb = sum(o.price == b for o in bids)
        na = sum(o.price == a for o in asks)
        now = snapshot.timestamp_us
        pred, _ = self._features(now, b, a, bq, aq, bq2, aq2, nb, na, trades)
        self.times.append(now)
        self.mids.append((b+a)/2)
        if now-self.sample_last >= 50000:
            self.rows.append((now, pred, *self.fv_x, *self.short.fv_x, *self.long.fv_x))
            self.sample_last = now
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
r = Recorder()
config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100, max_potential_position=1000, position_breach_penalty_per_second=10000)
ExchangeSimulator(r, config).run(Path('data/round3_train.csv'), end_us=1350000000)
t, mid, rows = np.array(r.times), np.array(r.mids), np.array(r.rows)
fits = {}
for cfg, horizon, offset, windows in [('h025',250000,2,(100000,500000)), ('h200',2000000,2,(100000,500000)), ('smooth-short',1000000,6,(50000,250000)), ('smooth-long',1000000,10,(200000,1000000))]:
    rr = rows[(rows[:,0]+horizon < t[-1]) & (rows[:,0]>=10000000)]
    y = mid[np.searchsorted(t,rr[:,0]+horizon,side='right')-1] - mid[np.searchsorted(t,rr[:,0]+5000,side='right')-1]
    x = rr[:,offset:offset+4]
    coef = np.linalg.solve(x.T@x+10*np.eye(4), x.T@(y-rr[:,1]))
    fits[cfg] = {'horizon_us':horizon, 'windows_us':windows, 'coef':coef.tolist(), 'n':len(rr), 'last_label_us':int(rr[-1,0]+horizon)}
    text = base.replace('    FV_WINDOWS = (100000, 500000)', f'    FV_WINDOWS = {windows}', 1)
    old = '    FV_COEF = (0.4193079484219739, 0.34333490820019996, 0.24374383622663864, 0.36231412149540165)'
    assert old in text
    text = text.replace(old, f'    FV_COEF = {tuple(float(c) for c in coef)}', 1)
    (P/f'{cfg}.py').write_text(text)
(P/'fit.json').write_text(json.dumps({'fit_window_s':[0,1350], 'sampling_us':50000, 'activation_us':5000, 'fits':fits}, indent=2))
print(json.dumps(fits), flush=True)
