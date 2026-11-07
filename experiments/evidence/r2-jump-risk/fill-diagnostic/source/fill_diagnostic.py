"""Supplementary controls on frozen market observations and existing R2-refit fills."""
import json
from pathlib import Path
import numpy as np
from diagnose import END, PREFIX, FOLDS, features

rows = np.load('logs/r2_jump_risk/market_train.npz')['rows']
t = rows[:, 0].astype(np.int64)
m = rows[:, 1]
flow = features(rows)['flow']
alarm = np.abs(flow) >= 507
valid = np.isfinite(m)


def warning_at(onset, direction):
    lo = np.searchsorted(t, onset-100_000, side='left')
    hi = np.searchsorted(t, onset-5000, side='right')
    ix = np.arange(lo, hi)
    return bool(np.any(alarm[ix] & (np.sign(flow[ix])==direction)))


first = json.loads(Path('experiments/evidence/r2-jump-risk/market-diagnostic/diagnostic.json').read_text())
onsets = []
changes = np.flatnonzero(valid[1:] & valid[:-1] & (np.diff(m)!=0))+1
for start in first['episode_start_seconds']:
    anchor = np.searchsorted(t, round(start*1e6), side='right')-1
    end = np.searchsorted(t, round(start*1e6)+100_000, side='right')-1
    q = np.searchsorted(changes, anchor+1)
    if q<len(changes) and t[changes[q]] <= round(start*1e6)+100_000:
        onsets.append((t[changes[q]], int(np.sign(m[end]-m[anchor]))))

controls = []
for shift in [2_000_000,5_000_000,10_000_000]:
    eligible = [(o+shift,s) for o,s in onsets if o+shift+100_000<END]
    controls.append({'shift_us':shift,'n':len(eligible),
                     'window_matched_warnings':sum(warning_at(o,s) for o,s in eligible)})

result = {'onsets':len(onsets),'timely':sum(warning_at(o,s) for o,s in onsets),
          'same100ms_window_shift_controls':controls,'fills':[]}
for name in ['tsl0','vol21']:
    for fold in range(1,6):
        path = Path(f'/home/dev/.t3/r2-refit-logs-20261107/{name}-f{fold}/fills.csv')
        f = np.loadtxt(path,delimiter=',',skiprows=1,ndmin=2)
        ft,sign,price,qty,kind,inv,pred,b,a = f.T
        # Strictly previous callback for pre-fill market state. No same-timestamp information.
        before = np.searchsorted(t,ft,side='left')-1
        safe = np.searchsorted(t,ft-5000,side='right')-1
        later = np.searchsorted(t,ft+100_000,side='right')-1
        eligible = (before>=0)&(safe>=0)&(later<len(t))&(ft+100_000<FOLDS[fold])&(kind<8)
        eligible &= valid[np.maximum(before,0)]&valid[np.maximum(safe,0)]&valid[np.minimum(later,len(t)-1)]
        adverse = -sign*(m[later]-m[before])
        loss = eligible & (adverse>=2)
        ok = eligible & ~loss
        nowalarm = alarm[safe] & (np.sign(flow[safe])==-sign)
        anywarn = np.array([warning_at(int(x),int(-s)) for x,s in zip(ft,sign)])
        # Causal flags before fill, not a counterfactual cancellation/fill result.
        def stats(mask):
            lots = qty[mask].sum()
            return {'matches':int(mask.sum()),'lots':int(lots),
                    'alarm_at_last_cancelable_callback_match_frac':float(nowalarm[mask].mean()) if mask.any() else None,
                    'alarm_at_last_cancelable_callback_lot_frac':float(qty[mask & nowalarm].sum()/lots) if lots else None,
                    'any_warning_in_preceding100ms_match_frac':float(anywarn[mask].mean()) if mask.any() else None,
                    'adverse100ms_mid_ticks_lotmean':float(np.sum(qty[mask]*adverse[mask])/lots) if lots else None}
        result['fills'].append({'strategy':name,'fold':fold,'tail_censored':int(np.sum((kind<8)&~eligible)),
                                'adverse_mid_loss':stats(loss),'other_passive':stats(ok)})

grid=np.arange(PREFIX,END-100_000,5000)
ix=np.searchsorted(t,grid,side='right')-1
endix=np.searchsorted(t,grid+100_000,side='right')-1
ok=valid[ix]&valid[endix]
jump=np.abs(m[endix]-m[ix])>=2
active=alarm[ix]&ok
correct=np.sign(m[endix]-m[ix])==np.sign(flow[ix])
result['directional']={'alarm_samples':int(active.sum()),'jump_samples':int(np.sum(active&jump)),
                       'correct_direction_jumps':int(np.sum(active&jump&correct)),
                       'opposite_direction_jumps':int(np.sum(active&jump&~correct)),
                       'precision_correct_jump':float(np.sum(active&jump&correct)/active.sum())}
out=Path('experiments/evidence/r2-jump-risk/fill-diagnostic')
out.mkdir(parents=True,exist_ok=False)
(out/'diagnostic.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
