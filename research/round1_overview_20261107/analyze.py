"""Reproducible TRAIN-only consumer of frozen D02 artifacts; never reads raw tape."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
START, END, BLOCK = 8661, 7_200_000_000, 2_400_000_000


def stats(values):
    a = np.asarray(values, dtype=float)
    a = a[np.isfinite(a)]
    if not len(a):
        return dict(n=0)
    return dict(n=len(a), mean=float(a.mean()), sd=float(a.std(ddof=1)) if len(a)>1 else None,
                **{k: float(v) for k, v in zip(['min','p01','p05','median','p95','p99','max'],
                    np.quantile(a, [0,.01,.05,.5,.95,.99,1]))})


def labels(grid, horizon_us):
    """Exact regular-grid targets, strictly inside the SAME predeclared 40min block."""
    t = grid.timestamp_us.to_numpy(dtype=np.int64)
    m = grid.mid.to_numpy(dtype=float)
    source = grid.source_timestamp_us.to_numpy(dtype=np.int64)
    target = t + horizon_us
    j = np.searchsorted(t, target)
    safe = np.minimum(j, len(t)-1)
    valid = (j<len(t)) & (t[safe]==target) & (t//BLOCK==target//BLOCK)
    valid &= (target<END) & (source[safe]<=target) & (source[safe]<END)
    valid &= np.isfinite(m) & np.isfinite(m[safe])
    return np.where(valid, m[safe]-m, np.nan)


def corr(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    return float(np.corrcoef(x[ok], y[ok])[0,1]) if ok.sum()>2 and np.std(x[ok]) and np.std(y[ok]) else None


def feature_arrays(g, event_timestamps):
    t=g.timestamp_us.to_numpy(dtype=np.int64)
    imbalance=((g.bid_qty-g.ask_qty)/(g.bid_qty+g.ask_qty)).to_numpy()
    imbalance=np.where(np.isfinite(g.ask-g.bid),imbalance,np.nan)
    ofi=g.ofi_cumulative.diff(10).to_numpy()
    event_counts=pd.Series(np.searchsorted(event_timestamps,t,side='right'))
    valid=((event_counts-event_counts.shift(10)).to_numpy()==g.ofi_valid_transitions.diff(10).to_numpy())
    return imbalance,np.where(valid,ofi,np.nan),valid


def validate_input(folder):
    s = json.loads((folder/'summary.json').read_text())
    if s['dataset'] != DATASET or s['interval_us'] != [START,END]:
        raise ValueError('Only the frozen Round 1 TRAIN artifacts are accepted')
    if s['receipt']['excluded_economic_rows_parsed'] or s['conservation_residual']:
        raise ValueError('Source receipt does not pass reserve/conservation guard')
    for name, entry in s['artifacts'].items():
        if Path(name).name != name:
            raise ValueError('Invalid artifact name')
        with (folder/name).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=entry['sha256']:
                raise ValueError(f'Artifact checksum mismatch: {name}')
    return s


def analyze(folder):
    source = validate_input(folder)
    g = pd.read_csv(folder/'grid_100ms.csv')
    t = g.timestamp_us.to_numpy(dtype=np.int64)
    assert len(t)==71999 and t[0]==100000 and t[-1]==END-100000
    assert np.all(np.diff(t)==100000)
    assert np.all(g.source_timestamp_us<=t) and t.max()<END
    bid, ask = g.bid.to_numpy(), g.ask.to_numpy()
    spread = ask-bid
    assert np.all(spread[np.isfinite(spread)]>0)
    second_counts, second_trade_events = np.zeros(7200,dtype=np.int64), np.zeros(7200,dtype=np.int64)
    types, side_types, sums, quality = {}, {}, {}, dict(nonpositive_insert=0, unknown_cancel=0,
        crossing_limit_inserts=0, ioc_without_fill=0, repeated_insert_ids=0)
    quantities, ages, timestamps, traded, ids = {'G':[],'F':[]}, [], [], [], set()
    exact_weight = np.zeros(5)
    previous_time = previous_state = None
    n = 0
    usecols = ['sequence','timestamp_us','operation','order_id','side','volume','price','lifespan',
        'removed_quantity','cancel_age_us','matched_quantity','match_count','ioc_discarded',
        'bid','ask','bid_total_qty','ask_total_qty','bid_public_qty','ask_public_qty']
    for e in pd.read_csv(folder/'events.csv.gz',usecols=usecols,chunksize=150000,
                         dtype={'order_id':'str','operation':'category','side':'category','lifespan':'category'}):
        ts=e.timestamp_us.to_numpy(dtype=np.int64)
        assert np.all((ts>=START)&(ts<END)) and np.all(np.diff(ts)>=0)
        assert np.array_equal(e.sequence.to_numpy(),np.arange(n+1,n+len(e)+1))
        if previous_time is not None:
            assert ts[0]>=previous_time
            dt=ts[0]-previous_time
            if np.all(np.isfinite(previous_state)):
                exact_weight += np.r_[1,previous_state]*dt
        states=np.column_stack((e.ask-e.bid,e.bid_public_qty,e.ask_public_qty,e.bid_total_qty+e.ask_total_qty))
        weights=np.diff(ts)
        valid=np.all(np.isfinite(states[:-1]),axis=1)
        exact_weight += np.sum(np.column_stack((np.ones(len(weights)),states[:-1]))[valid]*weights[valid,None],axis=0)
        previous_time,previous_state=ts[-1],states[-1]
        timestamps.append(ts)
        bins=ts//1000000
        second_counts += np.bincount(bins,minlength=7200)
        filled=e.matched_quantity.to_numpy()>0
        second_trade_events += np.bincount(bins[filled],minlength=7200)
        for op,count in e.operation.value_counts().items(): types[str(op)]=types.get(str(op),0)+int(count)
        ins=e.operation.eq('Insert')
        can=e.operation.eq('Cancel')
        for side in ['B','A']:
            for life in ['G','F']:
                key=side+life
                side_types[key]=side_types.get(key,0)+int((ins&e.side.eq(side)&e.lifespan.eq(life)).sum())
        for life in ['G','F']:
            quantities[life].append(e.loc[ins&e.lifespan.eq(life),'volume'].to_numpy())
        insert_ids=e.loc[ins,'order_id']
        new_ids=set(insert_ids)
        quality['repeated_insert_ids']+=len(insert_ids)-len(new_ids-ids)
        ids.update(new_ids)
        quality['nonpositive_insert']+=int((ins&((e.volume<=0)|(e.price<=0)|e.volume.isna()|e.price.isna())).sum())
        quality['unknown_cancel']+=int((can&(e.removed_quantity==0)).sum())
        quality['crossing_limit_inserts']+=int((ins&e.lifespan.eq('G')&filled).sum())
        quality['ioc_without_fill']+=int((ins&e.lifespan.eq('F')&~filled).sum())
        ages.append(e.loc[can&e.cancel_age_us.notna(),'cancel_age_us'].to_numpy()/1000000)
        traded.append(e.loc[filled,'matched_quantity'].to_numpy())
        for key,col,mask in [('inserted','volume',ins),('matched','matched_quantity',ins),
             ('cancelled','removed_quantity',can),('discarded','ioc_discarded',ins),('matches','match_count',ins)]:
            sums[key]=sums.get(key,0)+int(e.loc[mask,col].sum())
        n+=len(e)
    if np.all(np.isfinite(previous_state)):
        exact_weight += np.r_[1,previous_state]*(END-previous_time)
    terminal=pd.read_csv(folder/'terminal_orders.csv')
    residual=sums['inserted']-2*sums['matched']-sums['cancelled']-sums['discarded']-int(terminal.remaining_quantity.sum())
    assert residual==0 and n==source['events_checked'] and sums['matches']==source['match_records_checked']
    ts=np.concatenate(timestamps)
    dt=np.diff(ts)
    # Reject OFI windows containing omitted transitions, including sub-grid empty books.
    imbalance,ofi,valid_ofi=feature_arrays(g,ts)
    quality.update(timestamp_decreases=int((dt<0).sum()),same_timestamp_pairs=int((dt==0).sum()),
        grid_missing_mid=int(g.mid.isna().sum()),grid_rows=len(g),rows=n,volume_residual=residual,
        source_timestamp_after_grid=int((g.source_timestamp_us>t).sum()),
        ofi_1s_invalid_windows=int((~valid_ofi).sum()))
    gs=g[g.timestamp_us%1000000==0].copy()
    gs['return1']=gs.mid.diff()
    gs['log_return1']=np.log(gs.mid).diff()
    # Diffs are emitted only for finite adjacent 1s points; no missing->zero conversion.
    acf=[dict(lag_seconds=k,returns=corr(gs.return1.to_numpy()[k:],gs.return1.to_numpy()[:-k]),
             absolute_returns=corr(gs.return1.abs().to_numpy()[k:],gs.return1.abs().to_numpy()[:-k])) for k in [1,2,5,10,30,60]]
    blocks=[]
    for minutes in [10,40]:
        for i in range(120//minutes):
            lo,hi=i*minutes*60,(i+1)*minutes*60
            subset=g[(t>=lo*1000000)&(t<hi*1000000)]
            sec=gs[(gs.timestamp_us>=max(lo+1,1)*1000000)&(gs.timestamp_us<hi*1000000)]
            m=subset.mid.dropna()
            blocks.append(dict(minutes=minutes,index=i+1,start_seconds=lo,end_seconds=hi,
                events=int(second_counts[lo:hi].sum()),events_per_second=float(second_counts[lo:hi].mean()),
                trade_inserts=int(second_trade_events[lo:hi].sum()),
                mid_first=float(m.iloc[0]),mid_last=float(m.iloc[-1]),mid_min=float(m.min()),mid_max=float(m.max()),
                mid_change=float(m.iloc[-1]-m.iloc[0]),spread_grid_mean=float((subset.ask-subset.bid).mean()),
                bid_touch_mean=float(subset.bid_qty.mean()),ask_touch_mean=float(subset.ask_qty.mean()),
                depth5_mean=float((subset.bid_depth_5+subset.ask_depth_5).mean()),
                sd_return_1s=float(sec.return1.std()),rv_ticks_squared=float(np.square(sec.return1.dropna()).sum()),
                valid_1s_returns=int(sec.return1.notna().sum()),missing_mid=int(subset.mid.isna().sum())))
    signals=[]
    for name,x in [('touch_imbalance',imbalance),('ofi_1s',ofi)]:
        for horizon in [100000,1000000,5000000]:
            y=labels(g,horizon)
            for i in range(3):
                # All feature windows and targets stay inside the current descriptive train block.
                ok=(t//BLOCK==i)&(t>=i*BLOCK+1000000)&np.isfinite(x)&np.isfinite(y)
                active=ok&(x!=0)
                response=np.sign(x[active])*y[active]
                # Equal-weight 60s clusters; diagnostic CI, NOT independent-observation proof.
                cluster=pd.Series(response).groupby(t[active]//60000000).mean().to_numpy()
                mean=float(response.mean()) if len(response) else None
                se=float(cluster.std(ddof=1)/np.sqrt(len(cluster))) if len(cluster)>1 else None
                signals.append(dict(signal=name,horizon_seconds=horizon/1000000,block=i+1,n=int(active.sum()),
                    correlation=corr(x[ok],y[ok]),signed_move_ticks=mean,minute_clusters=len(cluster),
                    cluster_mean=float(cluster.mean()) if len(cluster) else None,cluster_se_ticks=se,
                    cluster_ci_low=float(cluster.mean()-1.96*se) if se is not None else None,
                    cluster_ci_high=float(cluster.mean()+1.96*se) if se is not None else None,
                    spread_mean=float(np.nanmean(spread[active])),
                    exact_nonoverlap_5s_slots=int(((t[active]%5000000)==0).sum()) if horizon==5000000 else None))
    chart=[]
    for i in range(720):
        q=g[(t>=i*10000000)&(t<(i+1)*10000000)]
        m=q.mid.dropna()
        chart.append(dict(seconds=i*10,mid=float(m.iloc[-1]) if len(m) else None,
              low=float(m.min()) if len(m) else None,high=float(m.max()) if len(m) else None,
              spread=float((q.ask-q.bid).mean()),
              depth5=float((q.bid_depth_5+q.ask_depth_5).mean())))
    result=dict(dataset=DATASET,interval_us=[START,END],source=source,quality=quality,event_types=types,
        insert_types=side_types,volume=sums,terminal_orders=len(terminal),
        terminal_remaining=int(terminal.remaining_quantity.sum()),
        timing=dict(interarrival_ms=stats(dt/1000),events_per_second=stats(second_counts),
                    trade_insert_count=stats(second_trade_events),events_per_5ms_mean=n/(END-START)*5000,
                    active_trade_seconds=int((second_trade_events>0).sum())),
        order_sizes={life:stats(np.concatenate(a)) for life,a in quantities.items()},
        cancel_age_seconds=stats(np.concatenate(ages)),filled_aggressive_size=stats(np.concatenate(traded)),
        exact_time_weighted=dict(two_sided_seconds=float(exact_weight[0]/1000000),
            spread=float(exact_weight[1]/exact_weight[0]),bid_public_depth=float(exact_weight[2]/exact_weight[0]),
            ask_public_depth=float(exact_weight[3]/exact_weight[0]),total_depth=float(exact_weight[4]/exact_weight[0])),
        book=dict(spread_100ms=stats(spread),mid_100ms=stats(g.mid),
                  bid_touch_100ms=stats(g.bid_qty),ask_touch_100ms=stats(g.ask_qty),
                  total_depth5_100ms=stats(g.bid_depth_5+g.ask_depth_5),
                  source_age_ms=stats((t-g.source_timestamp_us)/1000),
                  imbalance_100ms=stats(imbalance)),
        returns=dict(change_1s_ticks=stats(gs.return1),log_return_1s=stats(gs.log_return1),
            zero_fraction=float((gs.return1.dropna()==0).mean()),
            realized_variation=float(np.square(gs.return1.dropna()).sum()),acf=acf),
        blocks=blocks,signals=signals,chart=chart,
        scope='TRAIN descriptive/exploratory only. No validation/test, no fills or PnL of a strategy.',
        versions=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__),
        analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--artifacts',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.out.exists():
        p.error('Output already exists; choose a new path to retain evidence')
    result=analyze(a.artifacts)
    a.out.mkdir(parents=True)
    (a.out/'summary.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    pd.DataFrame(result['blocks']).to_csv(a.out/'blocks.csv',index=False)
    pd.DataFrame(result['signals']).to_csv(a.out/'signals.csv',index=False)
    print(json.dumps({k:result[k] for k in ['quality','timing','exact_time_weighted','returns']},indent=2))


if __name__=='__main__':
    main()
