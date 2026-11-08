"""Bounded-memory recheck of a replacement tape against the real matching engine."""
from __future__ import annotations
import argparse
import csv
import gzip
import hashlib
import importlib.util
import json
import math
import shutil
import subprocess
import sys
import tempfile
from bisect import bisect_left, insort
from collections import Counter, OrderedDict
from pathlib import Path

import numpy as np
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('prior_audit',ROOT/'research/sample_audit_20261107/analyze.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
from simulator.models import MarketOperation,OrderType,Side
from simulator.simulator import ExchangeSimulator
from simulator.strategy import BaseStrategy


def file_sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def safe_corr(x,y):
    mask=np.isfinite(x)&np.isfinite(y);a=np.asarray(x)[mask];b=np.asarray(y)[mask]
    return float(np.corrcoef(a,b)[0,1]) if len(a)>1 and np.std(a)>0 and np.std(b)>0 else None


def unique_aggressive_events(trades):
    # Input is ordered; each timestamp is one market insert in this tape.
    return trades[np.r_[True,np.diff(trades[:,0])!=0]]


def counter_stats(counter):
    if not counter:return {'n':0}
    return prior.stats(np.repeat(np.array(list(counter),dtype=float),list(counter.values())))


class Reference:
    """Separate FIFO implementation: ordered ID queues and explicit level totals."""
    def __init__(self):
        self.orders={};self.seen=set();self.levels={'B':{},'A':{}};self.prices={'B':[],'A':[]}
        self.volume={'B':0,'A':0};self.count={'B':0,'A':0}
        self.inserted=self.executed=self.cancelled=self.discarded=0
        self.checks=Counter(dict(unknown_cancel=0,reused_insert_id=0,crossing_G=0,filled_F=0,unfilled_F=0))
        self.types=Counter();self.sizes={s+'_'+k:Counter() for s in ['B','A'] for k in ['G','F']}
        self.lifetimes=Counter();self.trades=[]

    def remove(self,oid):
        order=self.orders.pop(oid,None)
        if order is None:return None
        side,price,q,created=order
        queue,total=self.levels[side][price]
        del queue[oid];total-=q;self.volume[side]-=q;self.count[side]-=1
        if not queue:
            del self.levels[side][price];self.prices[side].remove(price)
        else:self.levels[side][price][1]=total
        return order

    def apply(self,e):
        t=e.timestamp_us;oid=e.order_id;out=[]
        if e.operation==MarketOperation.CANCEL:
            self.types['Cancel']+=1
            o=self.remove(oid)
            if o is None:self.checks['unknown_cancel']+=1
            else:self.cancelled+=o[2];self.lifetimes[t-o[3]]+=1
            return out
        side=e.side.value;price=e.price;q=e.volume;original=q;life='F' if e.order_type==OrderType.IOC else 'G'
        if oid in self.orders:raise ValueError('Duplicate live ID')
        self.checks['reused_insert_id']+=oid in self.seen;self.seen.add(oid)
        self.types[f'Insert_{side}_{life}']+=1;self.sizes[side+'_'+life][q]+=1
        self.inserted+=q;opposite='A' if side=='B' else 'B'
        while q and self.prices[opposite]:
            best=self.prices[opposite][0 if side=='B' else -1]
            if (price<best if side=='B' else price>best):break
            queue,total=self.levels[opposite][best];maker_id=next(iter(queue));maker=self.orders[maker_id]
            amount=min(q,maker[2]);q-=amount;maker[2]-=amount
            self.levels[opposite][best][1]-=amount;self.volume[opposite]-=amount;self.executed+=amount
            trade=(t,best,amount,oid,maker_id,1 if side=='B' else -1);out.append(trade);self.trades.append(trade)
            if not maker[2]:self.remove(maker_id)
        if life=='F':self.discarded+=q;self.checks['filled_F' if q<original else 'unfilled_F']+=1
        else:
            self.checks['crossing_G']+=q<original
            if q:
                if price not in self.levels[side]:self.levels[side][price]=[OrderedDict(),0];insort(self.prices[side],price)
                self.orders[oid]=[side,price,q,t];self.levels[side][price][0][oid]=None
                self.levels[side][price][1]+=q;self.volume[side]+=q;self.count[side]+=1
        return out

    def quote(self):
        b=self.prices['B'][-1] if self.prices['B'] else math.nan
        a=self.prices['A'][0] if self.prices['A'] else math.nan
        return b,a,self.levels['B'][b][1] if np.isfinite(b) else 0,self.levels['A'][a][1] if np.isfinite(a) else 0

    def views(self,side,depth=20):
        prices=self.prices[side];ordered=reversed(prices) if side=='B' else iter(prices)
        best=None;out=[]
        for p in ordered:
            if best is None:best=p
            if abs(best-p)>=depth:break
            out.extend((oid,p,self.orders[oid][2]) for oid in self.levels[side][p][0])
        return out

    def visible_volume(self,side):
        prices=self.prices[side]
        if not prices:return 0
        if side=='B':visible=prices[bisect_left(prices,prices[-1]-19):]
        else:visible=prices[:bisect_left(prices,prices[0]+20)]
        return sum(self.levels[side][p][1] for p in visible)


class AuditFeed(BaseStrategy):
    def __init__(self,ref,meta):
        super().__init__();self.ref=ref;self.meta=meta;self.i=0;self.compared=0
        n=meta['rows'];self.times=np.empty(n,dtype=np.int64);self.mids=np.empty(n)
        self.grid=[];self.next_grid=meta['first_us']+500000;self.last_t=None;self.last_state=None
        self.flow=0;self.previous=None;self.cumulative_ofi=0;self.valid_ofi=0
        self.spreads=Counter();self.interarrival=Counter();self.persec=Counter()
        self.missing=0;self.missing_us=0;self.valid_us=0;self.weighted=np.zeros(7)
        self.max_orders=0;self.max_levels=0;self.noncrossed_fail=0;self.trade_matches=0

    def on_order_book_change(self,snapshot,trades):
        t=snapshot.timestamp_us
        if self.last_t is not None:
            delta=t-self.last_t;self.interarrival[delta]+=1
            while self.next_grid<t:
                self.grid.append([self.next_grid,*self.last_state]);self.next_grid+=1000000
            if np.isfinite(self.last_state[0]+self.last_state[1]):
                self.valid_us+=delta;self.weighted+=delta*np.array(self.last_state[4:11])
            else:self.missing_us+=delta
        quote=self.ref.quote();b,a,B,A=quote;valid=np.isfinite(b+a)
        if self.previous is not None:
            self.valid_ofi+=int(valid and np.isfinite(self.previous[0]+self.previous[1]))
            self.cumulative_ofi+=prior.ofi(self.previous,quote)
        self.previous=quote;self.flow+=sum((1 if tr.book_side=='ask' else -1)*tr.quantity for tr in trades)
        # State: BBO, total sizes, spread, order counts, visible sizes, cumulative flow/OFI.
        state=[b,a,B,A,self.ref.volume['B'],self.ref.volume['A'],a-b,
               self.ref.count['B'],self.ref.count['A'],self.ref.visible_volume('B'),self.ref.visible_volume('A'),
               self.flow,self.cumulative_ofi]
        self.times[self.i]=t;self.mids[self.i]=(b+a)/2
        self.missing+=not valid
        if valid:self.spreads[a-b]+=1;self.noncrossed_fail+=a<=b
        self.persec[(t-self.meta['first_us'])//1000000]+=1
        self.max_orders=max(self.max_orders,len(self.ref.orders))
        self.max_levels=max(self.max_levels,len(self.ref.prices['B'])+len(self.ref.prices['A']))
        assert self.ref.inserted==2*self.ref.executed+self.ref.cancelled+self.ref.discarded+sum(self.ref.volume.values())
        if self.i<1000 or self.i%1000==0 or self.i==self.meta['rows']-1:
            actual=[[(o.order_id,o.price,o.quantity) for o in s] for s in [snapshot.bids,snapshot.asks]]
            assert actual==[self.ref.views('B'),self.ref.views('A')],f'Checkpoint mismatch {self.i}'
            assert len(self.ref.orders)==len(self.engine.book._orders)
            self.compared+=1
        self.trade_matches+=len(trades);self.last_t=t;self.last_state=state;self.i+=1
        if self.i%250000==0:print(f'audit {self.i}/{self.meta["rows"]}',flush=True)


class AuditEngine(ExchangeSimulator):
    def _process_market_event(self,event):
        expected=self.strategy.ref.apply(event)
        super()._process_market_event(event)
        actual=[(tr.timestamp_us,tr.price,tr.quantity,tr.taker_order_id,tr.maker_order_id,1 if tr.book_side=='ask' else -1) for tr in self._trades]
        assert actual==expected,f'Trade mismatch {self.strategy.i}'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=BASE/'results');parser.add_argument('--skip-probes',action='store_true')
    args=parser.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=True)
    meta=json.loads((BASE/'metadata.json').read_text());plan=json.loads((BASE/'frozen_plan.json').read_text())
    path=ROOT/meta['file'];assert file_sha(path)==meta['sha256']==plan['dataset_sha256']
    assert file_sha(ROOT/'research/sample_audit_20261107/analyze.py')==plan['trade_probe_code_sha256']
    with tempfile.TemporaryDirectory(prefix='qminers-recheck-') as tmp:
        plain=Path(tmp)/'tape.csv'
        with gzip.open(path,'rb') as src,plain.open('wb') as dst:shutil.copyfileobj(src,dst)
        assert file_sha(plain)==meta['uncompressed_sha256']
        raw_checks=Counter(dict(cancel_payload=0,invalid_lifespan=0,invalid_side=0,nonpositive=0))
        with plain.open(newline='') as f:
            for r in csv.DictReader(f):
                if r['Operation']=='Insert':
                    raw_checks['invalid_lifespan']+=r['Lifespan'] not in ['G','F']
                    raw_checks['invalid_side']+=r['Side'] not in ['B','A']
                    raw_checks['nonpositive']+=int(r['Price'])<=0 or int(r['Volume'])<=0
                else:raw_checks['cancel_payload']+=any(r[k] for k in ['Side','Price','Volume','Lifespan'])
        assert not any(raw_checks[k] for k in ['invalid_lifespan','invalid_side','nonpositive'])
        ref=Reference();feed=AuditFeed(ref,meta);sim=AuditEngine(feed,prior.engine_config());feed.engine=sim
        result=sim.run(plain);assert result.pnl==result.inventory==0
        assert feed.i==meta['rows'] and feed.noncrossed_fail==0
        while feed.next_grid<=meta['last_us']:
            feed.grid.append([feed.next_grid,*feed.last_state]);feed.next_grid+=1000000
        grid=np.array(feed.grid);gm=(grid[:,1]+grid[:,2])/2
        imbalance=(grid[:,3]-grid[:,4])/np.maximum(1,grid[:,3]+grid[:,4]);imbalance[~np.isfinite(gm)]=np.nan
        momentum=np.r_[np.nan,np.diff(gm)];flow5=np.full(len(grid),np.nan);flow5[5:]=grid[5:,12]-grid[:-5,12]
        sampled_ofi=np.r_[np.nan,[prior.ofi(tuple(grid[i-1,1:5]),tuple(grid[i,1:5])) if np.isfinite(grid[i-1,1:3]).all() and np.isfinite(grid[i,1:3]).all() else np.nan for i in range(1,len(grid))]]
        features=dict(imbalance=imbalance,momentum_1s=momentum,signed_trade_volume_5s=flow5,sampled_ofi_1s=sampled_ofi)
        duration=(meta['last_us']-meta['first_us'])/1e6
        signals=prior.signal_table((grid[:,0]-meta['first_us'])/1e6,gm,features,duration)
        trades=np.array([(t,p,q,0,0,sign) for t,p,q,oid,maker,sign in ref.trades],dtype=np.int64);pulses=unique_aggressive_events(trades);event_study=[];markouts=[]
        for lag in [-5,-1,0,.005,.1,.5,1,2,5,10,20]:
            target=pulses[:,0]+int(round(lag*1e6));mask=(target>=meta['first_us'])&(target<=meta['last_us'])
            ix=prior.asof_indices(feed.times,target[mask]);before=prior.asof_indices(feed.times,pulses[mask,0]-1)
            values=pulses[mask,5]*(feed.mids[ix]-feed.mids[before])
            event_study.append(dict(lag_s=lag,**prior.stats(values)))
            if lag>0:
                target_match=trades[:,0]+int(round(lag*1e6));match_mask=(target_match>=meta['first_us'])&(target_match<=meta['last_us'])
                match_ix=prior.asof_indices(feed.times,target_match[match_mask])
                markouts.append(dict(horizon_s=lag,**prior.stats(trades[match_mask,5]*(feed.mids[match_ix]-trades[match_mask,1]))))
        sensitivity=[]
        for offset in [0,.25,.5,.75]:
            points=np.arange(math.ceil(meta['first_us']/1e6-offset)+offset,meta['last_us']/1e6,1)
            mids=feed.mids[prior.asof_indices(feed.times,points*1e6)]
            sensitivity.append(dict(offset_s=offset,n=len(mids),missing_mid=int((~np.isfinite(mids)).sum()),valid_fraction=float(np.isfinite(mids).mean()),price_change_std=prior.stats(np.diff(mids)).get('std')))
        blocks=[]
        for lo in np.arange(0,duration,900):
            hi=min(duration,lo+900);mask=((grid[:,0]-meta['first_us'])/1e6>=lo)&((grid[:,0]-meta['first_us'])/1e6<hi);prices=gm[mask]
            tm=(trades[:,0]-meta['first_us'])/1e6
            blocks.append(dict(start_s=float(lo),end_s=float(hi),trades=int(((tm>=lo)&(tm<hi)).sum()),mid_change=float(prices[-1]-prices[0]),return_std=float(np.nanstd(np.diff(prices))),mean_spread=float(np.nanmean(grid[mask,7]))))
        weighted=feed.weighted/feed.valid_us
        returns=np.diff(gm);logreturns=np.diff(np.log(gm))
        summary=dict(metadata=meta,provenance=meta['provenance'],rows=feed.i,duration_s=duration,
            counts=dict(ref.types),checks=dict(ref.checks,**raw_checks,missing_side_event_count=int(feed.missing),missing_side_seconds=feed.missing_us/1e6,
            conservation_residual=ref.inserted-2*ref.executed-ref.cancelled-ref.discarded-sum(ref.volume.values()),
            engine_compared_snapshots=feed.compared,engine_compared_trades=feed.trade_matches,conservation_events=feed.i,valid_ofi_transitions=feed.valid_ofi),
            volume_ledger=dict(inserted=ref.inserted,matched_quantity=ref.executed,cancelled_remaining=ref.cancelled,ioc_discarded=ref.discarded,terminal_resting=sum(ref.volume.values())),
            interarrival_us=counter_stats(feed.interarrival),events_per_second=counter_stats(Counter(feed.persec.values())),
            insert_volumes={k:counter_stats(v) for k,v in ref.sizes.items()},cancel_lifetime_s=counter_stats(Counter({k/1e6:v for k,v in ref.lifetimes.items()})),
            time_weighted=dict(valid_fraction=feed.valid_us/(meta['last_us']-meta['first_us']),bid_total_depth=float(weighted[0]),ask_total_depth=float(weighted[1]),spread=float(weighted[2]),bid_orders=float(weighted[3]),ask_orders=float(weighted[4]),bid_visible_depth=float(weighted[5]),ask_visible_depth=float(weighted[6])),
            max_resting_orders=feed.max_orders,max_occupied_levels=feed.max_levels,event_spread=counter_stats(feed.spreads),
            one_second_grid=dict(n=len(grid),missing_mid=int((~np.isfinite(gm)).sum()),mid=prior.stats(gm),imbalance=prior.stats(imbalance),price_change=prior.stats(returns),log_return=prior.stats(logreturns),return_count_valid=int(np.isfinite(returns).sum()),zero_return_fraction=float(np.mean(returns[np.isfinite(returns)]==0)),realized_variation=float(np.nansum(returns**2)),return_autocorrelations={str(k):safe_corr(returns[:-k],returns[k:]) for k in [1,2,5,10,20]}),
            trades=dict(n=len(trades),aggressive_events=len(pulses),markout_weighting='per match; event study one observation per aggressive insert',quantity=prior.stats(trades[:,2]),price=prior.stats(trades[:,1]),buy_volume=int(trades[trades[:,5]==1,2].sum()),sell_volume=int(trades[trades[:,5]==-1,2].sum()),markouts=markouts),
            event_study_signed_mid_change=event_study,offset_sensitivity=sensitivity,blocks=blocks,signals=signals,probes=[])
        prior.write_csv(out/'grid_1s.csv',[dict(t_s=float(r[0]/1e6),mid=float(m),bid=float(r[1]),ask=float(r[2]),bid_q=float(r[3]),ask_q=float(r[4]),bid_total=float(r[5]),ask_total=float(r[6]),spread=float(r[7]),bid_orders=float(r[8]),ask_orders=float(r[9]),bid_visible=float(r[10]),ask_visible=float(r[11]),imbalance=float(im),momentum_1s=float(mom),signed_trade_volume_5s=float(fl),sampled_ofi_1s=float(of)) for r,m,im,mom,fl,of in zip(grid,gm,imbalance,momentum,flow5,sampled_ofi)])
        for name,values in [('signals',signals),('regimes',blocks),('event_study',event_study),('offset_sensitivity',sensitivity)]:prior.write_csv(out/f'{name}.csv',values)
        (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
        print('Audit complete; starting fixed probes',flush=True)
        if not args.skip_probes:
            bounds=plan['boundaries_us'];labels=['train','validation','test']
            for config in plan['probes']:
                split=config['split'];i=labels.index(split);start,end=bounds[i:i+2]
                strategy=prior.PulseProbe(start,end,direction=config['direction']);engine=ExchangeSimulator(strategy,prior.engine_config(config['latency_ms']))
                result=engine.run(plain);ledger=strategy.ledger;cash=sum(-e['sign']*e['q']*e['price'] for e in ledger)
                assert cash==result.cash
                flat=result.inventory==0;inside=not ledger or ledger[0]['t']>=start and ledger[-1]['t']<end
                rounds=[-a['sign']*a['price']-b['sign']*b['price'] for a,b in zip(ledger[::2],ledger[1::2])]
                probe=dict(**config,entries=strategy.entries,exits=strategy.exits,unfilled_ioc=strategy.unfilled,rejections=strategy.rejections,
                    flat=flat,fills_within_split=inside,average_roundtrip=float(np.mean(rounds)) if rounds else None,profitable_roundtrip_fraction=float(np.mean(np.array(rounds)>0)) if rounds else None,
                    **result.model_dump(mode='json'),extra_fee_0_1_pnl=result.pnl-.1*result.traded_volume,extra_fee_0_5_pnl=result.pnl-.5*result.traded_volume)
                tag=f'{config["direction"]:+d}_{config["latency_ms"]}ms_{split}'
                prior.write_csv(out/f'probe_{tag}_fills.csv',ledger)
                prior.write_csv(out/f'probe_{tag}_pnl.csv',[dict(t=t,pnl=p) for t,p in engine.pnl_curve(result.pnl)])
                summary['probes'].append(probe);prior.write_csv(out/'probes.csv',summary['probes'])
                (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
                print(json.dumps(probe),flush=True)
    manifest=dict(code_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),source_hashes={str(p.relative_to(ROOT)):file_sha(p) for p in [Path(__file__),ROOT/'research/sample_audit_20261107/analyze.py',ROOT/'simulator/simulator.py',ROOT/'simulator/models.py',ROOT/'simulator/main.py']},frozen_plan=file_sha(BASE/'frozen_plan.json'),output_hashes={str(p.relative_to(out)):file_sha(p) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='manifest.json'})
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')

if __name__=='__main__':main()
