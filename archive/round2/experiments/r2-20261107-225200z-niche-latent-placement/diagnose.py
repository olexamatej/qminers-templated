"""Public-only robust placement diagnostic; all outputs remain in this experiment."""
import hashlib
import importlib.util
import json
from pathlib import Path
import time
import numpy as np
from simulator.simulator import ExchangeSimulator, SimulationConfig

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'research/ifj_niche_wave_20261107/baseline_181377.py'
DATA = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-toxicity-model/data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv')

def center(v):
    if not v:
        return 0.0
    v = sorted(v)
    n = len(v)
    return (v[n//2] + v[(n-1)//2]) * .5 - sum(v)/n

def shape(s):
    return [center([s.in_r[i] for i in range(p, len(s.in_r)) if s.in_s[i] == side])
            for p in (s.p1, s.p2) for side in (1, -1)]

def load():
    spec = importlib.util.spec_from_file_location('placement_parent', BASE)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.InsertFairMM

def fit(a, z, target, train):
    projection = np.linalg.lstsq(a[train], z[train], rcond=None)[0]
    rz = z - a @ projection
    scale = np.maximum(np.std(rz[train], axis=0), 1e-8)
    b = rz / scale
    w = np.linalg.solve(b[train].T @ b[train] / train.sum() + .001*np.eye(z.shape[1]), b[train].T @ target[train] / train.sum()) / scale
    return rz @ w, projection, w

def main():
    start = time.monotonic()
    assert center([-2,0,2]) == 0
    assert center([-1,-1,2]) == -1
    assert center([]) == 0 and center([2]) == 0
    assert center([0,2]) == 0
    print('synthetic PASS: equal mean/count, distinct L1 center; empty/single/even', flush=True)
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert hashlib.sha256(BASE.read_bytes()).hexdigest() == 'e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e'
    cls = load()
    class Recorder(cls):
        def __init__(self):
            super().__init__()
            self.QUOTE = self.TAKE_TH = self.SNIPE = self.IMPJ_K = 0
            self.extra = []
            self.start_recording()
        def send_order(self, request):
            raise AssertionError('no action send')
        def cancel_order(self, oid):
            raise AssertionError('no action cancel')
        def modify_order(self, oid, quantity):
            raise AssertionError('no action modify')
        def on_order_book_change(self, snapshot, trades):
            before = len(self.rec)
            super().on_order_book_change(snapshot, trades)
            if len(self.rec) != before:
                self.extra.append(shape(self) + [self.nb1,self.na1,self.nb2,self.na2,self.cf_c])
    s = Recorder()
    cfg = SimulationConfig(public_depth=20,max_position=100,max_potential_position=1000,
                           position_breach_penalty_per_second=10000,order_accept_delay_ms=5)
    result = ExchangeSimulator(s,cfg).run(DATA,end_us=1_350_000_000)
    assert result.fills == result.traded_volume == result.pnl == 0
    rec, extra, mids = np.array(s.rec), np.array(s.extra), np.array(s.rec_mid)
    t, x = rec[:,0],rec[:,5:]
    y = mids[np.searchsorted(mids[:,0],t+500000,side='right')-1,1]-rec[:,1]
    valid = (t>=60e6)&(t+500000<mids[-1,0])
    baseline=x @ np.array(cls.COEF)+cls.INTERCEPT
    controls=np.column_stack([x,np.ones(len(t)),np.log1p(extra[:,4:8]),extra[:,8]])
    z=extra[:,:4]
    scores=[]
    for end in (900,1050,1200):
        train=valid&(t+500000<end*1e6)
        test=valid&(t>=end*1e6)&(t+500000<(end+150)*1e6)
        # Fair control fits the same controls without access to shape.
        control_w=np.linalg.lstsq(controls[train],(y-baseline)[train],rcond=None)[0]
        control=baseline+controls@control_w
        delta,projection,w=fit(controls,z,y-control,train)
        old=np.mean((y[test]-control[test])**2)
        new=np.mean((y[test]-control[test]-delta[test])**2)
        original=np.mean((y[test]-baseline[test])**2)
        scores.append(dict(fit_end_s=end,rows=int(test.sum()),fixed_parent_mse=float(original),control_mse=float(old),shape_mse=float(new),relative_improvement=float(1-new/old),weights=w.tolist(),max_fit_control_covariance=float(np.max(np.abs(controls[train].T@(z-controls@projection)[train])))))
    gain=1-sum(v['rows']*v['shape_mse'] for v in scores)/sum(v['rows']*v['control_mse'] for v in scores)
    passed=sum(v['relative_improvement']>0 for v in scores)>=2 and scores[-1]['relative_improvement']>0 and gain>=.002
    evidence=dict(attribution=dict(member='Dominik Huml',model='gpt-6-astra',reasoning_effort='high'),kind='no-action-prefix-diagnostic-not-economic',parent_sha256=hashlib.sha256(BASE.read_bytes()).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),dataset_sha256=DATA.stem,rows=len(rec),last_market_us=int(mids[-1,0]),screens=scores,pooled_relative_improvement=float(gain),passed=bool(passed),synthetic_checks='passed',no_action_assertions='passed',native_module=ExchangeSimulator.__module__,runtime_seconds=time.monotonic()-start)
    (HERE/'evidence').mkdir(exist_ok=True)
    (HERE/'evidence/diagnostic.json').write_text(json.dumps(evidence,indent=2)+'\n')
    np.savez_compressed('/tmp/niche-latent-placement-prefix.npz',rec=rec,extra=extra,mids=mids)
    print(json.dumps(evidence,indent=2),flush=True)
if __name__=='__main__':
    main()
