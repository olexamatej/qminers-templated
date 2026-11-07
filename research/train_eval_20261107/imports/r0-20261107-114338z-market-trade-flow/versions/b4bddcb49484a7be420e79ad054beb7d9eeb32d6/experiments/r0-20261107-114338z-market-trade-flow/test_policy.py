import unittest
from simulator.models import Side
import research

class PolicyTest(unittest.TestCase):
    def make(self,alpha=True):
        namespace={};exec(research.build(250000,2.,1.,25,alpha),namespace)
        return namespace['PassiveMaker']()
    def test_hysteresis(self):
        s=self.make();s.feature.value=-1.5
        self.assertFalse(s._allowed(Side.BUY))
        s.orders['x']=dict(side=Side.BUY,remaining=1)
        self.assertTrue(s._allowed(Side.BUY))
        s.feature.value=-2.01;self.assertFalse(s._allowed(Side.BUY))
        s.feature.value=-2.;self.assertTrue(s._allowed(Side.BUY))
        s.feature.value=2.01;self.assertFalse(s._allowed(Side.SELL))
    def test_alpha_off_and_inventory_cap(self):
        s=self.make(False);s.feature.value=-10
        self.assertTrue(s._allowed(Side.BUY));s.inventory=25
        self.assertFalse(s._allowed(Side.BUY));self.assertTrue(s._allowed(Side.SELL))
    def test_pending_reservations(self):
        s=self.make();s.inventory=89;s.orders['x']=dict(side=Side.BUY,remaining=1,accepted=False,cancel_pending=False)
        self.assertEqual(s.capacity(Side.BUY),0)
        s.orders['x']['accepted']=True;s.orders['x']['cancel_pending']=True
        self.assertEqual(s.capacity(Side.BUY),0)

if __name__=='__main__':unittest.main()
