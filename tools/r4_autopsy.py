"""Offline R4 autopsy. Reads saved observations; cannot run the exchange or fit models.

python tools/r4_autopsy.py --core-reference /tmp/qminers-r4-control-ride-off.json \
    --baseline-reference /tmp/qminers-r4-control-baseline.json

All of R4 is TRAIN, one continuous account. Windows below are descriptive only.
Raw observations are intentionally git-ignored under logs/autopsy.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HORIZONS = {"5ms": 5_000, "100ms": 100_000, "1s": 1_000_000,
            "5s": 5_000_000, "30s": 30_000_000}


class Ledger:
    """cash + inventory*mid = spread capture + integral inventory d(mid)."""
    def __init__(self):
        self.mid = None
        self.inventory = 0
        self.cash = 0.0
        self.spread = 0.0
        self.carry = 0.0

    def mark(self, mid):
        contribution = 0.0 if self.mid is None else self.inventory * (mid - self.mid)
        self.carry += contribution
        self.mid = mid
        return contribution

    def fill(self, sign, quantity, price):
        if self.mid is None:
            raise ValueError("A fill has no valid two-sided reference midpoint")
        capture = sign * quantity * (self.mid - price)
        self.spread += capture
        self.inventory += sign * quantity
        self.cash -= sign * quantity * price
        return capture


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def dump(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def asof(t, values, query, initial=np.nan, strict=False):
    """Last observed value, preserving missing prefixes (and same-time ordering)."""
    index = np.searchsorted(t, query, side='left' if strict else 'right') - 1
    return np.where(index >= 0, np.asarray(values)[np.maximum(index, 0)], initial)


def drawdown(t, pnl):
    depth = np.maximum.accumulate(pnl) - pnl
    trough = int(np.argmax(depth))
    peak = int(np.argmax(pnl[:trough+1]))
    recovered = np.flatnonzero(pnl[trough:] >= pnl[peak])
    end = trough + int(recovered[0]) if len(recovered) else None
    return dict(depth=float(depth[trough]), peak_s=float(t[peak]/1e6),
                trough_s=float(t[trough]/1e6),
                recovered_s=float(t[end]/1e6) if end is not None else None)


def ranked_windows(t, pnl, seconds, count=5):
    # Curve is 1s sampled; exclude its irregular tail from fixed-duration rankings.
    starts = np.searchsorted(t, t-seconds*1e6, side='right')-1
    valid = np.flatnonzero((starts >= 0) & (t-t[np.maximum(starts,0)] == seconds*1e6))
    delta = pnl[valid] - pnl[starts[valid]]
    out = {}
    for label, direction in [('best', -1), ('worst', 1)]:
        chosen = []
        for j in np.argsort(direction*delta, kind='stable'):
            end, start = int(valid[j]), int(starts[valid[j]])
            if any(start < b and end > a for a, b in chosen):
                continue
            chosen.append((start, end))
            if len(chosen) == count:
                break
        out[label] = [dict(start_s=float(t[a]/1e6),end_s=float(t[b]/1e6),
                           pnl=float(pnl[b]-pnl[a])) for a,b in chosen]
    return out


def fill_groups(fills, key):
    result = []
    for name, g in fills.groupby(key, observed=True, dropna=False):
        q = g.qty.sum()
        row = dict(group=str(name), segments=len(g), filled_orders=g.oid.nunique(),
                   volume=int(q), capture=float(g.capture.sum()),
                   capture_per_lot=float(g.capture.sum()/q),
                   pending_cancel_volume=int(g.loc[g.cancel_pending,'qty'].sum()))
        for horizon in HORIZONS:
            x = g.loc[g['markout_'+horizon].notna()]
            row['markout_'+horizon] = float(np.average(x['markout_'+horizon], weights=x.qty)) if len(x) else None
            row['eligible_volume_'+horizon] = int(x.qty.sum())
        result.append(row)
    return result


def export_dashboard(raw, analysis, destination):
    """Import completed observations without fabricating replay exit codes/timestamps."""
    baseline=json.loads((ROOT/'results/baseline-round4.json').read_text())
    summary=json.loads((analysis/'summary.json').read_text())
    position=pd.read_csv(analysis/'curve.csv').inventory.to_list()
    destination.mkdir(parents=True,exist_ok=True)
    variants=[('core','Jádro bez rideru',{'RIDE':False},summary['metrics']),
              *[(r['policy'],{'no-fv':'Jádro bez FV','no-residual':'Jádro bez R3 residual'}[r['policy']],
                 r['overrides'],r['metrics']) for r in summary['ablations']]]
    for policy,name,overrides,metrics in variants:
        path=raw/policy/'curve.npz'
        with np.load(path) as saved:
            curve={'t':(saved['t']/1e6).tolist(),'pnl':saved['pnl'].tolist()}
        if curve['pnl'][-1]!=metrics['pnl'] or curve['t'][-1]!=float(baseline['dataset']['last_time_s']):
            raise ValueError(f'{policy}: saved curve does not reach the completed result')
        if policy=='core':
            if len(position)!=len(curve['t']):
                raise ValueError('Position and PnL samples differ')
            curve['inventory']=position
        receipt=dict(protocol='saved-full-train-observation-v1',name=name,experiment='Round 4 · rozbor jádra',
                     claim='Uložený dokončený běh přes celý R4 TRAIN; původní váhy s uvedenými přepínači.',
                     completed_at=None,imported_at=datetime.now(timezone.utc).isoformat(),
                     source_commit='7bfef07f40fd0f5c66de31e735441cbd7ed52c57',
                     strategy={**baseline['strategy'],'overrides':overrides},dataset=baseline['dataset'],
                     replay={k:baseline['replay'][k] for k in ['accounts','refit','splits','latency_seconds',
                             'max_position','max_potential_position','position_breach_penalty_per_second']},
                     attribution=summary['attribution'],metrics=metrics,
                     checks={'reached_last_market_event':True,'final_curve_matches_result':True},
                     evidence={'source':f'analysis/r4-baseline/{"core-reference" if policy=="core" else policy}.json',
                               'curve_source':str(path.relative_to(ROOT)),'curve_sha256':sha(path),
                               'completion_time':'Not recorded; imported_at is the import time, not replay completion.'})
        dump(destination/f'{policy}-round4.json',receipt)
        dump(destination/f'{policy}-round4.curve.json',curve)


def analyse(args):
    raw, out = args.raw, args.out
    out.mkdir(parents=True, exist_ok=True)
    f = pd.read_csv(raw/'core/fills.csv.gz')
    o = pd.read_csv(raw/'core/orders.csv.gz')
    with np.load(raw/'core/trace-recovered.npz') as z:
        trace = {k:z[k] for k in z.files}
    with np.load(raw/'core/curve.npz') as z:
        ct, cp = z['t'], z['pnl']
    reference = json.loads(args.core_reference.read_text())
    baseline = json.loads(args.baseline_reference.read_text())
    metrics = reference['metrics']
    bt, bp = np.asarray(baseline['curve']).T
    t, mid, inv = trace['t'], trace['mid'], trace['inv']
    eq = trace['cash'] + inv*mid - trace['penalty']
    first, last = reference['first_timestamp_us'], reference['last_timestamp_us']
    age = f.t-f.sent_t
    assert np.array_equal(np.asarray(reference['curve']), np.column_stack([ct,cp]))
    assert np.array_equal(ct, bt)
    assert len(set(len(x) for x in trace.values())) == 1
    assert np.all(np.diff(t)>=0) and f.t.is_monotonic_increasing
    assert len(f) == 14523 and len(o) == 30097 and o.oid.is_unique
    assert f.oid.nunique() == metrics['fills']
    assert f.qty.sum() == metrics['traded_volume']
    assert (f.sign*f.qty).sum() == metrics['inventory']
    assert (-f.sign*f.qty*f.price).sum() == metrics['cash']
    assert np.array_equal(f.inv_before.to_numpy()[1:],f.inv_after.to_numpy()[:-1])
    assert np.array_equal(f.inv_before+f.sign*f.qty,f.inv_after)
    assert age.min() >= 5000
    assert np.allclose(f.capture, f.sign*f.qty*(f.mid-f.price),atol=0,rtol=0)
    assert t[-1] <= last and trace['cash'][-1] == metrics['cash'] and inv[-1] == metrics['inventory']
    capture = float(f.capture.sum())
    carry = float((f.sign*f.qty*(mid[-1]-f.mid)).sum())
    mark = float(metrics['inventory']*(metrics['mark_price']-mid[-1]))
    penalty = float(metrics['breach_penalty'])
    assert abs(capture+carry+mark-penalty-metrics['pnl']) < 1e-7
    # Inventory is constant between consecutive fill references, so this second
    # exact calculation also separates carry earned while long versus short.
    interval_carry=f.inv_after.to_numpy()*np.diff(np.r_[f.mid.to_numpy(),mid[-1]])
    assert abs(interval_carry.sum()-carry)<1e-7
    carry_by_position={label:float(interval_carry[np.sign(f.inv_after)==sign].sum())
                       for label,sign in [('long',1),('short',-1),('flat',0)]}
    # Exact inventory occupation: fills are the only position-changing events.
    dt = np.diff(np.r_[first,f.t.to_numpy(),last])/1e6
    held = np.r_[0,f.inv_after.to_numpy()]
    assert dt.min() >= 0
    breach_s = float(dt[np.abs(held)>100].sum())
    assert abs(breach_s*10000-penalty) < 1e-7
    inventory = dict(long_s=float(dt[held>0].sum()),short_s=float(dt[held<0].sum()),
                     flat_s=float(dt[held==0].sum()),at_limit_s=float(dt[np.abs(held)==100].sum()),
                     breach_s=breach_s,maximum_abs=int(np.abs(held).max()),
                     mean=float(np.average(held,weights=dt)),mean_abs=float(np.average(np.abs(held),weights=dt)))
    # As-of callback quotes: never select a future quote or clamp the file's tail.
    staleness = {}
    for name, horizon in HORIZONS.items():
        query = f.t.to_numpy()+horizon
        previous_t = asof(t,t,query)
        fm = asof(t,mid,query)
        eligible = (query <= t[-1]) & (query >= t[0])
        f['markout_'+name] = np.where(eligible, f.sign*(fm-f.price), np.nan)
        ages = query[eligible]-previous_t[eligible]
        staleness[name] = dict(median_us=float(np.median(ages)),p99_us=float(np.quantile(ages,.99)),max_us=float(ages.max()))
    f['side'] = np.where(f.sign>0,'buy','sell')
    f['execution'] = np.where(f.maker,'maker','taker')
    f['inventory_action'] = np.where(np.abs(f.inv_after)<np.abs(f.inv_before),'reducing',
                                    np.where(np.abs(f.inv_after)>np.abs(f.inv_before),'increasing','same absolute'))
    f['age_bin'] = pd.cut(age/1000,[0,10,50,100,500,1000,np.inf],right=False)
    # Policy-specific send signal: normal takes exclude FV, volatile takes include it.
    send_regime = f.oid.map(o.set_index('oid').regime)
    send_signal = f.sent_pred + np.where((f.site=='_take') & (send_regime==0),0,f.sent_fv)
    f['signal_bin'] = pd.cut(f.sign*send_signal,[-np.inf,-.5,0,.5,1,2,np.inf],right=False)
    grouped = {k:fill_groups(f,k) for k in ['site','execution','regime','side','inventory_action','age_bin','signal_bin','cancel_pending']}
    f['site_regime']=f.site+' / '+f.regime.astype(str)
    grouped['site_regime']=fill_groups(f,'site_regime')
    execution=[]
    for site,g in o.groupby('site'):
        x=f.loc[f.site==site]
        execution.append(dict(site=site,sent_orders=len(g),requested_volume=int(g.qty.sum()),
                              filled_orders=x.oid.nunique(),fill_order_fraction=x.oid.nunique()/len(g),
                              executed_volume=int(x.qty.sum()),execution_fraction=float(x.qty.sum()/g.qty.sum())))
    # Minute increments telescope to the existing full-TRAIN curve; no account resets.
    boundaries=np.r_[np.arange(0,len(cp)-1,60),len(cp)-1]
    minutes=pd.DataFrame(dict(start_s=ct[boundaries[:-1]]/1e6,end_s=ct[boundaries[1:]]/1e6,
                              pnl=np.diff(cp[boundaries])))
    assert len(minutes)==100 and abs(minutes.pnl.sum()-metrics['pnl'])<1e-7
    for a,b in [('baseline',bp),('rider_delta',bp-cp)]:
        minutes[a]=np.diff(b[boundaries])
    market=pd.read_csv(ROOT/'dashboard/market/round4_1s.csv')
    market['abs_move']=market.mid.diff().abs().fillna(0)
    for column in ['volume','trades','abs_move']:
        minutes['market_'+column]=[float(market.loc[(market.t_s>a)&(market.t_s<=b),column].sum())
                                   for a,b in zip(minutes.start_s,minutes.end_s)]
    minutes['own_volume']=[int(f.loc[(f.t>a*1e6)&(f.t<=b*1e6),'qty'].sum())
                           for a,b in zip(minutes.start_s,minutes.end_s)]
    minutes.to_csv(out/'minutes.csv',index=False)
    concentration=dict(winning_minutes=int((minutes.pnl>0).sum()),losing_minutes=int((minutes.pnl<0).sum()),
                       median_minute=float(minutes.pnl.median()),
                       gross_positive_minutes=float(minutes.loc[minutes.pnl>0,'pnl'].sum()),
                       gross_negative_minutes=float(minutes.loc[minutes.pnl<0,'pnl'].sum()),
                       **{f'top{n}_minutes_share':float(minutes.pnl.nlargest(n).sum()/cp[-1]) for n in [1,5,10]})
    # Single callback quote steps, clustered when consecutive large steps are <=250ms apart.
    steps=np.diff(mid)
    before=asof(f.t.to_numpy(),f.inv_after.to_numpy(),t[1:],initial=0,strict=True)
    callback_carry=before*steps
    step_bins=pd.cut(np.abs(steps),[0,.5,2,5,10,20,np.inf],right=False)
    step_stats=pd.DataFrame(dict(band=step_bins,move=steps,carry=callback_carry))
    step_summary=[]
    for name,g in step_stats.groupby('band',observed=True):
        step_summary.append(dict(band=str(name),count=len(g),abs_move=float(g.move.abs().sum()),
                                 approximate_carry=float(g.carry.sum())))
    jumps=[]
    large=np.flatnonzero(np.abs(steps)>=5)+1
    clusters=np.split(large,np.flatnonzero(np.diff(t[large])>250000)+1)
    for indices in clusters:
        if not len(indices):continue
        a,b=int(indices[0]),int(indices[-1])
        at=t[a]; start=t[a-1]; end=t[b]
        position=float(asof(f.t.to_numpy(),f.inv_after.to_numpy(),at,initial=0,strict=True))
        move=float(mid[b]-mid[a-1])
        near=f.loc[(f.t>=at-1e6)&(f.t<=end+1e6)]
        row=dict(t_s=float(at/1e6),last_s=float(end/1e6),large_steps=len(indices),
                 net_move=move,max_step=float(np.abs(steps[indices-1]).max()),
                 inventory_before=position,aligned=bool(position*move>0),
                 approximate_step_carry=float(callback_carry[indices-1].sum()),
                 nearby_volume=int(near.qty.sum()),pending_cancel_volume=int(near.loc[near.cancel_pending,'qty'].sum()))
        for horizon in [1,5,30]:
            lo,hi=at-horizon*1e6,end+horizon*1e6
            row[f'equity_pm{horizon}s']=float(asof(t,eq,hi)-asof(t,eq,lo)) if lo>=t[0] and hi<=t[-1] else None
        jumps.append(row)
    jumps=pd.DataFrame(jumps)
    jumps.to_csv(out/'jumps.csv',index=False)
    # Position-sign episodes: mark-to-mid equity changes, not realized/FIFO trade PnL.
    change=np.r_[0,np.flatnonzero(np.diff(np.sign(inv))!=0)+1,len(t)]
    episodes=[]
    for a,b in zip(change[:-1],change[1:]):
        end=min(int(b),len(t)-1)
        if inv[a]==0 or end==a:continue
        segment=eq[a:end+1]-eq[a]
        episodes.append(dict(start_s=float(t[a]/1e6),end_s=float(t[end]/1e6),
                             direction='long' if inv[a]>0 else 'short',duration_s=float((t[end]-t[a])/1e6),
                             equity_change=float(segment[-1]),mfe=float(segment.max()),mae=float(segment.min())))
    episodes=pd.DataFrame(episodes)
    episodes.to_csv(out/'position-episodes.csv',index=False)
    pd.DataFrame(dict(t_s=ct/1e6,core=cp,baseline=bp,rider_delta=bp-cp,
                      mid=asof(t,mid,ct),inventory=asof(f.t.to_numpy(),f.inv_after.to_numpy(),ct,initial=0))).to_csv(out/'curve.csv',index=False)
    # Existing completed ablations only. Never resume incomplete runs.
    ablations=[]
    for name in ['no-fv','no-residual']:
        r=json.loads((raw/name/'receipt.json').read_text())
        assert r['strategy_sha256']==sha(ROOT/'strategies/baseline.py') and r['last_event_us']==last
        assert r['data_sha256']=='61c0b6d149e5e50806f1b09ba17fa69ac3e5d8d2cf884d6f11ce17b833af8a56'
        ablations.append(dict(policy=name,overrides=r['overrides'],metrics=r['metrics'],
                              lost_vs_core=metrics['pnl']-r['metrics']['pnl']))
        dump(out/(name+'.json'),r)
    dump(out/'core-reference.json',{k:v for k,v in reference.items() if k!='curve'})
    dump(out/'baseline-reference.json',{k:v for k,v in baseline.items() if k!='curve'})
    controls=json.loads(args.controls_reference.read_text())
    assert controls['strategy_sha256']==sha(ROOT/'strategies/baseline.py')
    dump(out/'controls-reference.json',controls)
    summary=dict(
        protocol='Offline saved observations; entire R4 is TRAIN; fixed strategy weights; one continuous account; no replay launched by this tool.',
        attribution=dict(member='Dominik Huml',model='gpt-6.1-sol',reasoning_effort='high'),
        metrics=metrics,baseline_metrics=baseline['metrics'],
        decomposition=dict(spread_capture=capture,inventory_carry=carry,final_mark_adjustment=mark,penalty=-penalty,total=capture+carry+mark-penalty),
        carry_by_position=carry_by_position,
        inventory=inventory,fill_segments=len(f),filled_orders=f.oid.nunique(),sent_orders=len(o),
        execution=execution,groups=grouped,
        order_age_ms=dict(min=float(age.min()/1000),median=float(age.median()/1000),
                          p90=float(age.quantile(.9)/1000),p99=float(age.quantile(.99)/1000),max=float(age.max()/1000)),
        cancel_races=dict(segments=int(f.cancel_pending.sum()),volume=int(f.loc[f.cancel_pending,'qty'].sum()),
                          fraction_volume=float(f.loc[f.cancel_pending,'qty'].sum()/f.qty.sum())),
        markout_quote_staleness=staleness,concentration=concentration,
        tape_activity=dict(grid_first_s=float(market.t_s.iloc[0]),grid_last_s=float(market.t_s.iloc[-1]),
                           grid_market_volume=int(market.volume.sum()),
                           pnl_per_own_lot=metrics['pnl']/metrics['traded_volume'],
                           minute_pearson={k:float(minutes.pnl.corr(minutes[k])) for k in
                                           ['market_volume','market_trades','market_abs_move','own_volume']}),
        drawdown_1s=drawdown(ct,cp),drawdown_trace_mid=drawdown(t,eq),baseline_drawdown_1s=drawdown(bt,bp),
        windows={str(h):ranked_windows(ct,cp,h) for h in [1,5,30,60,300]},
        jump_threshold_counts={str(h):int((np.abs(steps)>=h).sum()) for h in [5,10,20]},
        jump_clusters=len(jumps),aligned_jump_clusters=int(jumps.aligned.sum()),
        callback_step_bands=step_summary,callback_carry_sum=float(callback_carry.sum()),
        rider=dict(delta=float(bp[-1]-cp[-1]),windows=ranked_windows(ct,bp-cp,30),
                   nonzero_curve_points=int(np.count_nonzero(bp-cp)),
                   best_minute=float(minutes.rider_delta.max()),worst_minute=float(minutes.rider_delta.min())),
        ablations=ablations,
        provenance=dict(strategy_sha256=sha(ROOT/'strategies/baseline.py'),first_event_us=first,last_event_us=last,
                        trace_points=len(t),trace_last_us=int(t[-1]),unobserved_trace_tail_us=int(last-t[-1]),
                        files={str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else p.name:sha(p) for p in [
                            raw/'core/fills.csv.gz',raw/'core/orders.csv.gz',raw/'core/trace-recovered.npz',raw/'core/curve.npz',
                            raw/'observer_source.py',args.core_reference,args.baseline_reference,args.controls_reference,
                            ROOT/'dashboard/market/round4_1s.csv']}),
        limitations=[
            'The observer completed the core replay, but export was interrupted. Only complete ZIP entries were recovered: t,mid,bid,ask,inv,cash,penalty. Full core curve exactly matches the pre-existing reference.',
            'Callback trace ends 50.619ms before the final event. Final PnL uses the saved exact simulator result, not trace extrapolation.',
            'Markouts use last observed callback midpoint at each horizon, weighted by executed lots; exclude horizons past trace end. Overlapping markouts are diagnostics, never additive realized PnL.',
            'Jump carry uses position strictly before timestamp times callback midpoint move. Same-timestamp fills and intra-sweep quote moves prevent exact jump PnL allocation. Exact total carry comes from the fill-reference accounting identity.',
            'Jumps mean callback mid changes >=5 ticks, clustered within250ms; not hidden fair-value announcements. Event +/- windows overlap and must not be summed.',
            'Regime and signal evidence exists at orders/fills only, not for the full time trajectory. Fill-conditioned results do not measure unconditional predictive performance.',
            'Rider analysis compares saved PnL curves; no rider fill trace survived. The two completed ablations are path-dependent marginal effects, not additive or independent component profits.',
            'All data is TRAIN. No out-of-sample generalization, capacity curve, fee stress or statistical significance claim follows from this one tape.',
        ])
    dump(out/'summary.json',summary)
    print(json.dumps({k:summary[k] for k in ['decomposition','inventory','concentration','drawdown_1s','cancel_races','rider','ablations']},indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=ROOT/'logs/autopsy')
    p.add_argument('--out',type=Path,default=ROOT/'analysis/r4-baseline')
    p.add_argument('--core-reference',type=Path,required=True)
    p.add_argument('--baseline-reference',type=Path,required=True)
    p.add_argument('--controls-reference',type=Path,default=Path('/tmp/qminers-r4-control-summary.json'))
    p.add_argument('--dashboard-out',type=Path,help='Export completed saved runs for the dashboard (still offline)')
    args=p.parse_args()
    analyse(args)
    if args.dashboard_out:
        export_dashboard(args.raw,args.out,args.dashboard_out)


if __name__=='__main__':main()
