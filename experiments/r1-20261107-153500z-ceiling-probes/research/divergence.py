"""Measure how far our trading pushes the replayed book away from the no-trade book.

    .venv/bin/python experiments/r1-20261107-153500z-replay-ghosts/research/divergence.py f1 STRATEGY.py OUT.npz

Runs the no-trade observer and the strategy on the same window (prefix replay, cold start) and records, per
callback, the market-only best bid/ask in both runs plus the strategy's inventory and cumulative signed fills.
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-20261107-135000z-hybrid-mm' / 'research'))
from harness import DATA, WINDOWS  # noqa: E402
from simulator import main as cli  # noqa: E402
from simulator.simulator import ExchangeSimulator, SimulationConfig  # noqa: E402
from simulator.strategy import BaseStrategy  # noqa: E402


def touch(snapshot):
    b1 = a1 = 0
    for o in snapshot.bids:
        if o.owner == 'market':
            b1 = o.price
            break
    for o in snapshot.asks:
        if o.owner == 'market':
            a1 = o.price
            break
    return b1, a1


class Obs(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = []

    def on_order_book_change(self, snapshot, trades):
        b1, a1 = touch(snapshot)
        self.rows.append((snapshot.timestamp_us, b1, a1))

    def on_private_order_update(self, event):
        pass


def cfg():
    return SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                            position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)


def main():
    win, strat_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
    s, e = WINDOWS[win]
    obs = Obs()
    ExchangeSimulator(strategy=obs, config=cfg()).run(DATA, start_us=s or None, end_us=e)
    st = cli.load_strategy_from_file(Path(strat_path))
    rows = []
    orig = st.on_order_book_change

    def hook(snapshot, trades):
        b1, a1 = touch(snapshot)
        rows.append((snapshot.timestamp_us, b1, a1, st.inv))
        orig(snapshot, trades)
    st.on_order_book_change = hook
    res = ExchangeSimulator(strategy=st, config=cfg()).run(DATA, start_us=s or None, end_us=e)
    a = np.array(obs.rows, dtype=np.int64)
    b = np.array(rows, dtype=np.int64)
    np.savez_compressed(out, obs=a, sim=b)
    print(win, 'pnl', res.pnl, 'rows', a.shape, b.shape)


if __name__ == '__main__':
    main()
