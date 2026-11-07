"""Market-structure probe for the queue-value maker (research tool, not a submitted strategy).

Replays the Round 2 train tape with the native engine and a passive probe that always joins both market
touches with a small order. For every quoting attempt it records the FIFO queue position (lots ahead of our
order at its price) at send time and how the attempt ended (first fill vs price moved away before any fill),
plus mid markouts after fills aggregated by queue-ahead bucket. Used to calibrate the EV model constants.

usage: probe.py <data.csv> <out.json> [start_us end_us] [size]
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import simulator.strategy as _s
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig

_BUY, _SELL, _LIMIT = Side.BUY, Side.SELL, OrderType.LIMIT
_AHEAD_EDGES = (0, 25, 50, 100, 150, 200, 300, 450, 700, 1100, 1700, 10**9)
_HORIZONS = (100_000, 500_000, 1_000_000, 5_000_000, 30_000_000)


def ahead_bucket(a):
    for i, e in enumerate(_AHEAD_EDGES):
        if a < e:
            return i
    return len(_AHEAD_EDGES) - 1


def _ttfb(ttf_us):
    """Time-to-fill bucket (negative marker -10-x so it is distinguishable from queue buckets)."""
    s = ttf_us / 1e6
    if s < 0.5:
        return 0
    if s < 2:
        return 1
    if s < 10:
        return 2
    return 3


def level_state(book, price):
    """Return (market qty at price, lots ahead of our first order there or None, total qty)."""
    qty = 0
    run = 0
    ahead = None
    total = 0
    for o in book:
        if o.price != price:
            break
        total += o.quantity
        if o.owner == 'market':
            qty += o.quantity
            run += o.quantity
        elif ahead is None:
            ahead = run
    return qty, ahead, total


class Probe(_s.BaseStrategy):
    SIZE = 100

    def __init__(self):
        super().__init__()
        self.inv = 0
        self.orders = {}            # oid -> {sign, price, ahead0, send_us, mid_send, fills}
        self.attempts = []          # (sign, bucket, filled01, dt_us, ahead0, mid_change)
        self.markouts = defaultdict(float)
        self.markout_n = defaultdict(int)
        self.due = []               # (due_us, sign, mid_at_fill, bucket, horizon)
        self.level = {}             # (sign, price) -> [market_qty, ts]
        self.ep = {}                # sign -> [price, ts0, qty0, trade_depl, cancel_depl]
        self.episodes = []
        self.stats = defaultdict(int)
        self.b1 = self.a1 = 0
        self.mid = 0.0

    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        bids, asks = snapshot.bids, snapshot.asks
        b1 = next((o.price for o in bids if o.owner == 'market'), 0)
        a1 = next((o.price for o in asks if o.owner == 'market'), 0)
        if not b1 or not a1:
            return
        self.b1, self.a1 = b1, a1
        self.mid = (a1 + b1) * 0.5

        keep = []
        for d in self.due:
            if d[0] <= now:
                key = (d[1], d[3], d[4])
                self.markouts[key] += d[1] * (self.mid - d[2])
                self.markout_n[key] += 1
            else:
                keep.append(d)
        self.due = keep

        tvol = defaultdict(int)
        for t in trades:
            tvol[(1 if t.book_side == 'bid' else -1, t.price)] += t.quantity

        st = {}
        for sign, book, p in ((1, bids, b1), (-1, asks, a1)):
            mq, ahead, total = level_state(book, p)
            st[sign] = (mq, ahead, total)
            key = (sign, p)
            prev = self.level.get(key)
            if prev is None:
                old = self.ep.get(sign)
                if old is not None:
                    self.episodes.append((now - old[1], old[2], old[3], old[4]))
                    self.ep.pop(sign)
                self.level[key] = [mq, now]
                self.ep[sign] = [p, now, mq, 0, 0]
            else:
                dq = prev[0] - mq
                tv = tvol.get(key, 0)
                td = min(dq, tv) if dq > 0 else 0
                e = self.ep.get(sign)
                if e is not None and e[0] == p and dq > 0:
                    e[3] += td
                    e[4] += dq - td
                prev[0] = mq
                prev[1] = now
                if dq < 0:
                    self.stats['level_replenish'] += 1
            if len(self.level) > 3000:
                self.level.clear()

        # attempts left behind by the price
        for oid, o in list(self.orders.items()):
            if o.get('cancel') or o['fills']:
                continue
            tp = self.b1 if o['sign'] > 0 else self.a1
            if tp != o['price']:
                self.attempts.append((o['sign'], ahead_bucket(o['ahead0']), 0, now - o['send_us'],
                                      o['ahead0'], o['sign'] * (self.mid - o['mid_send'])))
                self.stats['moved'] += 1
                self.cancel_order(oid)
                o['cancel'] = 1

        # join both market touches (guarded so the probe itself never breaches the +-100 band)
        for sign, book in ((1, bids), (-1, asks)):
            if any(o['sign'] == sign and not o.get('cancel') for o in self.orders.values()):
                continue
            if sign * self.inv + self.SIZE > 95:
                continue
            p = self.b1 if sign > 0 else self.a1
            mq, _, total = level_state(book, p)
            oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=p,
                                               quantity=self.SIZE, order_type=_LIMIT))
            self.orders[oid] = {'sign': sign, 'price': p, 'ahead0': total, 'send_us': now,
                                'mid_send': self.mid, 'fills': 0}
            self.stats['sent'] += 1

    def on_private_order_update(self, event):
        oid = event.order_id
        o = self.orders.get(oid)
        if o is None:
            return
        s = event.status
        if s in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            q = event.filled_quantity
            o['fills'] += q
            self.inv += o['sign'] * q
            if o['fills'] == q:      # first fill on this order
                b = ahead_bucket(o['ahead0'])
                ttf = event.timestamp_us - o['send_us']
                self.attempts.append((o['sign'], b, 1, ttf,
                                      o['ahead0'], o['sign'] * (self.mid - o['mid_send'])))
                self.stats['filled'] += 1
                for h in (-1,) + _HORIZONS:
                    self.due.append((event.timestamp_us + h, o['sign'], self.mid, b, h))
                    self.due.append((event.timestamp_us + h, o['sign'], self.mid, -10 - _ttfb(ttf), h))
            if s is OrderStatus.FILLED:
                self.orders.pop(oid, None)
        elif s in (OrderStatus.CANCELED, OrderStatus.REJECTED):
            self.orders.pop(oid, None)


def main():
    data, outp = sys.argv[1], sys.argv[2]
    start = int(sys.argv[3]) if len(sys.argv) > 3 else 67
    end = int(sys.argv[4]) if len(sys.argv) > 4 else 3_600_000_000
    size = int(sys.argv[5]) if len(sys.argv) > 5 else 100
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    cfg = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                           max_potential_position=1000, position_breach_penalty_per_second=10000.)
    strat = Probe()
    strat.SIZE = size
    eng = ExchangeSimulator(strat, cfg)
    res = eng.run(Path(data), start_us=start, end_us=end)

    att = defaultdict(lambda: [0, 0, 0, 0, 0, 0.0])   # [attempts, filled, sum_ttf_us, moved, sum_ttm_us, sum_midchg]
    for sign, b, filled, dt, a0, dmid in strat.attempts:
        for key in (('all', b), (sign, b), ('all', -1)):
            r = att[key]
            r[0] += 1
            if filled:
                r[1] += 1
                r[2] += dt
                r[5] += dmid
            else:
                r[3] += 1
                r[4] += dt
    eps = strat.episodes
    ep_sum = [len(eps), sum(e[0] for e in eps), sum(e[1] for e in eps), sum(e[2] for e in eps),
              sum(e[3] for e in eps)]
    out = {'result': res.model_dump(mode='json'), 'stats': dict(strat.stats), 'size': size,
           'window': [start, end], 'ahead_edges': list(_AHEAD_EDGES),
           'attempts_by_bucket': {str(k): v for k, v in sorted(att.items(), key=lambda x: str(x[0]))},
           'markout_sum_ticks': {str(k): v for k, v in strat.markouts.items()},
           'markout_n': {str(k): v for k, v in strat.markout_n.items()},
           'episodes_total': ep_sum, 'episodes_sample': eps[:20000]}
    Path(outp).write_text(json.dumps(out, default=str))
    print(json.dumps({'result': out['result'], 'stats': out['stats'], 'episodes_total': ep_sum}))
    for k in sorted(att, key=lambda x: (str(x[0]), x[1])):
        r = att[k]
        print(k, 'att', r[0], 'fill%', round(100 * r[1] / max(1, r[0]), 1),
              'mean_ttf_s', round(r[2] / max(1, r[1]) / 1e6, 3),
              'mean_move_away_s', round(r[4] / max(1, r[3]) / 1e6, 3))
    print('markouts (sign,bucket,horizon_us): ticks/fill')
    for k in sorted(strat.markout_n, key=str):
        n = strat.markout_n[k]
        print(' ', k, n, round(strat.markouts[k] / max(1, n), 4))


if __name__ == '__main__':
    main()
