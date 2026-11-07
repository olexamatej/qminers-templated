"""Diagnostic only: Python reference engine with SEPARATE delays for new orders and for cancels/modifies.

A cancel never activates before the order it targets (it waits for that order's arrival), so the
strategy's bookkeeping stays valid. Usage: run_split(job) with job = harness job + 'ord_ms', 'can_ms'.
"""
import os
os.environ['QMINERS_PYTHON'] = '1'
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import DATA, WINDOWS


def run_split(job):
    from simulator import main as cli
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    ORD, CAN = int(job['ord_ms'] * 1000), int(job['can_ms'] * 1000)

    class Sim(ExchangeSimulator):
        def submit_order(self, request):
            d = self._accept_delay_us
            self._accept_delay_us = ORD
            oid = super().submit_order(request)
            self._accept_delay_us = d
            self._rmap[oid] = self.current_ts_us + ORD
            return oid

        def _later(self, oid, fn, *args):
            d = self._accept_delay_us
            ready = max(self.current_ts_us + CAN, self._rmap.get(oid, 0))
            self._accept_delay_us = ready - self.current_ts_us
            fn(oid, *args)
            self._accept_delay_us = d

        def cancel_order(self, order_id):
            self._later(order_id, super().cancel_order)

        def modify_order(self, order_id, new_quantity):
            self._later(order_id, super().modify_order, new_quantity)

    t0 = time.time()
    strat = cli.load_strategy_from_file(Path(job['strategy']))
    for k, v in job['params'].items():
        assert hasattr(strat, k), k
        setattr(strat, k, v)
    cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                           position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
    sim = Sim(strategy=strat, config=cfg)
    sim._rmap = {}
    s, e = WINDOWS[job['window']]
    r = sim.run(DATA, start_us=s or None, end_us=e)
    out = {'tag': job['tag'], 'window': job['window'], 'params': {}, 'engine': type(sim).__mro__[1].__module__,
           'runtime_s': round(time.time() - t0, 1), 'stats': strat.stats()}
    out.update(r.model_dump(mode='json'))
    return out
