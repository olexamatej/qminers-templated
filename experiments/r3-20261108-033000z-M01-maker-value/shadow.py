"""Independent visible FIFO probes. Offline event intents are labels, never features."""
from dataclasses import dataclass, field

@dataclass
class Probe:
    sign: int
    price: int
    decision: int
    quantity: int = 100
    ahead: dict = field(default_factory=dict)
    fills: list = field(default_factory=list)
    active: bool = False
    censored: bool = False

    @property
    def activation(self): return self.decision + 5000
    @property
    def expiry(self): return self.activation + 250000 + 5000

    def activate(self, snapshot):
        self.active = True
        same = snapshot.bids if self.sign > 0 else snapshot.asks
        opposite = snapshot.asks if self.sign > 0 else snapshot.bids
        self.ahead = {o.order_id: [o.price, o.quantity] for o in same
                      if o.owner == 'market' and self.sign*(o.price-self.price)>=0}
        for o in opposite:
            if o.owner == 'market' and self.sign*(self.price-o.price)>=0 and self.quantity:
                q=min(self.quantity,o.quantity)
                self.fills.append((self.activation,o.price,q));self.quantity-=q

    def event(self, now, operation, oid, sign, price, volume, snapshot):
        if not self.active or now >= self.expiry or not self.quantity:return
        if operation == 'Cancel':
            self.ahead.pop(oid,None)
            return
        if sign == -self.sign and self.sign*(self.price-price)>=0:
            remaining=volume
            for key,(p,q) in sorted(self.ahead.items(),key=lambda item:-self.sign*item[1][0]):
                if not remaining:break
                take=min(q,remaining);remaining-=take;q-=take
                if q:self.ahead[key][1]=q
                else:del self.ahead[key]
            take=min(self.quantity,remaining)
            if take:self.fills.append((now,self.price,take));self.quantity-=take
        elif sign == self.sign and self.sign*(price-self.price)>0:
            # Same-price arrivals are behind us; better resting arrivals jump ahead.
            same=snapshot.bids if self.sign>0 else snapshot.asks
            for o in same:
                if o.order_id==oid and o.owner=='market':
                    self.ahead[oid]=[o.price,o.quantity];break

    def value(self, midpoint):
        return sum(q*self.sign*(midpoint-p) for _,p,q in self.fills)
