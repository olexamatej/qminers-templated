"""Local scoring observer. Full engine state never passed to strategy."""
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig
from harness import SETTINGS, dump


class EndpointObserver(ExchangeSimulator):
    def score_state(self):
        return dict(internal_us=self.current_ts_us, cash=self._cash, inventory=self._inventory,
                    executable_sweep=self._mark_out_value(), penalty=self._breach_penalty,
                    pnl=self._mark_to_market_pnl())

    def _activate_pending_orders_up_to(self, timestamp_us):
        if timestamp_us is None:
            self.before_drain = self.score_state()
        super()._activate_pending_orders_up_to(timestamp_us)
        if timestamp_us is None:
            self.after_drain = self.score_state()


def observe(run_dir):
    run_dir = Path(run_dir)
    provenance = json.loads((run_dir/"provenance.json").read_text())
    tape = Path(provenance["logs"])/"prefix.csv"
    start = time.monotonic()
    sim = EndpointObserver(load_strategy_from_file(run_dir/"strategy.py"), SimulationConfig(**SETTINGS))
    result = sim.run(tape).model_dump(mode="json")
    expected = json.loads((run_dir/"result.json").read_text())
    if result != expected:
        raise ValueError("Observer replay diverged from official CLI")
    outcome = dict(before_drain=sim.before_drain, after_drain=sim.after_drain,
                   delta_pnl=sim.after_drain["pnl"]-sim.before_drain["pnl"],
                   actual_final_internal_us=sim.current_ts_us, official_cli_parity=True,
                   observer_runtime_s=time.monotonic()-start)
    dump(run_dir/"endpoint-observer.json",outcome)
    return outcome


if __name__ == "__main__":
    print(json.dumps(observe(sys.argv[1]),indent=2))
