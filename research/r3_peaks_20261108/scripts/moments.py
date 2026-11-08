"""Order-book data for the moments viewer (moments.html): full L3 book around important R3-train moments.

uv run python research/r3_peaks_20261108/scripts/moments.py <train.csv> <c003_log_dir> <out.json|out.html>

Moments = K10 jumps where C003 lost or made the most (scorecard per-event PnL) plus every hidden far-insert cluster.
Per moment: initial levels in a price band, per-event level deltas (market book only, full depth incl. orders the
20-tick feed hides), best bid/ask, market trades, row classification, and C003's own orders, fills and inventory
from its continuous replay log. Train rows only (t < 3600 s). Diagnostic, not strategy evidence.
"""
import collections
import csv
import heapq
import json
import sys
from pathlib import Path

CAT = Path('research/r3_peaks_20261108/catalog')
PRE_US, POST_US = 3_000_000, 5_000_000
KINDS = ['vis_ins', 'deep_ins', 'traded', 'ioc_miss', 'cancel_vis', 'cancel_hid', 'cancel_none']


def pick_moments():
    ev = json.loads((CAT / 'events_K10.json').read_text())
    sc = json.loads((CAT / 'scorecard.json').read_text())['K10_core']['models']
    per3, per6 = sc['C003']['per_event'], sc['C006']['per_event']
    order = sorted(range(len(ev)), key=lambda i: per3[i])
    chosen = order[:12] + order[-6:]
    out = []
    for i in chosen:
        e = ev[i]
        out.append(dict(t0=e['t0_s'], dir=e['dir'], move=e['move_ticks'], vacuum=e['vacuum'],
                        pnl_c003=per3[i], pnl_c006=per6[i], tags=[]))
    return out


def main(train, logdir, out):
    rows = []
    with open(train) as f:
        next(f)
        for line in f:
            tt, op, oid, sd, vol, pr, life = line.rstrip('\n').split(',')
            rows.append((round(float(tt) * 1e6), op == 'Insert', oid, sd == 'B', int(vol) if vol else 0,
                         int(pr) if pr else 0, life == 'F'))
    moments = pick_moments()
    # hidden far-insert clusters (first deep insert per 1 s) are added in the first pass below
    orders = {}
    lv = {True: collections.defaultdict(int), False: collections.defaultdict(int)}
    fifo = {True: collections.defaultdict(collections.deque), False: collections.defaultdict(collections.deque)}
    heaps = {True: [], False: []}
    ins_us = set(r[0] for r in rows if r[1])

    def best(s):
        h = heaps[s]
        while h:
            p = -h[0] if s else h[0]
            if lv[s].get(p, 0) > 0:
                return p
            heapq.heappop(h)
        return None

    def step(r, touched, trades):
        t, isins, oid, s, vol, p, ioc = r
        if isins:
            rem = vol; opp = not s; traded = False
            while rem > 0:
                bp = best(opp)
                if bp is None or (s and bp > p) or ((not s) and bp < p):
                    break
                dq = fifo[opp][bp]
                while rem > 0 and dq:
                    o = orders.get(dq[0])
                    if o is None:
                        dq.popleft(); continue
                    x = min(o[2], rem); o[2] -= x; rem -= x; lv[opp][bp] -= x; traded = True
                    touched.add(bp); trades.append((bp, x, 1 if s else -1))
                    if o[2] == 0:
                        orders.pop(dq.popleft())
            own = best(s)
            if rem > 0 and not ioc:
                orders[oid] = [s, p, rem]
                if lv[s][p] <= 0:
                    heapq.heappush(heaps[s], -p if s else p)
                lv[s][p] += rem; fifo[s][p].append(oid); touched.add(p)
                beh = (own - p if s else p - own) if own is not None else 0
                return ('traded' if traded else ('deep_ins' if own is not None and beh >= 20 else 'vis_ins')), (1 if s else -1)
            return ('traded' if traded else 'ioc_miss'), (1 if s else -1)
        o = orders.pop(oid, None)
        if o is None:
            return 'cancel_none', 0
        bs = best(o[0]); vis = bs is not None and abs(bs - o[1]) < 20
        lv[o[0]][o[1]] -= o[2]; touched.add(o[1])
        return ('cancel_vis' if vis else 'cancel_hid'), (1 if o[0] else -1)

    # pass 1: hidden-insert clusters and mid path (needs the book, so replay once without recording)
    mids = []
    deep = []
    for r in rows:
        k, _ = step(r, set(), [])
        b, a = best(True), best(False)
        if b is not None and a is not None and a > b:
            mids.append((r[0], (a + b) / 2))
        if k == 'deep_ins':
            deep.append((r[0], -1 if r[3] else 1))
    last = -10**12
    for t, d in deep:
        if t - last > 1_000_000:
            hit = [m for m in moments if abs(m['t0'] * 1e6 - t) < 3_000_000]
            if hit:
                hit[0]['tags'].append('hidden insert')
            else:
                moments.append(dict(t0=t / 1e6, dir=d, move=None, vacuum=None, pnl_c003=None, pnl_c006=None,
                                    tags=['hidden insert']))
        last = t
    moments.sort(key=lambda m: m['t0'])
    import bisect
    mt = [m[0] for m in mids]
    for m in moments:
        a = bisect.bisect_left(mt, m['t0'] * 1e6 - PRE_US); b = bisect.bisect_right(mt, m['t0'] * 1e6 + POST_US)
        seg = [x[1] for x in mids[a:b]] or [10000]
        m['p_lo'] = int(min(seg)) - 25; m['p_hi'] = int(max(seg)) + 26
        if m['p_hi'] - m['p_lo'] > 180:
            c = int(mids[bisect.bisect_left(mt, m['t0'] * 1e6)][1]) if a < b else 10000
            m['p_lo'], m['p_hi'] = c - 90, c + 90
        m['start'] = round(m['t0'] * 1e6) - PRE_US; m['end'] = round(m['t0'] * 1e6) + POST_US
        m.update(ev=dict(t=[], k=[], s=[], p=[], q=[], ladder=[]), init=None, d=[], bb=[], ba=[], tr=[])

    # pass 2: record windows
    for s in (True, False):
        lv[s].clear(); fifo[s].clear(); heaps[s].clear()
    orders.clear()
    nxt = 0
    active = []
    for r in rows:
        t = r[0]
        while nxt < len(moments) and moments[nxt]['start'] <= t:
            m = moments[nxt]
            m['init'] = [[p, lv[True][p] if lv[True][p] > 0 else -lv[False][p]]
                         for p in range(m['p_lo'], m['p_hi'])
                         if lv[True].get(p, 0) > 0 or lv[False].get(p, 0) > 0]
            b, a = best(True), best(False)
            m['bb0'], m['ba0'] = b or 0, a or 0
            active.append(m); nxt += 1
        touched = set(); trades = []
        k, sd = step(r, touched, trades)
        if not active:
            continue
        b, a = best(True) or 0, best(False) or 0
        for m in list(active):
            if t > m['end']:
                active.remove(m); continue
            i = len(m['ev']['t'])
            e = m['ev']
            e['t'].append(round((t - m['t0'] * 1e6) / 1000, 3)); e['k'].append(KINDS.index(k))
            e['s'].append(sd)
            e['p'].append(r[5]); e['q'].append(r[4])
            e['ladder'].append(1 if r[1] and (t - 2000 in ins_us or t + 2000 in ins_us) else 0)
            for p in touched:
                if m['p_lo'] <= p < m['p_hi']:
                    m['d'].append([i, p, lv[True][p] if lv[True].get(p, 0) > 0 else -lv[False].get(p, 0)])
            m['bb'].append(b); m['ba'].append(a)
            for p, x, sg in trades:
                m['tr'].append([e['t'][-1], p, x, sg])
    # C003 own orders / fills / inventory from the replay log
    fills = []
    with open(Path(logdir) / 'trades.csv') as f:
        for x in csv.DictReader(f):
            if x['maker_owner'] == 'user' or x['taker_owner'] == 'user':
                passive = x['maker_owner'] == 'user'
                buy = (x['taker_side'] == 'A') if passive else (x['taker_side'] == 'B')
                fills.append((int(x['timestamp_us']), int(x['price']), int(x['quantity']), 1 if buy else -1,
                              1 if passive else 0, x['maker_order_id'] if passive else x['taker_order_id']))
    live = {}
    spans = []
    remaining = collections.defaultdict(int)
    fills_by_oid = collections.defaultdict(list)
    for f_ in fills:
        fills_by_oid[f_[5]].append(f_)
    with open(Path(logdir) / 'events.csv') as f:
        for x in csv.DictReader(f):
            if x['source'] != 'user':
                continue
            if x['operation'] == 'add':
                live[x['order_id']] = (int(x['timestamp_us']), 1 if x['side'] == 'B' else -1, int(x['price']),
                                       int(x['quantity']))
                remaining[x['order_id']] = int(x['quantity'])
            elif x['operation'] == 'cancel' and x['order_id'] in live:
                st = live.pop(x['order_id']); spans.append((st[0], int(x['timestamp_us']), st[2], st[1], st[3]))
    for oid, st in live.items():  # fully filled orders: end at last fill
        fl = fills_by_oid.get(oid)
        spans.append((st[0], fl[-1][0] if fl else st[0], st[2], st[1], st[3]))
    inv = 0; cash = 0
    cum = []
    for f_ in fills:
        inv += f_[3] * f_[2]; cash -= f_[3] * f_[2] * f_[1]
        cum.append((f_[0], inv, cash))
    for m in moments:
        t0 = m['t0'] * 1e6
        m['us'] = [[round((f_[0] - t0) / 1000, 3), f_[1], f_[2], f_[3], f_[4]] for f_ in fills
                   if m['start'] <= f_[0] <= m['end']]
        m['uo'] = [[round((a - t0) / 1000, 3), round((b - t0) / 1000, 3), p, s, q] for a, b, p, s, q in spans
                   if b >= m['start'] and a <= m['end'] and m['p_lo'] <= p < m['p_hi']]
        before = [c for c in cum if c[0] < m['start']]
        m['inv0'] = before[-1][1] if before else 0
        m['cash0'] = before[-1][2] if before else 0
        for key in ('start', 'end'):
            m.pop(key)
    data = json.dumps(dict(pre_ms=PRE_US / 1000, post_ms=POST_US / 1000, kinds=KINDS, moments=moments),
                      separators=(',', ':'))
    if out.endswith('.html'):  # self-contained viewer: template with the data inlined
        tpl = (Path(__file__).parent.parent / 'viewer' / 'moments.template.html').read_text()
        data = tpl.replace('__DATA__', data.replace('</', '<\\/'))
    Path(out).write_text(data)
    print(len(moments), 'moments ->', out, Path(out).stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main(*sys.argv[1:])
