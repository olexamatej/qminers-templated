"""Local event-time diagnostics for plan07; never imported by strategy.py."""
from collections import deque

class RiskDiagnostics:
    def __init__(self,strategy,engine,horizon_us=5000):
        self.strategy=strategy;self.engine=engine;self.horizon_us=horizon_us
        self.pending=deque();self.public_user_volume=0
        self.snapshot=None;self.sends={};self.matches=[];self.inventory_time={}
        self.last_us=engine.current_ts_us;self.inventory=strategy.inventory
        self.peak=0;self.drawdown=0;self.observations=0
        self.visible_share_sum=0;self.visible_share_count=0;self.all_trade_volume=0
        original_public=strategy.on_order_book_change
        original_private=strategy.on_private_order_update
        original_send=strategy.send_reserved
        def send(side,price,quantity,order_type):
            oid=original_send(side,price,quantity,order_type)
            if oid is not None:
                bids=[] if self.snapshot is None else [o for o in self.snapshot.bids if o.owner=='market']
                asks=[] if self.snapshot is None else [o for o in self.snapshot.asks if o.owner=='market']
                bid=bids[0].price if bids else None;ask=asks[0].price if asks else None
                self.sends[oid]=dict(side=side.value,kind=order_type.value,limit=price,
                    quantity=strategy.active_orders[oid]['remaining'],time_us=strategy.now_us(),
                    bid=bid,ask=ask,mid=None if bid is None or ask is None else (bid+ask)/2)
            return oid
        def private(event):
            self.advance(event.timestamp_us)
            original_private(event)
            self.inventory=strategy.inventory
            if event.filled_quantity:
                order=self.sends[event.order_id];sign=1 if order['side']=='B' else -1
                best=order['ask'] if sign==1 else order['bid']
                self.matches.append(dict(order_id=event.order_id,kind=order['kind'],side=order['side'],
                    time_us=event.timestamp_us,price=event.fill_price,quantity=event.filled_quantity,
                    send_mid_concession=None if order['mid'] is None else sign*(event.fill_price-order['mid']),
                    send_best_slippage=None if best is None else sign*(event.fill_price-best),
                    markout_ticks=None,markout_observed_us=None))
                self.pending.append(self.matches[-1])
            self.observe_pnl()
        def public(snapshot,trades):
            self.advance(snapshot.timestamp_us);self.snapshot=snapshot
            self.all_trade_volume+=sum(t.quantity for t in trades)
            self.public_user_volume+=sum(t.quantity for t in trades if t.maker_owner=='user' or t.taker_owner=='user')
            total=sum(o.quantity for o in snapshot.bids+snapshot.asks)
            own=sum(o.quantity for o in snapshot.bids+snapshot.asks if o.owner=='user')
            if total:
                self.visible_share_sum+=own/total;self.visible_share_count+=1
            bids=[o for o in snapshot.bids if o.owner=='market'];asks=[o for o in snapshot.asks if o.owner=='market']
            if bids and asks:
                mid=(bids[0].price+asks[0].price)/2
                while self.pending and snapshot.timestamp_us>=self.pending[0]['time_us']+self.horizon_us:
                    match=self.pending.popleft()
                    sign=1 if match['side']=='B' else -1
                    match['markout_ticks']=sign*(mid-match['price'])
                    match['markout_observed_us']=snapshot.timestamp_us
            original_public(snapshot,trades);self.observe_pnl()
        strategy.send_reserved=send;strategy.on_private_order_update=private;strategy.on_order_book_change=public

    def advance(self,now):
        self.inventory_time[abs(self.inventory)]=self.inventory_time.get(abs(self.inventory),0)+max(0,now-self.last_us)
        self.last_us=now

    def observe_pnl(self):
        pnl=self.engine._mark_to_market_pnl()
        self.peak=max(self.peak,pnl);self.drawdown=max(self.drawdown,self.peak-pnl);self.observations+=1

    def finish(self,result):
        self.advance(self.engine.current_ts_us);self.observe_pnl()
        duration=sum(self.inventory_time.values())
        cumulative=0;q95=0
        for inventory,us in sorted(self.inventory_time.items()):
            cumulative+=us
            if cumulative>=0.95*duration:q95=inventory;break
        all_volume=self.all_trade_volume+result.traded_volume-self.public_user_volume
        iocs=[m for m in self.matches if m['kind']=='ioc']
        ioc_volume=sum(m['quantity'] for m in iocs)
        slippage=sum(m['quantity']*m['send_best_slippage'] for m in iocs if m['send_best_slippage'] is not None)
        return dict(result=result.model_dump(),event_sampled_drawdown=self.drawdown,
            drawdown_resolution='public/private events and final internal EOF; no intra-gap extrema',observations=self.observations,
            time_weighted_abs_inventory=sum(i*t for i,t in self.inventory_time.items())/duration if duration else 0,
            abs_inventory_q95=q95,time_above_100_us=sum(t for i,t in self.inventory_time.items() if i>100),
            terminal_sweep_contribution=result.inventory*result.mark_price,
            pnl_per_traded_lot=result.pnl/result.traded_volume if result.traded_volume else None,
            visible_own_depth_share_event_mean=self.visible_share_sum/self.visible_share_count if self.visible_share_count else None,
            user_volume_share=result.traded_volume/all_volume if all_volume else None,
            user_volume_share_note='public all-trade volume plus EOF user fills; no other market events after final public callback',
            ioc_volume=ioc_volume,ioc_best_slippage_total=slippage,
            ioc_reference='signed fill concession vs market best at send; midpoint concession also retained per match; latency included',
            shared_book_change='IOC consumed market volume and visible share measured; full counterfactual book delta not inferred',
            markout_horizon_us=self.horizon_us,markout_reference='first available market midpoint at/after horizon; EOF-censored, not sweep executable',
            markout_missing=sum(m['markout_ticks'] is None for m in self.matches),matches=self.matches)
