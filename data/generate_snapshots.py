#!/usr/bin/env python3
"""Reconstruct FIFO L2 snapshots and augment train-only CSV/CSV.GZ input.

Outputs real_train_snapshots.csv.gz, synthetic_train_snapshots.csv.gz and
generation_report.json. These are ML samples, NOT simulator event tapes.
F means IOC in Qminers; --f-mode fok is available for other input conventions.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import heapq
import json
import math
import random
from collections import deque
from pathlib import Path


def open_text(path, mode):
    opener = gzip.open if str(path).endswith('.gz') else open
    return opener(path, mode, encoding='utf-8', newline='')


class OrderBook:
    """Price/time matching; queue entries retain identity across ID reuse."""

    def __init__(self, f_mode='ioc'):
        if f_mode not in ('ioc', 'fok'):
            raise ValueError('f_mode must be ioc or fok')
        self.orders = {}
        self.queues = {'B': {}, 'A': {}}
        self.volumes = {'B': {}, 'A': {}}
        self.counts = {'B': {}, 'A': {}}
        self.heaps = {'B': [], 'A': []}
        self.f_mode = f_mode
        self.stats = dict.fromkeys((
            'inserts', 'cancels', 'unknown_cancel', 'fills', 'matched_volume',
            'f_inserts', 'duplicate_order_id',
        ), 0)

    @staticmethod
    def _heap_price(side, price):
        return -price if side == 'B' else price

    def best(self, side):
        heap, volumes = self.heaps[side], self.volumes[side]
        while heap:
            price = -heap[0] if side == 'B' else heap[0]
            if price in volumes:
                if len(heap) > 5000 and len(heap) > 12 * len(volumes):
                    heap[:] = [self._heap_price(side, p) for p in volumes]
                    heapq.heapify(heap)
                return price
            heapq.heappop(heap)
        return None

    def _remove_level_if_empty(self, side, price):
        if self.volumes[side].get(price, 0) == 0:
            for mapping in (self.volumes, self.counts, self.queues):
                mapping[side].pop(price, None)

    def cancel(self, oid):
        self.stats['cancels'] += 1
        order = self.orders.pop(oid, None)
        if order is None:
            self.stats['unknown_cancel'] += 1
            return
        side, price, remaining = order
        self.volumes[side][price] -= remaining
        self.counts[side][price] -= 1
        self._remove_level_if_empty(side, price)

    def _fillable(self, side, limit, quantity):
        opposite = 'A' if side == 'B' else 'B'
        return sum(v for p, v in self.volumes[opposite].items()
                   if (p <= limit if side == 'B' else p >= limit)) >= quantity

    def insert(self, oid, side, price, volume, lifespan):
        self.stats['inserts'] += 1
        self.stats['f_inserts'] += lifespan == 'F'
        if oid in self.orders:
            self.stats['duplicate_order_id'] += 1
            raise ValueError(f'Duplicate live OrderId={oid}')
        if volume <= 0:
            raise ValueError('Insert volume must be positive')
        if lifespan == 'F' and self.f_mode == 'fok' and not self._fillable(side, price, volume):
            return
        opposite = 'A' if side == 'B' else 'B'
        while volume > 0:
            best = self.best(opposite)
            if best is None or (price < best if side == 'B' else price > best):
                break
            queue = self.queues[opposite][best]
            while queue and self.orders.get(queue[0][0]) is not queue[0][1]:
                queue.popleft()
            if not queue:
                raise RuntimeError(f'Volume at {opposite} {best} without live order')
            resting_id, resting = queue[0]
            traded = min(volume, resting[2])
            self.stats['matched_volume'] += traded
            self.stats['fills'] += 1
            volume -= traded
            resting[2] -= traded
            self.volumes[opposite][best] -= traded
            if resting[2] == 0:
                queue.popleft()
                self.orders.pop(resting_id)
                self.counts[opposite][best] -= 1
            self._remove_level_if_empty(opposite, best)
        if volume > 0 and lifespan == 'G':
            if price not in self.queues[side]:
                self.queues[side][price] = deque()
                self.volumes[side][price] = self.counts[side][price] = 0
                heapq.heappush(self.heaps[side], self._heap_price(side, price))
            order = [side, price, volume]
            self.orders[oid] = order
            self.queues[side][price].append((oid, order))
            self.volumes[side][price] += volume
            self.counts[side][price] += 1

    def apply(self, row):
        oid = int(row['OrderId'])
        if row['Operation'] == 'Cancel':
            self.cancel(oid)
        elif row['Operation'] == 'Insert':
            if row['Side'] not in ('B', 'A') or row['Lifespan'] not in ('G', 'F'):
                raise ValueError('Unknown Side or Lifespan')
            self.insert(oid, row['Side'], int(row['Price']), int(row['Volume']), row['Lifespan'])
        else:
            raise ValueError(f"Unknown operation: {row['Operation']}")

    def snapshot(self, t, depth):
        bid, ask = self.best('B'), self.best('A')
        if bid is None or ask is None:
            return None
        out = {'time_s': round(t, 6), 'best_bid': bid, 'best_ask': ask}
        for i in range(depth):
            out[f'bid_vol_{i}'] = self.volumes['B'].get(bid - i, 0)
            out[f'ask_vol_{i}'] = self.volumes['A'].get(ask + i, 0)
            out[f'bid_n_{i}'] = self.counts['B'].get(bid - i, 0)
            out[f'ask_n_{i}'] = self.counts['A'].get(ask + i, 0)
        add_derived(out)
        return out


def add_derived(row):
    bid, ask = int(row['best_bid']), int(row['best_ask'])
    if bid >= ask:
        raise ValueError('Crossed book')
    bvol, avol = int(row['bid_vol_0']), int(row['ask_vol_0'])
    total = bvol + avol
    row['mid'] = (bid + ask) / 2
    row['spread'] = ask - bid
    row['top_imbalance'] = (bvol - avol) / total if total else 0.0
    row['microprice'] = (ask * bvol + bid * avol) / total if total else row['mid']


def extract_snapshots(path, train_end, interval, warmup, depth, f_mode):
    book, rows = OrderBook(f_mode), []
    step = math.ceil(max(warmup, interval) / interval)
    event_count, previous = 0, -math.inf
    with open_text(path, 'rt') as f:
        reader = csv.DictReader(f)
        required = {'Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f'Missing columns: {required - set(reader.fieldnames or [])}')
        for line, row in enumerate(reader, 2):
            t = float(row['Time'])
            if not math.isfinite(t) or t < 0 or t < previous:
                raise ValueError(f'Invalid or unsorted Time on CSV line {line}')
            previous = t
            # Strictly earlier events only, including when several share time t.
            while (next_t := round(step * interval, 6)) <= t and next_t < train_end:
                snapshot = book.snapshot(next_t, depth)
                if snapshot is not None:
                    rows.append(snapshot)
                step += 1
            if t >= train_end:
                break
            try:
                book.apply(row)
            except (ValueError, RuntimeError) as exc:
                raise ValueError(f'CSV line {line}: {exc}') from exc
            event_count += 1
    # Do not invent observations beyond the end of a short input file.
    return rows, book.stats, event_count


def feature_names(depth):
    names = ['best_bid', 'best_ask', 'mid', 'spread', 'microprice', 'top_imbalance']
    for i in range(depth):
        names.extend((f'bid_vol_{i}', f'ask_vol_{i}', f'bid_n_{i}', f'ask_n_{i}'))
    return names


def continuous_runs(rows, interval):
    start = 0
    for i in range(1, len(rows)):
        if not math.isclose(rows[i]['time_s'] - rows[i-1]['time_s'], interval,
                            rel_tol=0, abs_tol=1e-8):
            yield rows[start:i]
            start = i
    if rows:
        yield rows[start:]


def label_snapshots(rows, interval, horizon):
    steps = round(horizon / interval)
    if steps < 1 or not math.isclose(steps * interval, horizon, rel_tol=0, abs_tol=1e-8):
        raise ValueError('--horizon must be an integer multiple of --interval')
    result = []
    for run in continuous_runs(rows, interval):
        for i in range(len(run) - steps):
            row = dict(run[i])
            delta = run[i+steps]['mid'] - row['mid']
            row['future_mid_delta_ticks'] = delta
            row['future_direction'] = (delta > 0) - (delta < 0)
            result.append(row)
    return result


def write_rows(path, rows, cols):
    with open_text(path, 'wt') as f:
        writer = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)


def make_synthetic(real_rows, copies, block_samples, seed, mirror_prob, shift_ticks,
                   depth, interval=1.0):
    if not real_rows:
        raise ValueError('No real labeled snapshot rows')
    if block_samples < 1:
        raise ValueError('block_samples must be >= 1')
    rng = random.Random(seed)
    runs = list(continuous_runs(real_rows, interval))
    for copy_idx in range(copies):
        produced, episode = 0, 0
        while produced < len(real_rows):
            # Choose a source row uniformly, then stay within its continuous run.
            index = rng.randrange(len(real_rows))
            for run in runs:
                if index < len(run):
                    break
                index -= len(run)
            block = run[index:index + min(block_samples, len(real_rows) - produced)]
            mirrored = rng.random() < mirror_prob
            shift = rng.randint(-shift_ticks, shift_ticks)
            anchor_twice = int(block[0]['best_bid']) + int(block[0]['best_ask'])
            for k, src in enumerate(block):
                x = dict(src)
                x.update(origin='synthetic', episode_id=f'syn_{copy_idx+1:02d}_{episode:05d}',
                         episode_step=k, relative_time_s=round(src['time_s'] - block[0]['time_s'], 6),
                         source_time_s=src['time_s'], mirrored=int(mirrored), price_shift_ticks=shift)
                if mirrored:
                    x['best_bid'] = anchor_twice - int(src['best_ask']) + shift
                    x['best_ask'] = anchor_twice - int(src['best_bid']) + shift
                    for level in range(depth):
                        for name in ('vol', 'n'):
                            x[f'bid_{name}_{level}'] = src[f'ask_{name}_{level}']
                            x[f'ask_{name}_{level}'] = src[f'bid_{name}_{level}']
                    x['future_mid_delta_ticks'] = -src['future_mid_delta_ticks']
                    x['future_direction'] = -src['future_direction']
                else:
                    x['best_bid'] = int(src['best_bid']) + shift
                    x['best_ask'] = int(src['best_ask']) + shift
                add_derived(x)
                yield x
            produced += len(block)
            episode += 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input', type=Path, required=True, help='Source CSV or CSV.GZ')
    ap.add_argument('--out-dir', type=Path, default=Path('data/lob_synthetic'))
    ap.add_argument('--train-end', type=float, default=3600.0,
                    help='Exclusive cutoff (seconds); 3600 is the end of the locked Round 3 train')
    ap.add_argument('--warmup', type=float, default=60.0)
    ap.add_argument('--interval', type=float, default=1.0)
    ap.add_argument('--horizon', type=float, default=5.0)
    ap.add_argument('--depth', type=int, default=20, help='Tick offsets per side')
    ap.add_argument('--copies', type=int, default=3)
    ap.add_argument('--block-seconds', type=float, default=30.0)
    ap.add_argument('--shift-ticks', type=int, default=30)
    ap.add_argument('--mirror-prob', type=float, default=0.2)
    ap.add_argument('--f-mode', choices=['ioc', 'fok'], default='ioc')
    ap.add_argument('--seed', type=int, default=42)
    args = ap.parse_args(argv)
    times = (args.train_end, args.interval, args.horizon, args.block_seconds)
    if any(not math.isfinite(t) or t <= 0 for t in times):
        ap.error('time arguments must be finite and positive')
    if not math.isfinite(args.warmup) or args.warmup < 0:
        ap.error('--warmup must be finite and nonnegative')
    if args.interval < 1e-6 or not math.isclose(args.interval, round(args.interval, 6), rel_tol=0, abs_tol=1e-12):
        ap.error('--interval must be a whole number of microseconds')
    if args.depth < 1 or args.copies < 0 or args.shift_ticks < 0:
        ap.error('invalid size argument')
    if not 0 <= args.mirror_prob <= 1:
        ap.error('--mirror-prob must be in [0,1]')
    try:
        label_snapshots([], args.interval, args.horizon)
        print(f'Replaying {args.input} for t < {args.train_end}s, f_mode={args.f_mode}', flush=True)
        snapshots, stats, replayed = extract_snapshots(
            args.input, args.train_end, args.interval, args.warmup, args.depth, args.f_mode)
        real = label_snapshots(snapshots, args.interval, args.horizon)
        if not real:
            raise ValueError('No labeled snapshots: check warmup, horizon, cutoff and input duration')
    except (OSError, ValueError, RuntimeError) as exc:
        ap.error(str(exc))
    cols = ['origin', 'episode_id', 'episode_step', 'relative_time_s', 'source_time_s',
            'mirrored', 'price_shift_ticks'] + feature_names(args.depth) + [
                'future_mid_delta_ticks', 'future_direction']
    for episode, run in enumerate(continuous_runs(real, args.interval)):
        for step, row in enumerate(run):
            row.update(origin='real', episode_id=f'real_train_{episode:05d}', episode_step=step,
                       relative_time_s=round(row['time_s'] - run[0]['time_s'], 6),
                       source_time_s=row['time_s'], mirrored=0, price_shift_ticks=0)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    real_path = args.out_dir / 'real_train_snapshots.csv.gz'
    synth_path = args.out_dir / 'synthetic_train_snapshots.csv.gz'
    write_rows(real_path, real, cols)
    block_samples = max(1, round(args.block_seconds / args.interval))
    write_rows(synth_path, make_synthetic(real, args.copies, block_samples, args.seed,
               args.mirror_prob, args.shift_ticks, args.depth, args.interval), cols)
    report = {
        'source': str(args.input.resolve()), 'train_end_exclusive_s': args.train_end,
        'warmup_s': args.warmup, 'snapshot_interval_s': args.interval,
        'target_horizon_s': args.horizon, 'book_depth_tick_offsets_per_side': args.depth,
        'f_mode_assumed': args.f_mode, 'replayed_events': replayed, 'orderbook_stats': stats,
        'raw_snapshot_rows': len(snapshots), 'labeled_real_rows': len(real),
        'synthetic_rows': len(real) * args.copies, 'resample_block_samples': block_samples,
        'mirror_probability': args.mirror_prob, 'max_price_translation_ticks': args.shift_ticks,
        'random_seed': args.seed, 'snapshot_convention': 'events strictly before sample time',
        'warning': 'Not a valid event tape; mirroring assumes bid/ask symmetry. '
                   'No independent observations are created. Split before augmentation.',
    }
    report_path = args.out_dir / 'generation_report.json'
    report_path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2), flush=True)
    print(f'Wrote: {real_path} {synth_path} {report_path}', flush=True)


if __name__ == '__main__':
    main()
