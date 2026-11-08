"""Exact native re-run of one R2 refit WF fold, recording quote-send state for every fill.

Same engine config, cold start and fold coefficients as experiment_tools.evaluation.worker; asserts
fold PnL equals the runner record. Records, without changing strategy behaviour:
  cb    per callback: t, market-only b1, a1, inv after callback
  sends per send_order: oid, t, market-only b1/a1 at the deciding callback, trailing-10 s sum|dmid|, inv
  fills per partial/full fill: t, oid, sign, price, qty, kind (o[4]: 0 join, 1 improve, <0 behind,
        8 take, 9 unwind), inv_before
vsum is recomputed here from the market-only mid (identical rule to VOL21: sum |dmid| over (t-10 s, t]),
so it is available for every policy. Output .npz goes outside the repository; no runner record is made.
Usage: python quote_state_replay.py <runs_root> <run_id> <fold> <out.npz>
"""
import json, random, sys
from collections import deque
from pathlib import Path
import numpy as np

def _oid(x):
    return int(x[1:]) if isinstance(x, str) else int(x)


ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'data/snapshots/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv'


def main():
    runs_root, run, fold, out = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    rdir = runs_root / run
    cand = json.load(open(rdir / 'request.json'))['candidate']
    fdir = rdir / 'folds' / str(fold)
    val = json.load(open(fdir / 'request.json'))['fold']['validation']
    from simulator.main import load_strategy_from_file
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    from simulator.models import OrderStatus
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    random.seed(cand['seed']); np.random.seed(cand['seed'] % 2**32)
    base = load_strategy_from_file(str(rdir / 'source' / cand['strategy']), parameters=cand['params'])
    cls = base.__class__
    cb, sends, fills = [], [], []
    FILL = (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED)

    class Rec(cls):
        def on_order_book_change(self, snapshot, trades):
            b1 = a1 = 0
            for o in snapshot.bids:
                if o.owner == 'market':
                    b1 = o.price; break
            for o in snapshot.asks:
                if o.owner == 'market':
                    a1 = o.price; break
            now = snapshot.timestamp_us
            st = self._rs
            if b1 and a1:
                mid = 0.5 * (b1 + a1)
                if st['prev'] is not None and mid != st['prev']:
                    d = abs(mid - st['prev']); st['q'].append((now, d)); st['v'] += d
                st['prev'] = mid
            q = st['q']
            while q and q[0][0] <= now - 10_000_000:
                st['v'] -= q.popleft()[1]
            self._cur = (now, b1, a1, st['v'])
            cls.on_order_book_change(self, snapshot, trades)
            cb.append((now, b1, a1, self.inv))

        def send_order(self, req):
            oid = cls.send_order(self, req)
            t, b1, a1, v = self._cur
            sends.append((_oid(oid), t, b1, a1, v, self.inv))
            return oid

        def on_private_order_update(self, event):
            o = self.orders.get(event.order_id)
            if o is not None and event.status in FILL:
                fills.append((event.timestamp_us, _oid(event.order_id), o[0], event.fill_price,
                              event.filled_quantity, o[4], self.inv))
            cls.on_private_order_update(self, event)

    strat = Rec()
    strat._rs = {'prev': None, 'q': deque(), 'v': 0.0}
    strat._cur = (0, 0, 0, 0.0)
    for k, v in cand['params'].items():
        setattr(strat, k, v)
    fit = json.load(open(fdir / 'fit.json'))
    strat.COEF, strat.INTERCEPT = tuple(fit['coef']), fit['intercept']
    cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                           max_potential_position=1000, position_breach_penalty_per_second=10000.)
    eng = ExchangeSimulator(strat, cfg)
    res = eng.run(DATA, start_us=val[0], end_us=val[1])
    ref = json.load(open(fdir / 'result.json'))['pnl']
    assert abs(res.pnl - ref) < 1e-6, (res.pnl, ref)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, cb=np.array(cb, dtype=float), sends=np.array(sends, dtype=float),
                        fills=np.array(fills, dtype=float),
                        meta=json.dumps({'run': run, 'fold': fold, 'validation': val, 'pnl': res.pnl,
                                         'penalty': res.breach_penalty, 'inventory': res.inventory,
                                         'mark_price': res.mark_price, 'cash': res.cash,
                                         'strategy': cand['strategy']}))
    print(json.dumps({'run': run[-12:], 'fold': fold, 'pnl': res.pnl, 'ref': ref}))


if __name__ == '__main__':
    main()
