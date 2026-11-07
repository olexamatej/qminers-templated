"""Prefix-only HB25 OLS and sequential live feature correspondence; no economic replay."""
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import numpy as np
from scipy.linalg import lstsq
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiment_tools import hb25
from experiment_tools.time_splits import Fold
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator
assert ExchangeSimulator.__module__=='simulator._engine_native'
cache=ROOT/'logs'/HERE.name/'hb-prefix'
# Reuse timestamp-bounded CSV only, no suffix read or replay.
data=ROOT/'logs/r2-20261107-230000z-gauntlet-forecast/prefix.csv'
hb25.prepare(data,cache,1350000000)
fold=Fold('expanding',1,((67,1350000000),),(1350000041,1800000032))
fit=hb25.fit(fold,cache,HERE)
z=np.load(cache/'labels.npz');mask=fold.training_mask(z['information_start'],z['information_end'])&z['label_available']
x=np.load(cache/'features.npy',mmap_mode='r');y=z['y'][mask];y-=y.mean()
qr,_,rank,_=lstsq(x[mask],y,lapack_driver='gelsy')
beta=np.array([fit['intercept'],*fit['coef']]);assert rank==26
assert np.max(abs(qr-beta))<1e-10
s=load_strategy_from_file(HERE/'source.py')
d=np.load(cache/'market.npy',mmap_mode='r')
weights=np.array([s.INTERCEPT_HB,*s.COEF_HB])
errors=[]; first_errors=[]
# Sequential state uses every row, even when prediction comparison is sampled.
for i,row in enumerate(d):
    now,b,a,bq,aq,b2,a2,nb,na,bv,sv=map(int,row)
    trades=[]
    if bv:trades.append(NS(taker_owner='market',book_side='ask',quantity=bv))
    if sv:trades.append(NS(taker_owner='market',book_side='bid',quantity=sv))
    live=s._hb(now,b,a,bq,aq,b2,a2,nb,na,trades)
    if i%1000==0:
        error=abs(live-float(x[i]@weights))
        if mask[i]:errors.append(error)
        if error>1e-9 and len(first_errors)<10:first_errors.append(dict(row=i,timestamp=now,error=error,eligible=bool(mask[i])))
result=dict(member='Dominik Huml',model='gpt-6-astra',effort='high',backend=ExchangeSimulator.__module__,
    prefix_end_exclusive_us=1350000000,prefix_csv_sha256=hashlib.sha256(data.read_bytes()).hexdigest(),
    training_rows=int(mask.sum()),max_label_endpoint_us=int(z['information_end'][mask].max()),
    min_feature_information_start_us=int(z['information_start'][mask].min()),
    independent_qr_max_coefficient_error=float(np.max(abs(qr-beta))),
    sequential_feature_rows=len(d),eligible_sampled_predictions=len(errors),
    max_eligible_prediction_error=max(errors),first_prediction_mismatches=first_errors,
    actual_hb_feature_correspondence=max(errors)<1e-9,
    fit_is_research_artifact_only=True,economic_measurements=0,
    target='mid(t+1.005s)-mid(t+0.005s), training mean removed')
(HERE/'prefix-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
