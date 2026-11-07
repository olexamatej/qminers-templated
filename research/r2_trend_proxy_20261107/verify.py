"""Serial R2 train-only diagnostic. See README for environment and command."""
import hashlib
import json
import re
from pathlib import Path
import numpy as np
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
L = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
H = Path(__file__).resolve().parent
DATA = L / 'data/round2.csv'
BASE = L / 'experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py'
END = 1350000041

def cfg():
    return SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                            max_potential_position=1000, position_breach_penalty_per_second=10000.)
class Obs(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.t, self.m = [], []
    def on_order_book_change(self, s, trades):
        b = next((o.price for o in s.bids if o.owner == 'market'), 0)
        a = next((o.price for o in s.asks if o.owner == 'market'), 0)
        if b and a and a > b:
            self.t.append(s.timestamp_us)
            self.m.append((a+b)/2)
    def on_private_order_update(self, e):
        pass
assert ExchangeSimulator.__module__ == 'simulator._engine_native'
assert hashlib.sha256(DATA.read_bytes()).hexdigest() == '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
o = Obs()
ExchangeSimulator(o, cfg()).run(DATA, start_us=0, end_us=END)
t, m = np.array(o.t), np.array(o.m)
j = np.maximum(0, np.searchsorted(t, t-10_000_000, side='right')-1)
net = np.abs(m-m[j])
dt = np.diff(np.r_[t, END])
order = np.argsort(net)
cw = np.cumsum(dt[order])/dt.sum()
th = float(net[order][np.searchsorted(cw, .8)])
p = H/'tsl0_trend80.py'
p.write_text(re.sub(r'    VOL_HI = [0-9.]+', f'    VOL_HI = {th}', p.read_text()))
prefix = dict(window_us=[67, END], first_callback_us=int(t[0]), callbacks=len(t), p80_net=th,
              time_flag_on=float(dt[net>th+1e-9].sum()/dt.sum()),
              time_equal_threshold=float(dt[net==th].sum()/dt.sum()))
assert prefix['time_flag_on'] <= .2 <= prefix['time_flag_on'] + prefix['time_equal_threshold']
print(json.dumps(prefix), flush=True)
lo, hi = 1800000032, 2250000024
a = ExchangeSimulator(load_strategy_from_file(str(BASE)),cfg()).run(DATA,start_us=lo,end_us=hi).model_dump()
b = ExchangeSimulator(load_strategy_from_file(str(H/'tsl0_volkind0.py')),cfg()).run(DATA,start_us=lo,end_us=hi).model_dump()
assert a == b, (a,b)
print(json.dumps(dict(parity=True, baseline=a, kind0=b)), flush=True)
base = type(load_strategy_from_file(str(p)))
class R(base):
    def __init__(self):
        super().__init__()
        self.rec=[]
    def on_order_book_change(self,s,trades):
        super().on_order_book_change(s,trades)
        b=next((o.price for o in s.bids if o.owner=='market'),0)
        a=next((o.price for o in s.asks if o.owner=='market'),0)
        if b and a and a>b:
            self.rec.append((s.timestamp_us,(a+b)/2,self.vsum))
r=R()
ExchangeSimulator(r,cfg()).run(DATA,start_us=lo,end_us=lo+120_000_000)
t,m,v=np.array(r.rec).T
j=np.maximum(0,np.searchsorted(t,t-10_000_000,side='right')-1)
err=np.abs(np.abs(m-m[j])-v)
assert not np.any(err>1e-9)
result=dict(attribution=dict(member='Dominik Huml',model='gpt-6.1-sol',effort='low'),
            prefix=prefix,parity_window_us=[lo,hi],parity_exact_result=a==b,baseline=a,kind0=b,
            online_window_us=[lo,lo+120_000_000],online_checked=len(t),online_max_abs_error=float(err.max()),
            online_mismatches=int((err>1e-9).sum()),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
            baseline_sha256=hashlib.sha256(BASE.read_bytes()).hexdigest())
(H/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
