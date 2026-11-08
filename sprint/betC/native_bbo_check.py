# ORACLE_DIAGNOSTIC input verification, no orders sent.
import atexit
import json
import numpy as np
from simulator.strategy import BaseStrategy

class NativeBboCheck(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.z=np.load('sprint/betC/core.npz')
        self.t=self.z['t_us']; self.bb=self.z['bb']; self.ba=self.z['ba']
        self.i=0
        atexit.register(self.dump)

    def on_order_book_change(self,snapshot,trades):
        i=self.i
        b=snapshot.bids[0].price if snapshot.bids else -1
        a=snapshot.asks[0].price if snapshot.asks else -1
        assert (snapshot.timestamp_us,b,a)==(int(self.t[i]),int(self.bb[i]),int(self.ba[i])), (i,snapshot.timestamp_us,b,a,int(self.t[i]),int(self.bb[i]),int(self.ba[i]))
        self.i+=1

    def on_private_order_update(self,event):
        raise AssertionError('No orders are expected')

    def dump(self):
        result={'checked_events':self.i,'expected_events':len(self.t),'all_native_bbo_match':self.i==len(self.t),'duplicate_timestamps':int(np.sum(np.diff(self.t)==0))}
        with open('sprint/betC/native_bbo_verification.json','w') as f:
            json.dump(result,f,indent=2)
