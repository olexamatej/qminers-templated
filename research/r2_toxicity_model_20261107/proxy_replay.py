"""Diagnostic F4/F5 replay of a refit WF policy with per-fill and per-callback state (not a benchmark).

Usage: python proxy_replay.py <run_id> <fold 4|5> <outdir>
Uses the run's own strategy source copy and folds/<k>/fit.json; asserts the fold PnL equals the stored WF
outcome (neutral instrumentation). Train only: windows end at <= 3600000000 us. Writes to <outdir>/:
cb.npy  per callback: t, mkt_b1, mkt_a1, mkt_bq, mkt_aq (market-only touch seen online inside OUR replay),
        inv, vsum (VOL21 online state or nan), our_bid, our_ask (best live user quotes, 0 if none)
fills.npy per private fill: order_id, t, sign, price, qty, kind, inv_before, pred
trades.csv engine trade log (maker/taker owner) for actual maker/taker role.
"""
import json, sys, hashlib
from array import array
from pathlib import Path
import numpy as np
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

assert ExchangeSimulator.__module__ == 'simulator._engine_native', ExchangeSimulator.__module__
WT = Path(__file__).resolve().parents[2]
DATA = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-toxicity-model/data/snapshots/'
            '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.csv')
FOLDS = {4: (2700000016, 3150000008), 5: (3150000008, 3600000000)}
NAN = float('nan')


def config(**kw):
    return SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                            max_potential_position=1000, position_breach_penalty_per_second=10000., **kw)


def main(run_id, fold, out):
    lo, hi = FOLDS[fold]
    assert hi <= 3_600_000_000
    run = WT / 'experiments/runs' / run_id
    req = json.loads((run / 'request.json').read_text()) if (run / 'request.json').exists() else {}
    src = sorted((run / 'source').rglob('variants/*.py'))
    assert len(src) == 1, src
    path = src[0]
    fit = json.loads((run / f'folds/{fold}/fit.json').read_text())
    expect = json.loads((run / 'outcome.json').read_text())['folds'][fold - 1]['metrics']['pnl']
    base = type(load_strategy_from_file(path))

    class Instr(base):
        def __init__(self):
            super().__init__()
            self.COEF = tuple(fit['coef'])
            self.INTERCEPT = fit['intercept']
            self.r_cb = array('d')
            self.r_fill = array('d')

        def on_order_book_change(self, snapshot, trades):
            super().on_order_book_change(snapshot, trades)
            b = a = bq = aq = 0
            for o in snapshot.bids:
                if o.owner == 'market':
                    if b == 0:
                        b = o.price
                    if o.price == b:
                        bq += o.quantity
                    else:
                        break
            for o in snapshot.asks:
                if o.owner == 'market':
                    if a == 0:
                        a = o.price
                    if o.price == a:
                        aq += o.quantity
                    else:
                        break
            ob = oa = 0
            for o in self.orders.values():
                if o[4] == 8 or o[4] == 9 or o[3] == 2:
                    continue
                if o[0] > 0:
                    ob = max(ob, o[1])
                elif oa == 0 or o[1] < oa:
                    oa = o[1]
            vs = self.vsum if self.__dict__.get('VOL_HI', base.__dict__.get('VOL_HI', 0)) else NAN
            self.r_cb.extend((snapshot.timestamp_us, b, a, bq, aq, self.inv, vs, ob, oa))

        def on_private_order_update(self, event):
            o = self.orders.get(event.order_id)
            if o is not None and event.filled_quantity and event.fill_price is not None:
                self.r_fill.extend((float(event.order_id.lstrip("u")), event.timestamp_us, o[0], event.fill_price,
                                    event.filled_quantity, o[4], self.inv, self.pred))
            super().on_private_order_update(event)

    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    s = Instr()
    r = ExchangeSimulator(s, config(trade_log_path=out / 'trades.csv')).run(DATA, start_us=lo, end_us=hi)
    assert abs(r.pnl - expect) < 1e-6, (r.pnl, expect)
    np.save(out / 'cb.npy', np.frombuffer(s.r_cb, dtype=np.float64).reshape(-1, 9))
    np.save(out / 'fills.npy', np.frombuffer(s.r_fill, dtype=np.float64).reshape(-1, 8))
    (out / 'meta.json').write_text(json.dumps({
        'run_id': run_id, 'fold': fold, 'window': [lo, hi], 'pnl': r.pnl, 'expected_pnl': expect,
        'traded_volume': r.traded_volume, 'strategy': str(path.relative_to(WT)),
        'strategy_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'fit_sha256': hashlib.sha256((run / f'folds/{fold}/fit.json').read_bytes()).hexdigest(),
        'backend': ExchangeSimulator.__module__, 'request_keys': sorted(req)}, indent=1))
    print(json.dumps({'run': run_id, 'fold': fold, 'pnl': r.pnl, 'ok': True}), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
