"""Frozen diagnostic replay; invoke via L/.venv/bin/python with PYTHONPATH=worktree:L."""
import hashlib
import json
import sys
import time
from pathlib import Path
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

L = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
OUT = Path(__file__).resolve().parent
FOLDS = [(1350000041,1800000032),(1800000032,2250000024),(2250000024,2700000016),(2700000016,3150000008),(3150000008,3600000000)]
EXPECTED = [18230.16,-16090.17,546.53,11446.00,17365.00]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(label, fold):
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    source = OUT/'placebo.py' if label.startswith('seed') else L/'experiments/r2-20261107-193000z-information-first/variants'/('hb5_tsl0.py' if label == 'base' else 'tsl0_e2.py')
    fitpath = L/'experiments/runs/20261107T183344112005Z-a7af836057c5/folds'/str(fold)/'fit.json'
    fit = json.loads(fitpath.read_text())
    base = type(load_strategy_from_file(str(source)))
    class Count(base):
        def __init__(self):
            super().__init__()
            self.passive_s2_lots = 0
            self.passive_lots = 0
        def on_private_order_update(self, event):
            o = self.orders.get(event.order_id)
            if o is not None and event.filled_quantity and event.fill_price is not None and o[4] < 8:
                self.passive_lots += event.filled_quantity
                if self.a1-self.b1 >= 2:
                    self.passive_s2_lots += event.filled_quantity
            super().on_private_order_update(event)
    def configure(s):
        s.COEF = tuple(fit['coef']); s.INTERCEPT = fit['intercept']
        if label.startswith('seed'):
            s.S2_PULL_P = .70; s.S2_PULL_SEED = int(label[4:])
        return s
    cfg = SimulationConfig(public_depth=20,order_accept_delay_ms=5,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000.)
    lo,hi = FOLDS[fold-1]
    assert hi <= 3600000000
    s=configure(Count()); sim=ExchangeSimulator(s,cfg); start=time.time()
    r=sim.run(L/'data/round2.csv',start_us=lo,end_us=hi)
    assert sim.last_event_us < hi and sim.current_ts_us <= 3600000000
    row=dict(label=label,fold=fold,pnl=r.pnl,passive_s2_lots=s.passive_s2_lots,passive_lots=s.passive_lots,result=r.model_dump(),runtime_s=time.time()-start,source=str(source),source_sha256=digest(source),fit_sha256=digest(fitpath),coef=fit['coef'],intercept=fit['intercept'],window=[lo,hi],backend=ExchangeSimulator.__module__,engine_final_us=sim.current_ts_us,last_event_us=sim.last_event_us)
    if label=='base':
        plain=ExchangeSimulator(configure(base()),cfg).run(L/'data/round2.csv',start_us=lo,end_us=hi)
        row['neutral']=r.model_dump()==plain.model_dump()
        assert row['neutral']
        assert round(r.pnl,2)==EXPECTED[fold-1], (r.pnl,EXPECTED[fold-1])
    dest=OUT/'results'/f'{label}-f{fold}.json'; dest.parent.mkdir(exist_ok=True)
    assert not dest.exists()
    dest.write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps({k:row[k] for k in ('label','fold','pnl','passive_s2_lots','runtime_s')}),flush=True)

if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]))
