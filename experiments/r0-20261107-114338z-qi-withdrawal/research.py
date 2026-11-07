"""Local causal diagnostic/CLI runner. Never imported by the standalone strategy."""
from pathlib import Path
import argparse
import bisect
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone

import numpy as np
from simulator.main import load_strategy_from_file
from simulator.models import Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SETTINGS = dict(public_depth=20, order_accept_delay_ms=5, max_position=100,
                max_potential_position=1000, position_breach_penalty_per_second=10000)
HORIZONS = (50000, 250000, 1000000)

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576), b''): h.update(block)
    return h.hexdigest()

def dump(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n')

def market(snapshot):
    sides=[]
    for orders in (snapshot.bids,snapshot.asks):
        p=None; q=0
        for o in orders:
            if o.owner != 'market': continue
            if p is None: p=o.price
            if o.price != p: break
            q += o.quantity
        sides.append((p,q))
    (b,B),(a,A)=sides
    if b is None or a is None or a<=b or B+A<=0: return None
    return (b,a,(b+a)/2,(B-A)/(B+A),a-b)

def prefix(plan,window):
    assert window != 'final', 'Reserved final forbidden'
    w=plan['windows'][window]
    target=ROOT/'logs'/'qi-prefixes'/f"{plan['data']['csv_sha256'][:16]}-{window}-{w['end_us']}.csv"
    target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():
        with Path(plan['data']['path']).open() as f,target.open('x') as out:
            out.write(next(f))
            for row in f:
                if round(float(row.split(',',1)[0])*1000000)>w['end_us']: break
                out.write(row)
    return target

def summarize_series(t,mid,qi,spread,start,end):
    t=np.asarray(t,dtype=np.int64); mid=np.asarray(mid); qi=np.asarray(qi); spread=np.asarray(spread)
    out=[]
    for h in HORIZONS:
        use=(t>=start)&(t+5000+h<=end)&np.isfinite(qi)
        ix=np.flatnonzero(use)
        j=np.searchsorted(t,t[ix]+5000,side='right')-1
        k=np.searchsorted(t,t[ix]+5000+h,side='right')-1
        valid=np.isfinite(mid[j])&np.isfinite(mid[k])
        ix=ix[valid]; j=j[valid];k=k[valid]
        y=mid[k]-mid[j]; x=qi[ix]
        groups=[]
        for sp in ('all','one','multi'):
            for sign in ('all','positive','negative','zero'):
                mask=np.ones(len(ix),dtype=bool)
                if sp=='one':mask &= spread[ix]==1
                if sp=='multi':mask &= spread[ix]>1
                if sign=='positive':mask &= x>0
                if sign=='negative':mask &= x<0
                if sign=='zero':mask &= x==0
                if mask.any():
                    xx=x[mask];yy=y[mask]
                    groups.append(dict(spread=sp,sign=sign,n=int(mask.sum()),mean_return=float(yy.mean()),
                                       mean_signed_return=float((np.sign(xx)*yy).mean()),direction_accuracy=float((np.sign(xx[yy!=0])==np.sign(yy[yy!=0])).mean()) if np.any(yy!=0) else None,zero_naive_mse=float((yy*yy).mean()),
                                       correlation=float(np.corrcoef(xx,yy)[0,1]) if xx.std()>0 and yy.std()>0 else None))
        buckets=[]
        for lo,hi in zip((-1.000001,-.6,-.2,.2,.6),(-.6,-.2,.2,.6,1.000001)):
            m=(x>=lo)&(x<hi)
            buckets.append(dict(low=lo,high=hi,n=int(m.sum()),mean_return=float(y[m].mean()) if m.any() else None))
        out.append(dict(horizon_us=h,groups=groups,buckets=buckets,
                        max_reference_age_us=int(np.max(t[ix]+5000-t[j])) if len(ix) else None))
    return out

def observer(snapshot_path,tape,start,end,expected=None,fit=False):
    s=load_strategy_from_file(snapshot_path)
    engine=ExchangeSimulator(s,SimulationConfig(**SETTINGS))
    original=s.on_order_book_change; private=s.on_private_order_update
    ts=[]; mids=[]; qis=[]; spreads=[]; fills=[]; statuses=Counter(); roles=Counter(); operations=Counter()
    coverage=[0,0];last_t=None;last_quotes=[False,False]; last_valid=False
    inv_times=Counter();inv_last=0;accepted_at={};waits=[];eof={}
    activate=engine._activate_pending_orders_up_to
    def drain_hook(target):
        if target is None:
            eof.update(before_pnl=engine._mark_to_market_pnl(),before_inventory=engine._inventory,before_cash=engine._cash,before_internal_us=engine.current_ts_us)
        return activate(target)
    engine._activate_pending_orders_up_to=drain_hook
    send=s.send_order;cancel=s.cancel_order
    def send_hook(req): operations['send']+=1;return send(req)
    def cancel_hook(oid):operations['cancel']+=1;return cancel(oid)
    s.send_order=send_hook;s.cancel_order=cancel_hook
    def pub(snap,trades):
        nonlocal last_t,last_quotes,last_valid
        t=snap.timestamp_us
        if last_t is not None:
            dt=max(0,t-max(start,last_t))
            for j in (0,1):coverage[j]+=dt*last_quotes[j]
        feature=market(snap)
        ts.append(t);mids.append(feature[2] if feature else float('nan'));qis.append(feature[3] if feature else float('nan'));spreads.append(feature[4] if feature else 0)
        for tr in trades:
            if tr.maker_owner=='user': roles['maker_volume']+=tr.quantity;roles['maker_matches']+=1
            elif tr.taker_owner=='user':roles['taker_volume']+=tr.quantity;roles['taker_matches']+=1
        original(snap,trades)
        if hasattr(s,'inventory'):
            assert s.inventory==engine._inventory and s.cash==engine._cash,'ledger mismatch'
        orders=s.orders if hasattr(s,'orders') else s.active_orders if hasattr(s,'active_orders') else {}
        if hasattr(s,'reserved'):
            assert s.inventory+s.reserved(Side.BUY)<=90 and s.inventory-s.reserved(Side.SELL)>=-90, 'risk reservation breach'
        last_quotes=[any(r['side']==side and r.get('accepted',False) for r in orders.values()) for side in (Side.BUY,Side.SELL)]
        last_t=t
    def priv(e):
        nonlocal inv_last
        inv_times[abs(s.inventory)]+=max(0,e.timestamp_us-max(start,inv_last))
        inv_last=e.timestamp_us
        if e.status.value=='accepted':accepted_at[e.order_id]=e.timestamp_us
        statuses[e.status.value]+=1
        orders=s.orders if hasattr(s,'orders') else s.active_orders if hasattr(s,'active_orders') else {}
        r=orders.get(e.order_id)
        if e.filled_quantity and r:
            fills.append((e.timestamp_us,1 if r['side']==Side.BUY else -1,e.fill_price,e.filled_quantity))
            if e.order_id in accepted_at:waits.append(e.timestamp_us-accepted_at[e.order_id])
        private(e)
    s.on_order_book_change=pub;s.on_private_order_update=priv
    begin=time.monotonic();result=engine.run(tape).model_dump(mode='json')
    if expected is not None: assert result==expected, 'Observer differs from original CLI result'
    assert s.inventory==engine._inventory and s.cash==engine._cash, 'final ledger mismatch'
    for tr in engine._trades:
        if tr.maker_owner=='user': roles['maker_volume']+=tr.quantity;roles['maker_matches']+=1
        elif tr.taker_owner=='user':roles['taker_volume']+=tr.quantity;roles['taker_matches']+=1
    inv_times[abs(s.inventory)]+=max(0,engine.current_ts_us-max(start,inv_last))
    total_inv_time=sum(inv_times.values());cumulative=0;q95=0
    for level,duration in sorted(inv_times.items()):
        cumulative+=duration
        if cumulative>=.95*total_inv_time:q95=level;break
    curve=engine.pnl_curve(result['pnl']);peak=0.;drawdown=0.
    for _,pv in curve:peak=max(peak,pv);drawdown=max(drawdown,peak-pv)
    eof['after_pnl']=result['pnl'];eof['delta_pnl']=result['pnl']-eof.get('before_pnl',0)
    t=np.array(ts,dtype=np.int64);m=np.array(mids);q=np.array(qis)
    # Duplicate timestamps represent sequential rows; side=right gets final public state at requested time.
    markouts=[]
    for h in HORIZONS:
        values=[];weights=[];ages=[];by_side={1:[],-1:[]}
        for ft,sgn,p,qty in fills:
            if ft+h>end:continue
            j=np.searchsorted(t,ft+h,side='right')-1
            if j<0 or not np.isfinite(m[j]):continue
            values.append(sgn*(m[j]-p));weights.append(qty);ages.append(int(ft+h-t[j]));by_side[sgn].append(sgn*(m[j]-p))
        markouts.append(dict(horizon_us=h,covered_matches=len(values),total_matches=len(fills),
                            mean_ticks=float(np.average(values,weights=weights)) if values else None,
                            max_reference_age_us=max(ages,default=None),by_side={str(k):dict(n=len(v),mean_ticks=float(np.mean(v)) if v else None) for k,v in by_side.items()}))
    out=dict(result=result,cli_parity=expected is not None,private_ledger_checked=True,runtime_s=time.monotonic()-begin,
             lifecycle=dict(statuses),user_operations=dict(operations),roles=dict(roles),
             fill_wait_from_acceptance_us=dict(n=len(waits),mean=float(np.mean(waits)) if waits else None,median=float(np.median(waits)) if waits else None),
             inventory=dict(time_weighted_abs=sum(k*v for k,v in inv_times.items())/max(1,total_inv_time),q95=q95,max_abs=max(inv_times,default=0),time_outside_100_us=sum(v for k,v in inv_times.items() if k>100)),
             sampled_max_drawdown=drawdown,drawdown_sampling='engine1s plus EOF endpoint',eof=eof,
             quoting_time_fraction=[x/max(1,end-start) for x in coverage],quoting_definition='accepted order by side, pending cancel remains exposed; callback-time approximation',
             markouts=markouts,signal=summarize_series(ts,mids,qis,spreads,start,end),
             final_internal_us=engine.current_ts_us,eof_fills=sum(ft>end for ft,_,_,_ in fills),
             midpoint_reference='last public market-only state at or before target; unknown/empty censored, not executable sweep')
    if fit:
        q=q[(t>=start)&(t<=end)&np.isfinite(q)]
        pooled=np.concatenate((q,-q))
        out['thresholds']=[dict(off=float(np.quantile(pooled,a)),add=float(np.quantile(pooled,b)),quantiles=[a,b]) for a,b in ((.2,.4),(.3,.5),(.4,.6))]
    return out

def run(window,source,runid,baseline=None,diagnose=True,plan_path=None,fit=False):
    plan=json.loads(Path(plan_path or HERE/'split-plan.json').read_text());w=plan['windows'][window]
    if w['reserved']:raise ValueError('Final reserved')
    assert sha(plan['data']['path'])==plan['data']['csv_sha256']
    run_dir=HERE/'runs'/runid;run_dir.mkdir(parents=True,exist_ok=False)
    text=Path(source).read_text().replace('ACTIVE_START_US = 0',f"ACTIVE_START_US = {w['start_us']}")
    (run_dir/'strategy.py').write_text(text)
    tape=prefix(plan,window);logs=ROOT/'logs'/f'qi-{runid}'
    cmd=[sys.executable,'-m','simulator.main','--strategy',str(run_dir/'strategy.py'),'--backtest',str(tape),'--log-dir',str(logs),'--public-depth','20','--no-logs']
    (run_dir/'command.txt').write_text(' '.join(cmd)+'\n')
    provenance=dict(utc=datetime.now(timezone.utc).isoformat(),window=window,bounds=w,plan=plan,source_sha256=sha(source),snapshot_sha256=sha(run_dir/'strategy.py'),
                    data_sha256=sha(tape),data_path=str(tape),settings=SETTINGS,baseline=baseline,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                    lock_sha256=sha(ROOT/'uv.lock'),python=sys.version,endpoint=plan['endpoint'])
    dump(run_dir/'provenance.json',provenance);(run_dir/'provenance.md').write_text('Exact identities, settings and boundaries in provenance.json. CLI snapshot is strategy.py.\n')
    begin=time.monotonic();status=dict(exit_code=None,timed_out=False)
    try:
        with (run_dir/'stdout.txt').open('w') as out,(run_dir/'stderr.txt').open('w') as err:
            p=subprocess.run(cmd,cwd=ROOT,env=dict(os.environ,PYTHONPATH=str(ROOT)),stdout=out,stderr=err,timeout=900)
        status['exit_code']=p.returncode
    except subprocess.TimeoutExpired:
        status['timed_out']=True
    except OSError as exc:
        (run_dir/'stderr.txt').write_text(repr(exc))
    finally:
        status['elapsed_s']=time.monotonic()-begin
        dump(run_dir/'status.json',status);(run_dir/'exit-code.txt').write_text(str(status['exit_code'])+'\n')
    if status['exit_code']==0:
        for name in ('result.json','metadata.json','pnl.csv'):shutil.copyfile(logs/name,run_dir/name)
        if diagnose:
            diagnostic=observer(run_dir/'strategy.py',tape,w['start_us'],w['end_us'],json.loads((run_dir/'result.json').read_text()),fit=fit or runid=='train-fit')
            dump(run_dir/'diagnostics.json',diagnostic)
    return run_dir

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('window',choices=['train','validation1','validation2']);p.add_argument('source');p.add_argument('runid');p.add_argument('--baseline');p.add_argument('--plan',type=Path);p.add_argument('--fit',action='store_true');args=p.parse_args()
    print(run(args.window,args.source,args.runid,args.baseline,plan_path=args.plan,fit=args.fit))
