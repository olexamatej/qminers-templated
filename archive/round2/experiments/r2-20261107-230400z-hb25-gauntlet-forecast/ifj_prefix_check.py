"""Confirm corrected source IFJ feature trace on bounded market-only prefix."""
import json
from pathlib import Path
import sys
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator,SimulationConfig
assert ExchangeSimulator.__module__=='simulator._engine_native'
s=load_strategy_from_file(HERE/'source.py');s.start_recording()
s.QUOTE=s.TAKE_TH=s.SNIPE=s.IMPJ_K=0
assert s.HB_ON==1
s.send_order=lambda *args:(_ for _ in ()).throw(AssertionError('No-action extraction'))
cfg=SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,position_breach_penalty_per_second=10000.,order_accept_delay_ms=5)
cache=ROOT/'logs/r2-20261107-230000z-gauntlet-forecast'
ExchangeSimulator(s,cfg).run(cache/'prefix.csv',end_us=1350000000)
a,b=np.asarray(s.rec),np.asarray(s.rec_mid)
ref=np.load(cache/'prefix.npz')
np.testing.assert_array_equal(a,ref['rec']);np.testing.assert_array_equal(b,ref['mids'])
t=a[:,0];end=t+500000;mask=(t>=60000000)&(end<1350000000)
x=np.column_stack((a[mask,5:],np.ones(mask.sum())))
y=b[np.searchsorted(b[:,0],end[mask],side='right')-1,1]-a[mask,1]
beta=np.linalg.lstsq(x,y,rcond=None)[0]
result=dict(corrected_source_ifj_feature_rows=len(a),midpoint_changes=len(b),
    exact_equality_to_fresh_old_source_prefix=True,fit_rows=int(mask.sum()),
    max_error_corrected_ifj_literals=float(np.max(abs(beta-np.array([*s.COEF,s.INTERCEPT])))),
    hb_enabled_during_extraction=True,orders_sent=0,scope='prefix [0,1350)s only, no economic score')
(HERE/'ifj-prefix-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
