"""Frozen, no-action prefix screen; no economics, fit, threshold search or suffix labels."""
from pathlib import Path
import ast
import hashlib
import json
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREFIX = Path('/tmp/ifj-insert-information-diagnostic/prefix.npz')
MARKET = Path('/home/dev/.t3/worktrees/qminers-templated/t3-b6d3a241/logs/toxval/market.npy')
BASE = ROOT / 'research/ifj_niche_wave_20261107/baseline_181377.py'
CUTOFF = 1_350_000_000


def detect(rec, control=False):
    state = 0
    start = 0
    touch = 0
    emitted = False
    last = -10**18
    episodes = []
    for i, row in enumerate(rec):
        t, mid, spread = row[:3]
        db, da = row[5]-row[7], row[6]-row[8]
        if control:
            sign = 1 if da >= .5 and abs(db) <= .25 else (-1 if db <= -.5 and abs(da) <= .25 else 0)
        else:
            sign = 1 if db >= .5 and abs(da) <= .25 else (-1 if da <= -.5 and abs(db) <= .25 else 0)
        # Control has opposite leading side; its stale touch is bid for UP, ask for DOWN.
        stale = mid + (-sign if control else sign) * spread / 2
        if sign != state or stale != touch or (not emitted and t-start > 150_000):
            state, start, touch, emitted = sign, t, stale, False
        if sign and not emitted and 50_000 <= t-start <= 150_000 and t-last >= 500_000:
            emitted = True
            last = t
            if t >= 60_000_000 and t+500_000 < CUTOFF:
                episodes.append((i, sign))
    return episodes


def test_detector():
    def row(t, db=1, da=0, mid=100., spread=2):
        r=np.zeros(20); r[:3]=(t,mid,spread); r[5:9]=(db,da,0,0); return r
    t=60_000_000
    assert detect(np.array([row(t),row(t+49_999)])) == []
    assert detect(np.array([row(t),row(t+50_000)])) == [(1,1)]
    assert detect(np.array([row(t+k*50_000) for k in range(20)])) == [(1,1)]
    assert detect(np.array([row(t),row(t+50_000,mid=101)])) == []
    assert detect(np.array([row(t,0,-1),row(t+50_000,0,-1)])) == [(1,-1)]
    assert detect(np.array([row(t,0,1),row(t+50_000,0,1)]),True) == [(1,1)]
    assert detect(np.array([row(t),row(t+150_001)])) == []
    assert detect(np.array([row(CUTOFF-500_000),row(CUTOFF-450_000)])) == []
    assert detect(np.array([row(t),row(t+50_000),row(t+100_000,0,0),row(t+550_000),row(t+600_000)])) == [(1,1),(4,1)]
    return 9


def main():
    tests=test_detector()
    z=np.load(PREFIX)
    rec=z['rec']; mids=z['mids']
    assert rec[:,0].max() < CUTOFF and mids[:,0].max() < CUTOFF
    # Timestamp search only; all price/quantity reads below strictly before cutoff.
    all_market=np.load(MARKET,mmap_mode='r')
    stop=np.searchsorted(all_market[:,0], CUTOFF, side='left')
    market=all_market[:stop]
    cls=next(n for n in ast.parse(BASE.read_text()).body if isinstance(n,ast.ClassDef))
    params={n.targets[0].id:ast.literal_eval(n.value) for n in cls.body if isinstance(n,ast.Assign) and n.targets[0].id in ('COEF','INTERCEPT')}
    pred=np.clip(rec[:,5:] @ np.array(params['COEF'])+params['INTERCEPT'],-6,6)
    def measure(episodes):
        out=[]
        for i,s in episodes:
            t,mid,spread=rec[i,:3]
            j=np.searchsorted(market[:,0],t+5000,side='right')-1
            k=np.searchsorted(mids[:,0],t+500000,side='right')-1
            assert market[j,0]<CUTOFF and mids[k,0]<CUTOFF
            px=mid+s*spread/2
            later_px=market[j,2 if s>0 else 1]
            available=s*(later_px-px)<=0
            qty=float(market[j,4 if s>0 else 3]) if available else 0.
            y=s*(mids[k,1]-mid)
            out.append(dict(index=int(i),time_us=int(t),sign=s,spread=float(spread),pred=float(s*pred[i]),
                            residual=float(y-s*pred[i]),markout=float(y),available=bool(available),
                            qty_lower_bound=qty,executable_markout=float(y-spread/2) if available else None,
                            activity=[float(abs(rec[i,k])) for k in (9,13,14)]))
        return out
    treatment=measure(detect(rec)); control=measure(detect(rec,True))
    used=set(); pairs=[]
    for a in treatment:
        candidates=[(sum((u-v)**2 for u,v in zip(a['activity'],b['activity'])),j,b) for j,b in enumerate(control)
                    if j not in used and a['sign']==b['sign'] and a['spread']==b['spread'] and abs(a['pred']-b['pred'])<=.25]
        if candidates:
            _,j,b=min(candidates,key=lambda q:(q[0],q[1])); used.add(j)
            pairs.append(dict(treatment_us=a['time_us'],control_us=b['time_us'],residual_delta=a['residual']-b['residual'],pred_gap=a['pred']-b['pred']))
    def avg(vals): return float(np.mean(vals)) if vals else None
    def summarize(rows):
        return dict(episodes=len(rows),mean_residual=avg([r['residual'] for r in rows]),
                    mean_markout=avg([r['markout'] for r in rows]),availability_5ms=avg([r['available'] for r in rows]),
                    mean_available_qty=avg([r['qty_lower_bound'] for r in rows if r['available']]),
                    executable_mid_markout=avg([r['executable_markout'] for r in rows if r['available']]))
    a=summarize(treatment); b=summarize(control); delta=avg([p['residual_delta'] for p in pairs])
    gates=dict(episodes=a['episodes']>=30,pairs=len(pairs)>=20,residual=a['mean_residual'] is not None and a['mean_residual']>.1,
               control_delta=delta is not None and delta>.1,available=a['availability_5ms'] is not None and a['availability_5ms']>=.5,
               executable=a['executable_mid_markout'] is not None and a['executable_mid_markout']>0)
    result=dict(kind='prefix_screen_not_pnl',attribution=dict(member='Dominik Huml',model='gpt-6-astra',reasoning_effort='high'),
                source_sha256=hashlib.sha256(BASE.read_bytes()).hexdigest(),prefix_sha256=hashlib.sha256(PREFIX.read_bytes()).hexdigest(),
                tests_passed=tests,prefix_rows=len(rec),cutoff_us=CUTOFF,treatment=a,negative_control=b,matched_pairs=len(pairs),
                paired_residual_delta=delta,gates=gates,decision='economic_candidate' if all(gates.values()) else 'stop',
                limitations=['50ms sampling cannot observe sub50ms lead-lag; result only rejects this sustained-state definition',
                             'Fixed parent coefficients fitted on this same prefix; residual diagnostic is in-sample, not independent evaluation',
                             'Market-only trace; own IOC changes realized future book, no claim of counterfactual fills',
                             '5ms availability based on touch quantity, not individual order survival',
                             'Prefix cache reused from instrumented parent; no-action methods and feature formula inspected, full provenance not regenerated'])
    (HERE/'evidence'/'screen.json').write_text(json.dumps(result,indent=2)+'\n')
    (HERE/'evidence'/'episodes.json').write_text(json.dumps(dict(treatment=treatment,negative_control=control,pairs=pairs),indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__ == '__main__': main()
