"""Per-fill diagnostics for the execution experiment on one or more CV folds.

    cd <main checkout> && uv run python <this> --folds 0,1 --params '{}' --out logs/hbexec/diag_base

For each fold it runs strategy.py with the parent's LOFO v3 coefficients, records every
callback's market touch (ts, b1, a1, bq, aq) and every private fill with the strategy's state
(order kind, inventory before the fill, forecast, order age, market lots ahead), and saves
`<out>_f<k>.npz`. analyze.py turns those into markout tables.
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cv import CV, PARENT  # noqa: E402

sys.path.insert(0, str(PARENT))
from harness import DATA, WINDOWS  # noqa: E402


def run(args):
    k, params, out, strategy = args
    from simulator import main as cli
    from simulator.models import OrderStatus
    from simulator.simulator import ExchangeSimulator, SimulationConfig

    strat = cli.load_strategy_from_file(Path(strategy))
    p = dict(params, COEF=tuple(CV['v3'][k]['coef']), INTERCEPT=CV['v3'][k]['intercept'], TRACK_AHEAD=True)
    for key, v in p.items():
        assert hasattr(strat, key), key
        setattr(strat, key, v)
    book = []
    fills = []
    sent = {}
    ob = strat.on_order_book_change
    op = strat.on_private_order_update

    def on_book(snapshot, trades):
        b1 = a1 = bq = aq = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                if b1 == 0:
                    b1 = o.price
                if o.price != b1:
                    break
                bq += o.quantity
        for o in snapshot.asks:
            if o.owner == 'market':
                if a1 == 0:
                    a1 = o.price
                if o.price != a1:
                    break
                aq += o.quantity
        book.append((snapshot.timestamp_us, b1, a1, bq, aq, strat.inv))
        before = set(strat.orders)
        ob(snapshot, trades)
        for oid in strat.orders.keys() - before:
            sent[oid] = snapshot.timestamp_us

    def on_priv(event):
        o = strat.orders.get(event.order_id)
        if o is not None and event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            # ts, sign, price, qty, kind, inv_before, pred, ahead, b1, a1, sent_ts, remaining_after, order_qty_before
            fills.append((event.timestamp_us, o[0], event.fill_price, event.filled_quantity, o[4], strat.inv,
                          strat.pred, strat.ahead.get(event.order_id, -1), strat.b1, strat.a1,
                          sent.get(event.order_id, -1), event.remaining_quantity, o[2]))
        op(event)

    strat.on_order_book_change = on_book
    strat.on_private_order_update = on_priv
    cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                           position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
    sim = ExchangeSimulator(strategy=strat, config=cfg)
    s, e = WINDOWS[f'f{k}']
    res = sim.run(DATA, start_us=s or None, end_us=e)
    np.savez_compressed(f'{out}_f{k}.npz', book=np.array(book, dtype=np.int64),
                        fills=np.array(fills, dtype=float), pnl=res.pnl, stats=json.dumps(strat.stats()))
    return k, res.pnl, res.traded_volume


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folds', default='0,1,2,3,4')
    ap.add_argument('--params', default='{}')
    ap.add_argument('--out', required=True)
    ap.add_argument('--strategy', default=str(HERE.parent / 'strategy.py'))
    ap.add_argument('--workers', type=int, default=3)
    a = ap.parse_args()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    jobs = [(int(k), json.loads(a.params), a.out, a.strategy) for k in a.folds.split(',')]
    with ProcessPoolExecutor(a.workers) as pool:
        for r in pool.map(run, jobs):
            print(r, flush=True)


if __name__ == '__main__':
    main()
