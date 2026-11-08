from simulator.strategy import BaseStrategy
from simulator.models import OrderRequest, OrderType, Side

class ProbeStrategy(BaseStrategy):
    def __init__(self, case):
        super().__init__()
        self.case, self.trace, self.ids, self.last_mid = case, [], [], None
    def send(self, side, price, quantity, ioc=False):
        oid = self.send_order(OrderRequest(side=Side(side), price=price, quantity=quantity,
                    order_type=OrderType.IOC if ioc else OrderType.LIMIT))
        self.ids.append(oid)
        self.trace.append({'kind':'send','time':self.now_us(),'id':oid})
    def on_order_book_change(self, snapshot, trades):
        t = snapshot.timestamp_us
        mid = (snapshot.bids[0].price + snapshot.asks[0].price)/2 if snapshot.bids and snapshot.asks else None
        self.trace.append({'kind':'public','time':t,'mid':mid,'book':snapshot.model_dump(mode='json'),
                           'trades':[x.model_dump(mode='json') for x in trades]})
        self.last_mid = mid
        c = self.case
        if t == 0:
            if c == 'latency':
                self.send('B',100,3); self.send('B',99,4)
            elif c == 'pending_cancel': self.send('B',100,2)
            elif c == 'fifo': self.send('B',100,4)
            elif c.startswith('ioc'):
                self.send('B',99,2); self.send('A',101,2)
        if c == 'callback_order' and t == 1000: self.send('B',100,1)
        if t == 6000:
            if c in ('latency','pending_cancel'): self.cancel_order(self.ids[0])
            if c == 'latency': self.modify_order(self.ids[1],2)
            if c.startswith('ioc'):
                if c == 'ioc_take_first': self.send('B',102,3,True)
                for oid in self.ids[:2]: self.cancel_order(oid)
                if c == 'ioc_cancel_first': self.send('B',102,3,True)
        if c == 'fifo' and t == 7000: self.modify_order(self.ids[0],2)
    def on_private_order_update(self,event):
        self.trace.append({'kind':'private','time':self.now_us(),'last_public_mid':self.last_mid,
                           **event.model_dump(mode='json')})
