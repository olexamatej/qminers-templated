"""R2 train-only market anatomy. No orders, no holdout, no parameter search."""
from array import array
from collections import Counter
import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import time

import numpy as np
import pandas as pd
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

START, END = 67, 3_600_000_000
HASH = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
EDGES = [1_350_000_041,1_800_000_032,2_250_000_024,2_700_000_016,3_150_000_008,END]
COLS = ['t','bid','ask','bq','aq','bn','an','b5','a5','b20','a20','buy','sell','ofi','ofi_valid','matches']
FEATURES = ['qi','ni','qi5','flow100','flow1s','dm100','dm1s','dm10s','vol1s','vol10s','spread','logbq','logaq']


def config():
    return SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                            position_breach_penalty_per_second=10000., order_accept_delay_ms=5)


def ofi(prev, cur):
    b0,a0,B0,A0 = prev
    b,a,B,A = cur
    if not min(b0,a0,b,a) or a<=b or a0<=b0:
        return 0,0
    return int((b>=b0)*B-(b<=b0)*B0-(a<=a0)*A+(a>=a0)*A0),1


class Observer(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows=array('q')
        self.previous=(0,0,0,0)
    def on_order_book_change(self,s,trades):
        b=s.bids[0].price if s.bids else 0
        a=s.asks[0].price if s.asks else 0
        bq=aq=bn=an=b5=a5=b20=a20=0
        for o in s.bids:
            b20+=o.quantity
            if b-o.price<5: b5+=o.quantity
            if o.price==b: bq+=o.quantity; bn+=1
        for o in s.asks:
            a20+=o.quantity
            if o.price-a<5: a5+=o.quantity
            if o.price==a: aq+=o.quantity; an+=1
        buy=sell=0
        for trade in trades:
            if trade.book_side=='ask': buy+=trade.quantity
            else: sell+=trade.quantity
        cur=(b,a,bq,aq)
        value,valid=ofi(self.previous,cur)
        self.previous=cur
        self.rows.extend((s.timestamp_us,b,a,bq,aq,bn,an,b5,a5,b20,a20,buy,sell,value,valid,len(trades)))
    def on_private_order_update(self,e): pass


def digest(path):
    with Path(path).open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()


def asof(t,query):
    return np.searchsorted(t,query,side='right')-1


def stats(x,weights=None):
    x=np.asarray(x,dtype=float)
    valid=np.isfinite(x)
    if weights is not None: valid &= np.asarray(weights)>0
    x=x[valid]
    if not len(x): return {'n':0}
    if weights is None:
        mean=float(x.mean()); q=np.quantile(x,[0,.01,.1,.5,.9,.99,1])
    else:
        w=np.asarray(weights)[valid]; order=np.argsort(x); xx=x[order]; cw=np.cumsum(w[order])/w.sum()
        q=xx[np.minimum(np.searchsorted(cw,[0,.01,.1,.5,.9,.99,1]),len(xx)-1)]
        mean=float(np.average(x,weights=w))
    return dict(n=len(x),mean=mean,**dict(zip(['min','p01','p10','median','p90','p99','max'],map(float,q))))


def correlation(x,y):
    return float(np.corrcoef(x,y)[0,1]) if len(x)>2 and np.std(x)>0 and np.std(y)>0 else None


def cluster(x,t):
    frame=pd.DataFrame({'x':x,'minute':np.asarray(t)//60_000_000}).groupby('minute').x.mean()
    if len(frame)<2: return dict(clusters=len(frame))
    mean=float(frame.mean()); se=float(frame.std(ddof=1)/np.sqrt(len(frame)))
    return dict(clusters=len(frame),equal_minute_mean=mean,se=se,low=mean-1.96*se,high=mean+1.96*se)


def target(t,mid,query,horizon,latency=5000):
    landing=query+latency; end=landing+horizon
    j0=asof(t,landing); j1=asof(t,end)
    valid=(j0>=0)&(j1>=0)&(end<=t[-1])
    y=mid[np.maximum(j1,0)]-mid[np.maximum(j0,0)]
    valid &= np.isfinite(y)
    return y,valid,j0,j1


def raw_stats(path,d):
    counts=Counter(); sizes={'G':[],'F':[]}; ages=[]; inserted={}; previous=-1
    timing=[]; buy=sell=0; reused=0; age_unresolved=0
    rows=0; landing=Counter(); volume=Counter()
    for e in ExchangeSimulator.iter_backtest(path,end_us=END):
        assert START<=e.timestamp_us<END and e.timestamp_us>=previous
        assert e.timestamp_us==d[rows,0]
        if previous>=0: timing.append(e.timestamp_us-previous)
        previous=e.timestamp_us
        op=e.operation.value; counts[op]+=1
        if op=='Insert':
            side=e.side.value; life='F' if e.order_type.value=='ioc' else 'G'
            counts[side+life]+=1; sizes[life].append(e.volume); volume['insert_'+life]+=e.volume
            reused+=int(e.order_id in inserted)
            inserted[e.order_id]=e.timestamp_us
            matched=int(d[rows,11]+d[rows,12]); volume['matched_'+life]+=matched
            landing[life+'_filled_insert']+=int(matched>0)
            landing[life+'_unfilled_insert']+=int(matched==0)
        else:
            born=inserted.get(e.order_id)
            if born is not None: ages.append((e.timestamp_us-born)/1e6)
            else: age_unresolved+=1
        rows+=1
    assert rows==len(d)
    return dict(counts=dict(counts),volume=dict(volume),insert_match_counts=dict(landing),order_sizes={k:stats(v) for k,v in sizes.items()},
                cancel_request_age_seconds=stats(ages),cancel_age_unresolved=age_unresolved,reused_ids=reused,
                interarrival_ms=stats(np.array(timing)/1000),same_time_pairs=int((np.array(timing)==0).sum()),rows=rows,
                caveat='Cancel age is request age since latest insert, not proof the order was still resting; order lifetime is censored by fills.')


def analyze(d,out):
    t=d[:,0]; bid=d[:,1].astype(float); ask=d[:,2].astype(float)
    valid=(bid>0)&(ask>bid); mid=np.where(valid,(bid+ask)/2,np.nan)
    spread=np.where(valid,ask-bid,np.nan)
    weights=np.diff(np.r_[t,END])
    assert np.all(np.diff(t)>=0) and t.min()>=START and t.max()<END
    event_buy=d[:,11]; event_sell=d[:,12]
    flow=np.cumsum(event_buy-event_sell); traded=np.cumsum(event_buy+event_sell)
    last_valid=np.maximum.accumulate(np.where(valid,np.arange(len(t)),0))
    observed_mid=mid[last_valid]
    # Last known two-sided midpoint is a causal feature during one-sided episodes.
    # Reappearance jumps enter variation; label endpoints still require actual two-sided quotes.
    observed_mid=np.where(np.isfinite(observed_mid),observed_mid,0.)
    absdm=np.r_[0.,np.abs(np.diff(observed_mid))]
    absdm[last_valid==0]=0
    cv=np.cumsum(absdm)
    cof=np.cumsum(d[:,13]); cofv=np.cumsum(d[:,14])
    grid=np.arange(60_000_000,END,20_000,dtype=np.int64)
    ix=asof(t,grid); good=valid[ix]
    x=np.zeros((len(grid),len(FEATURES)))
    def lag(w): return np.maximum(asof(t,grid-w),0)
    with np.errstate(divide='ignore',invalid='ignore'):
        x[:,0]=(d[ix,3]-d[ix,4])/(d[ix,3]+d[ix,4])
        x[:,1]=(d[ix,5]-d[ix,6])/(d[ix,5]+d[ix,6])
        x[:,2]=(d[ix,7]-d[ix,8])/(d[ix,7]+d[ix,8])
    x[:,3]=np.tanh((flow[ix]-flow[lag(100_000)])/300.)
    x[:,4]=np.tanh((flow[ix]-flow[lag(1_000_000)])/1000.)
    x[:,5]=observed_mid[ix]-observed_mid[lag(100_000)]
    x[:,6]=observed_mid[ix]-observed_mid[lag(1_000_000)]
    x[:,7]=observed_mid[ix]-observed_mid[lag(10_000_000)]
    x[:,8]=cv[ix]-cv[lag(1_000_000)]
    x[:,9]=cv[ix]-cv[lag(10_000_000)]
    x[:,10]=spread[ix]
    x[:,11]=np.log1p(d[ix,3]); x[:,12]=np.log1p(d[ix,4])
    good &= np.isfinite(x).all(axis=1)
    causal_ofi=cof[ix]-cof[lag(1_000_000)]
    ofi_ok=(cofv[ix]-cofv[lag(1_000_000)])==(ix-lag(1_000_000))
    eventcount=np.searchsorted(t,grid+5000,side='right')-np.searchsorted(t,grid,side='right')
    jland=asof(t,grid+5000)
    latency_valid=good&(grid+5000<=t[-1])&valid[jland]
    summaries=dict(rows=len(d),first_us=int(t[0]),last_us=int(t[-1]),missing_sides_events=int((~valid).sum()),
        two_sided_seconds=float(weights[valid].sum()/1e6),event_weighted_spread=stats(spread),
        time_weighted_spread=stats(spread,weights),time_weighted_touch_bid=stats(d[:,3],weights),
        time_weighted_touch_ask=stats(d[:,4],weights),time_weighted_depth5_total=stats(d[:,7]+d[:,8],weights),
        time_weighted_depth20_total=stats(d[:,9]+d[:,10],weights),
        time_weighted_spread1_fraction=float(weights[valid&(spread==1)].sum()/weights[valid].sum()),
        native_trade_matches=int(d[:,15].sum()),traded_lots=int((event_buy+event_sell).sum()),
        aggressive_buy_lots=int(event_buy.sum()),aggressive_sell_lots=int(event_sell.sum()),
        grid_source_age_ms=stats((grid-t[ix])/1000),grid_valid_fraction=float(good.mean()),
        lag_midpoint_fallback_fraction={str(w):float(np.mean(~valid[lag(w)])) for w in (100_000,1_000_000,10_000_000)},
        latency5ms_event_count=stats(eventcount[latency_valid]),
        latency5ms_mid_change=stats(mid[jland[latency_valid]]-mid[ix[latency_valid]]),
        latency5ms_mid_changed_fraction=float(np.mean(mid[jland[latency_valid]]!=mid[ix[latency_valid]])),
        latency5ms_bid_changed_fraction=float(np.mean(bid[jland[latency_valid]]!=bid[ix[latency_valid]])),
        latency5ms_ask_changed_fraction=float(np.mean(ask[jland[latency_valid]]!=ask[ix[latency_valid]])))
    # Fixed 5min blocks describe market path, never select model settings.
    blocks=[]
    for lo in range(0,3600,300):
        mask=(grid>=lo*1_000_000)&(grid<(lo+300)*1_000_000)&good
        ev=(t>=lo*1_000_000)&(t<(lo+300)*1_000_000)
        blockmid=mid[ix[mask]]
        sec=np.arange(max(lo,60)*1_000_000,(lo+300)*1_000_000,1_000_000,dtype=np.int64)
        secmid=mid[np.maximum(asof(t,sec),0)]
        blocks.append(dict(start_s=lo,end_s=lo+300,events=int(ev.sum()),events_per_second=float(ev.sum()/300),
            traded_lots=int((event_buy[ev]+event_sell[ev]).sum()),mid_first=float(mid[ev&valid][0]),mid_last=float(mid[ev&valid][-1]),
            mid_low=float(np.nanmin(mid[ev])),mid_high=float(np.nanmax(mid[ev])),
            spread=float(np.average(spread[ev&valid],weights=np.minimum(t[ev&valid]+weights[ev&valid],(lo+300)*1_000_000)-t[ev&valid])),
            return_1s_sd=float(np.nanstd(np.diff(secmid))),
            mean_trailing_vol10s=float(np.mean(x[mask,9])),sample_start_s=max(lo,60)))
    fold_descriptions=[]; signals=[]; models=[]; coefficients=[]
    # Standalone signals are associations; no magnitude/threshold fitted.
    signal_values={name:x[:,k] for k,name in enumerate(FEATURES[:8])}
    signal_values['ofi1s']=np.where(ofi_ok,causal_ofi,np.nan)
    model_sets={'book':[0,1,2], 'flow_momentum':[3,4,5,6,7], 'combined':list(range(len(FEATURES)))}
    for fold,(lo,hi) in enumerate(zip(EDGES[:-1],EDGES[1:]),1):
        interval=(grid>=lo)&(grid<hi)&good
        ev=(t>=lo)&(t<hi)&valid
        fold_descriptions.append(dict(fold=fold,start_us=lo,end_us=hi,grid_points=int(interval.sum()),
            mid_change=float(mid[ev][-1]-mid[ev][0]),spread=float(np.average(spread[ev],weights=np.minimum(t[ev]+weights[ev],hi)-t[ev])),
            vol10s_mean=float(x[interval,9].mean()),traded_lots=int((event_buy[ev]+event_sell[ev]).sum())))
        for horizon in (0,20_000,100_000,1_000_000,5_000_000):
            # horizon=0 measures only the compulsory 5ms delay.
            if horizon==0: y,ok,j0,j1=target(t,mid,grid,5000,latency=0)
            else: y,ok,j0,j1=target(t,mid,grid,horizon)
            mask=interval&ok&(grid+max(horizon+5000,5000)<hi)
            # Training labels end strictly before scored interval; fixed 60s feature history.
            train=good&ok&(grid-60_000_000>=START)&(grid+max(horizon+5000,5000)<lo)
            for name,values in signal_values.items():
                active=mask&np.isfinite(values)&(values!=0)
                response=np.sign(values[active])*y[active]
                signals.append(dict(fold=fold,signal=name,horizon_ms=horizon/1000,n=int(active.sum()),
                    correlation=correlation(values[active],y[active]),signed_move=float(response.mean()) if len(response) else None,
                    uncertainty=cluster(response,grid[active])))
            if horizon==0: continue
            for name,columns in model_sets.items():
                tx=x[train][:,columns]; yy=y[train]; xx=x[mask][:,columns]
                mean=tx.mean(axis=0); scale=tx.std(axis=0); scale=np.where(scale>1e-12,scale,1)
                design=np.column_stack((np.ones(len(tx)),(tx-mean)/scale))
                beta=np.linalg.lstsq(design,yy,rcond=None)[0]
                pred=np.column_stack((np.ones(len(xx)),(xx-mean)/scale))@beta
                truth=y[mask]; signs=np.sign(pred); realized=signs*truth
                mse0=float(np.mean(truth**2)); mse=float(np.mean((truth-pred)**2))
                landinghalf=(ask[j0[mask]]-bid[j0[mask]])/2
                # Displayed one-lot touch-to-touch proxy, no fill or depth guarantee.
                touch_roundtrip=realized-landinghalf-(ask[j1[mask]]-bid[j1[mask]])/2
                row=dict(fold=fold,model=name,horizon_ms=horizon/1000,train_n=int(train.sum()),n=int(mask.sum()),
                    correlation=correlation(pred,truth),mse_vs_zero_improvement=1-mse/mse0 if mse0 else None,
                    calibration_slope=float(np.cov(pred,truth,ddof=0)[0,1]/np.var(pred)) if np.var(pred)>0 else None,
                    pred_sd=float(pred.std()),target_sd=float(truth.std()),signed_move=float(realized.mean()),
                    entry_to_mid_proxy=float(np.mean(realized-landinghalf)),
                    touch_roundtrip_proxy=float(touch_roundtrip.mean()),uncertainty=cluster(realized,grid[mask]))
                models.append(row)
                coefficients.append(dict(fold=fold,model=name,horizon_ms=horizon/1000,features=[FEATURES[k] for k in columns],
                    mean=mean.tolist(),scale=scale.tolist(),beta=beta.tolist(),last_train_label_us=int((grid[train]+horizon+5000).max()),
                    first_score_us=int(grid[mask].min()),last_score_label_us=int((grid[mask]+horizon+5000).max())))
    # Fixed microstructure conditions; no fitted threshold or optimization.
    conditional=[]
    for horizon in (20_000,100_000,1_000_000,5_000_000):
        y,ok,j0,j1=target(t,mid,grid,horizon)
        for fold,(lo,hi) in enumerate(zip(EDGES[:-1],EDGES[1:]),1):
            mask=good&ok&(grid>=lo)&(grid+horizon+5000<hi)
            for name,condition in {'spread1':x[:,10]==1,'spread2plus':x[:,10]>=2,
                'count_qty_agree':x[:,0]*x[:,1]>0,'count_qty_disagree':x[:,0]*x[:,1]<0,
                'qi_extreme_abs_ge_0.8':abs(x[:,0])>=.8}.items():
                m=mask&condition&(x[:,0]!=0)
                response=np.sign(x[m,0])*y[m]
                conditional.append(dict(fold=fold,horizon_ms=horizon/1000,condition=name,n=int(m.sum()),
                    signed_qi_move=float(response.mean()) if len(response) else None,
                    entry_to_mid_proxy=float(np.mean(response-(ask[j0[m]]-bid[j0[m]])/2)) if len(response) else None,
                    uncertainty=cluster(response,grid[m])))
    pd.DataFrame(blocks).to_csv(out/'blocks.csv',index=False)
    pd.DataFrame(fold_descriptions).to_csv(out/'folds.csv',index=False)
    pd.DataFrame(signals).to_json(out/'signals.json',orient='records',indent=2)
    pd.DataFrame(models).to_json(out/'models.json',orient='records',indent=2)
    pd.DataFrame(conditional).to_json(out/'conditional.json',orient='records',indent=2)
    (out/'coefficients.json').write_text(json.dumps(coefficients,indent=2))
    return summaries


def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    args=p.parse_args(); args.out.mkdir(parents=True,exist_ok=False)
    begun=time.time()
    assert digest(args.data)==HASH, 'Wrong R2 input'
    assert ExchangeSimulator.__module__=='simulator._engine_native'
    observer=Observer();sim=ExchangeSimulator(observer,config());result=sim.run(args.data,start_us=START,end_us=END)
    d=np.frombuffer(observer.rows,dtype=np.int64).reshape(-1,len(COLS))
    assert result.traded_volume==0 and result.pnl==0
    np.save(args.out/'market.npy',d)
    print('Native extraction complete',len(d),flush=True)
    summary=analyze(d,args.out); summary['raw']=raw_stats(args.data,d)
    summary['receipt']=dict(dataset_sha256=HASH,data_path=str(args.data),window_us=[START,END],backend=ExchangeSimulator.__module__,
        columns=COLS,source_sha256=digest(__file__),python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,
        elapsed_s=time.time()-begun,market_sha256=digest(args.out/'market.npy'),scope='train-only exploratory; no strategy PnL claim',
        grid_us=20_000,feature_warmup_us=60_000_000,fold_edges_us=EDGES,config=config().model_dump(mode='json'))
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
