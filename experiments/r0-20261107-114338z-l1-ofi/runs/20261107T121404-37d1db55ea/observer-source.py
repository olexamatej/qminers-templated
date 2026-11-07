"""Local research driver; not submitted. Frozen plan01 harness and03 maker reused."""
from pathlib import Path
import argparse, bisect, collections, hashlib, json, math, shutil, sys, time
from array import array
import numpy as np
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy
from features import FlowFeature, market_top
import harness as h
D=Path(__file__).resolve().parent
MODE='trade' if 'trade-flow' in D.name else 'ofi'
PLAN=json.loads((D/'split-plan.json').read_text())


class PathObserver(ExchangeSimulator):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw)
        self.times=array('q');self.mids=array('d');self.fills=[];self.life=collections.Counter()
        self.sent={};self.wait=[];self.last_mid=None
        self.before=None;self.after=None
    def state(self):
        return dict(timestamp_us=self.current_ts_us,cash=self._cash,inventory=self._inventory,
                    sweep=self._mark_out_value(),penalty=self._breach_penalty,pnl=self._mark_to_market_pnl())
    def _activate_pending_orders_up_to(self,timestamp_us):
        if timestamp_us is None:self.before=self.state()
        super()._activate_pending_orders_up_to(timestamp_us)
        if timestamp_us is None:self.after=self.state()
    def _execute_taker(self,taker):
        n=len(self._trades);super()._execute_taker(taker)
        for tr in self._trades[n:]:
            if tr.maker_owner=='user' or tr.taker_owner=='user':
                self.fills.append(tr)
    def _private_notify(self,event):
        self.life[event.status.value]+=1
        super()._private_notify(event)
        if event.filled_quantity:
            assert self.strategy.inventory==self._inventory
            assert self.strategy.cash==self._cash
    def _emit_public_snapshot(self):
        b=market_top(self._visible_orders(__import__('simulator.models',fromlist=['Side']).Side.BUY))
        a=market_top(self._visible_orders(__import__('simulator.models',fromlist=['Side']).Side.SELL))
        self.times.append(self.current_ts_us)
        self.mids.append((b[0]+a[0])/2 if b and a else math.nan)
        super()._emit_public_snapshot()


def prefix(window):
    if window=='final':raise ValueError('final forbidden')
    folder=D.parents[1]/'logs'/'feature-prefix'
    folder.mkdir(parents=True,exist_ok=True)
    p=folder/(window+'.csv')
    if not p.exists():h.prefix(PLAN['data']['path'],PLAN['windows'][window]['end_us'],p)
    return p


def metrics(x,y,coef=None):
    if len(y)==0:return {'n':0}
    if coef is None:coef=float(x@y/(x@x)) if x@x else 0.
    return dict(n=len(y),coefficient=coef,naive_zero_mse=float(np.mean(y*y)),
                fitted_mse=float(np.mean((y-coef*x)**2)),mean_return=float(y.mean()),
                correlation=float(np.corrcoef(x,y)[0,1]) if x.std() and y.std() else None,
                positive_x_return=float(y[x>0].mean()) if np.any(x>0) else None,
                negative_x_return=float(y[x<0].mean()) if np.any(x<0) else None)


def collect(window,taus):
    class Collector(BaseStrategy):
        def __init__(self):
            super().__init__();self.fs=[FlowFeature(MODE,t) for t in taus]
            self.ts=array('q');self.xs=[array('d') for _ in taus];self.last=None
        def on_order_book_change(self,snapshot,trades):
            vals=[f.update(snapshot,trades) for f in self.fs]
            if self.last is not None and snapshot.timestamp_us-self.last<5000:return
            if not snapshot.bids or not snapshot.asks:return
            self.last=snapshot.timestamp_us;self.ts.append(self.last)
            for xs,x in zip(self.xs,vals):xs.append(x)
    s=Collector();e=PathObserver(s,SimulationConfig(**h.SETTINGS));result=e.run(prefix(window))
    t=np.asarray(e.times);mid=np.asarray(e.mids);ts=np.asarray(s.ts)
    i=np.searchsorted(t,ts+5000,side='right')-1;j=np.searchsorted(t,ts+55000,side='right')-1
    y=mid[j]-mid[i]
    out={}
    for tau,xs in zip(taus,s.xs):
        x=np.asarray(xs);out[str(tau)]={}
        for name,w in PLAN['windows'].items():
            if name=='final':continue
            mask=(ts>=w['start_us'])&(ts+55000<=w['end_us'])&np.isfinite(y)
            if window=='train' and name!='train':continue
            xx,yy=x[mask],y[mask]
            entry=float(np.quantile(np.abs(xx),.5)) if len(xx) else 0
            exit=float(np.quantile(np.abs(xx),.25)) if len(xx) else 0
            train_fit = json.loads((D/'fit.json').read_text())[str(tau)]['train'] if window != 'train' else None
            item=metrics(xx,yy,train_fit['coefficient'] if train_fit else None)
            item['block_slope'] = float(xx@yy/(xx@xx)) if xx@xx else 0.0
            item.update(enter=train_fit['enter'] if train_fit else entry,exit=train_fit['exit'] if train_fit else exit,max_reference_staleness_us=int(np.max(ts[mask]+5000-t[i[mask]])) if mask.any() else None,
                        max_target_staleness_us=int(np.max(ts[mask]+55000-t[j[mask]])) if mask.any() else None)
            if len(xx):
                edges=np.asarray(train_fit['bucket_edges']) if train_fit else np.unique(np.quantile(xx,[0,.2,.4,.6,.8,1]))
                item['bucket_edges']=edges.tolist()
                item['buckets']=[dict(low=float(a),high=float(b),n=int(((xx>=a)&(xx<=b)).sum()),mean_return=float(yy[(xx>=a)&(xx<=b)].mean())) for a,b in zip(edges,edges[1:])]
            out[str(tau)][name]=item
    return out,result.model_dump(mode='json')


def build(tau,enter,exit,soft,alpha=True):
    source=(D/'parent.py').read_text()
    source=source.replace('self.soft_cap = 0  # zero disables participation skew',f'self.soft_cap = {soft}')
    source=source.replace('        self.orders = {}',f"        self.orders = {{}}\n        self.feature = FlowFeature('{MODE}', {tau})\n        self.alpha_enabled = {alpha}\n        self.enter_threshold = {enter!r}\n        self.exit_threshold = {exit!r}")
    source=source.replace('    def on_warmup(self, snapshot, trades):\n        pass','    def on_warmup(self, snapshot, trades):\n        self.feature.update(snapshot, trades)')
    old='        return not self.soft_cap or sign * self.inventory < self.soft_cap'
    new='''        if self.soft_cap and sign * self.inventory >= self.soft_cap:
            return False
        if not self.alpha_enabled:
            return True
        quality = sign * self.feature.value
        existing = any(r['side'] == side for r in self.orders.values())
        return quality >= (-self.enter_threshold if existing else -self.exit_threshold)'''
    source=source.replace(old,new)
    source=source.replace('    def on_order_book_change(self, snapshot, trades):\n','    def on_order_book_change(self, snapshot, trades):\n        self.feature.update(snapshot, trades)\n')
    return (D/'features.py').read_text()+'\n'+source


def observe(run):
    run=Path(run);p=json.loads((run/'provenance.json').read_text());source=run/'strategy.py'
    s=load_strategy_from_file(source);e=PathObserver(s,SimulationConfig(**h.SETTINGS))
    sent={};operations=collections.Counter()
    send=s.send_order;cancel=s.cancel_order
    def tracking_send(req):
        oid=send(req);sent[oid]=e.current_ts_us;operations['send']+=1;return oid
    def tracking_cancel(oid):operations['cancel']+=1;return cancel(oid)
    s.send_order=tracking_send;s.cancel_order=tracking_cancel
    start=time.monotonic();r=e.run(Path(p['logs'])/'prefix.csv').model_dump(mode='json')
    assert r==json.loads((run/'result.json').read_text()),'CLI divergence'
    ts=np.asarray(e.times);m=np.asarray(e.mids);end=p['window']['end_us'];fills=e.fills
    marks=[]
    for horizon in [5000,50000,250000]:
        vals=[];maker=[];taker=[];ages=[]
        for tr in fills:
            target=tr.timestamp_us+horizon
            if target>end:continue
            i=bisect.bisect_right(ts,target)-1
            if i<0 or not math.isfinite(m[i]):continue
            sign=(1 if tr.book_side=='ask' else -1)*(1 if tr.taker_owner=='user' else -1)
            v=sign*(m[i]-tr.price);vals.append(v);ages.append(target-int(ts[i]))
            (maker if tr.maker_owner=='user' else taker).append(v)
        marks.append(dict(horizon_us=horizon,covered=len(vals),censored=len(fills)-len(vals),
                          mean_ticks=float(np.mean(vals)) if vals else None,
                          maker_mean_ticks=float(np.mean(maker)) if maker else None,
                          taker_mean_ticks=float(np.mean(taker)) if taker else None,max_staleness_us=max(ages,default=None)))
    waits=[tr.timestamp_us-sent[tr.maker_order_id if tr.maker_owner=='user' else tr.taker_order_id] for tr in fills]
    roles=collections.Counter();volumes=collections.Counter()
    for tr in fills:
        role='maker' if tr.maker_owner=='user' else 'taker';roles[role]+=1;volumes[role]+=tr.quantity
    out=dict(cli_parity=True,ledger_parity=True,lifecycle=dict(e.life),operations=dict(operations),matches=dict(roles),volume=dict(volumes),
             fill_wait_mean_us=float(np.mean(waits)) if waits else None,fill_wait_max_us=max(waits,default=None),markouts=marks,
             before_drain=e.before,after_drain=e.after,eof_delta_pnl=e.after['pnl']-e.before['pnl'],
             actual_final_internal_us=e.current_ts_us,runtime_s=time.monotonic()-start,
             fill_rate=len(set(tr.maker_order_id if tr.maker_owner=='user' else tr.taker_order_id for tr in fills))/operations['send'] if operations['send'] else None,
             cancel_rate=operations['cancel']/operations['send'] if operations['send'] else None,
             max_time_outside_hard_band='zero when penalty=0; exact maximum not recorded',
             quote_spread_at_fill='not implemented; midpoint markouts include realized spread',queue_ahead='not implemented')
    h.dump(run/'compact-diagnostics.json',out);return out


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['fit','trade','observe','signals']);p.add_argument('--soft',type=int,default=0);p.add_argument('--run');p.add_argument('--window',default='train');p.add_argument('--tau',type=int,default=250000);a=p.parse_args()
    if a.action=='fit':
        out,result=collect('train',[50000,250000,1000000]);h.dump(D/'fit.json',out);h.dump(D/'fit-no-trade-result.json',result)
    elif a.action=='signals':h.dump(D/'signal-validation.json',collect('validation2',[a.tau])[0])
    elif a.action=='observe':observe(a.run)
    elif a.action=='trade':
        fit=json.loads((D/'fit.json').read_text());entry=fit[str(a.tau)]['train']['enter'];exit=fit[str(a.tau)]['train']['exit']
        conf=f'{a.window}-tau{a.tau}-soft{a.soft}';path=D/(conf+'.py');path.write_text(build(a.tau,entry,exit,a.soft))
        r=h.run(D/'split-plan.json',a.window,path,D/'runs');print(conf,r,flush=True)
if __name__=='__main__':main()
