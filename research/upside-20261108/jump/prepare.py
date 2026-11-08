from pathlib import Path
import json, hashlib, datetime
p=Path('/tmp/r4-upside-jump-20261108'); s=(p/'baseline.py').read_text()
def rep(t,a,b):
 assert t.count(a)==1,a
 return t.replace(a,b)
a=rep(s,'or (self.bq1 + self.aq1) >= 400 or now - self.ride_t < self.RIDE_COOLDOWN_US):','or now - self.ride_t < self.RIDE_COOLDOWN_US):')
a=rep(a,'            d = 1 if up else -1\n            self.ride = d','            d = 1 if up else -1\n            if (self.aq1 if up else self.bq1) >= 400:\n                return False\n            self.ride = d')
(p/'directional_depth.py').write_text(a)
b=rep(s,'        self.ride_ref = 0','        self.ride_ref = 0\n        self.ride_entry_price = 0\n        self.ride_retry_t = 0')
b=rep(b,'            self.ride_conf = 0\n            self._cancel_all()','            self.ride_conf = 0\n            self.ride_entry_price = a1 + self.RIDE_SLIP if up else b1 - self.RIDE_SLIP\n            self.ride_retry_t = now\n            self._cancel_all()')
b=rep(b,'            elif now - self.ride_t < self.RIDE_TIMEOUT_US:\n                return True','''            elif now - self.ride_t < self.RIDE_TIMEOUT_US:
                if now - self.ride_retry_t >= 6000:
                    pending = sum(o[2] for o in self.orders.values() if o[0] == d and o[4] >= 8)
                    outstanding = any(o[4] == _RIDE for o in self.orders.values())
                    room = self.RIDE_TARGET - d * self.inv - pending
                    if not outstanding and room > 0:
                        self._ride_ioc(d, self.ride_entry_price, room)
                        self.ride_retry_t = now
                return True''')
(p/'bounded_refill.py').write_text(b)
for name in ['baseline','directional_depth','bounded_refill']:compile((p/(name+'.py')).read_text(),name,'exec')
(p/'preregistration.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'attribution':{'member':'not inferred','model':'gpt-6-astra','reasoning_effort':'high'},'baseline_sha256':hashlib.sha256(s.encode()).hexdigest(),'scope':'all Round4 public TRAIN, same rules and evaluate.py; no submission; no generalization claim','variants':{'directional_depth':'High supporting-side queue is compatible with jump conviction. Reject only when stale opposing touch >=400; retain all other causal trigger/risk/exit rules. Tests whether sum-of-depth gate excludes valuable clamps.','bounded_refill':'Original one-shot rider leaves unused capacity after IOC partial fill. Refill at most once per 6ms during unchanged 20ms entry window, at original absolute limit (no chasing), only after pending rider clears. Keep confirm, exit and hard position caps.'},'gate':'At least 2 temporally separated contributing events, positive delta excluding best 60s block, paired 30/60s t>=2; material PnL with no severe penalty/drawdown increase; otherwise archive. Only 2 variants, no grid or adaptively widening knobs.','verification':'full replay completion, baseline parity, PnL identity, source hashes, exact 1s-curve final point, temporal dispersion, paired block diagnostics; inspect specific history invariant with focused checks if a variant merits retention'},indent=2))
