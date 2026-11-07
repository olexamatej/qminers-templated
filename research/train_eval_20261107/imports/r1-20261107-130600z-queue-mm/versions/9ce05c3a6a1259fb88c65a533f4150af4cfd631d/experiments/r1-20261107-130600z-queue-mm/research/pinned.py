"""Time-weighted inventory/queue-position diagnostics (research only)."""
import json
import sys
from pathlib import Path

import harness


def make(cls):
    class Pin(cls):
        def __init__(self):
            super().__init__()
            self.tw = {}          # (inv_bucket, reduce_front_bucket) -> seconds
            self.last_t = None
            self.state = None
            self.spells = []
            self.spell_start = None

        def on_order_book_change(self, snapshot, trades):
            t = snapshot.timestamp_us
            if self.last_t is not None and self.state is not None:
                self.tw[self.state] = self.tw.get(self.state, 0) + (t - self.last_t) / 1e6
            self.last_t = t
            inv = self.inv
            pinned = abs(inv) >= self.MAX_POS
            if pinned and self.spell_start is None:
                self.spell_start = t
            if not pinned and self.spell_start is not None:
                self.spells.append((t - self.spell_start) / 1e6)
                self.spell_start = None
            # queue position of best reducing-side order
            if inv != 0:
                side_list = snapshot.asks if inv > 0 else snapshot.bids
                sign = -1 if inv > 0 else 1
                acc = 0
                best_ahead = None
                touch = None
                for o in side_list:
                    if touch is None:
                        touch = o.price
                    if o.owner == 'user':
                        rec = self.orders.get(o.order_id)
                        if rec is not None and rec[0] == sign:
                            best_ahead = acc
                            break
                    else:
                        acc += o.quantity
                if best_ahead is None:
                    qb = 'none'
                elif best_ahead == 0:
                    qb = 'front'
                elif best_ahead < 200:
                    qb = '<200'
                elif best_ahead < 600:
                    qb = '<600'
                else:
                    qb = '600+'
            else:
                qb = 'flat'
            ib = 'pinned' if pinned else ('50-99' if abs(inv) >= 50 else '0-49')
            self.state = (ib, qb)
            super().on_order_book_change(snapshot, trades)
    return Pin


def main():
    from simulator import main as cli
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    path, params = sys.argv[1], json.loads(sys.argv[2])
    base = cli.load_strategy_from_file(path)
    s = make(type(base))()
    for k, v in params.items():
        setattr(s, k, v)
    cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                           position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
    r = ExchangeSimulator(strategy=s, config=cfg).run(harness.WINDOWS['train'][0])
    tot = sum(s.tw.values())
    print('pnl', r.pnl, 'total s', round(tot))
    for k in sorted(s.tw):
        print(k, round(s.tw[k] / tot, 4))
    import numpy as np
    sp = np.array(s.spells)
    print('pinned spells', len(sp), 'mean', sp.mean().round(3), 'median', np.median(sp).round(3), 'p90', np.quantile(sp, .9).round(3))


if __name__ == '__main__':
    main()
