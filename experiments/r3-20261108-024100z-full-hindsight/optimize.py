"""Fit full Round 3 hindsight IOC schedules; score only actual engine results."""
import argparse
import gc
import json
import pickle
import runpy
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiment_tools.attribution import resolve_attribution
from max_gain import CONFIG, TAKER, forward_plan, replay_tape, sha256
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

PARENT = runpy.run_path(str(ROOT / 'archive/round2/experiments/r2-20261107-210700z-oracle-ioc/optimize.py'))
DATA_HASH = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
CACHE = Path('/tmp/r3-full-hindsight-tape-' + DATA_HASH + '.pkl')


def depth(orders):
    levels = {}
    for order in orders:
        if order.owner == 'market':
            levels[order.price] = levels.get(order.price, 0) + order.quantity
    result, total = [], 0
    for price, quantity in levels.items():
        result.append((price, quantity))
        total += quantity
        if total >= 2000 or len(result) >= 12:
            break
    return result


def conditional_books(reference, tape, data):
    wanted = {i - 1: j for j, (i, *_) in enumerate(tape['taker_slots'])}
    books = [None] * len(wanted)
    policy = load_strategy_from_file(reference)
    public = policy.on_order_book_change
    index, last = -1, None

    def observe(snapshot, trades):
        nonlocal index, last
        index += 1
        if index in wanted:
            books[wanted[index]] = (depth(snapshot.bids), depth(snapshot.asks))
        last = snapshot
        public(snapshot, trades)

    policy.on_order_book_change = observe
    result = ExchangeSimulator(policy, SimulationConfig(**CONFIG)).run(data)
    assert all(book is not None for book in books)
    assert index + 1 == len(tape['T'])
    final = dict(bids=depth(last.bids), asks=depth(last.asks), last_trade=result.mark_price)
    ops = [(2 * i, TAKER, (callback, *books[j]))
           for j, (i, callback, *_) in enumerate(tape['taker_slots'])]
    policy._ctx = None
    return ops, final, result.model_dump(mode='json')


def export(schedule, path):
    PARENT['export'](schedule, path)
    path.write_text(path.read_text().replace('Round 2', 'Round 3').replace('Round2HindsightIOC', 'Round3HindsightIOC'))
    assert path.stat().st_size <= 1024 * 1024


def self_check():
    from types import SimpleNamespace
    book = [SimpleNamespace(owner='market', price=10, quantity=2),
            SimpleNamespace(owner='user', price=10, quantity=100),
            SimpleNamespace(owner='market', price=10, quantity=3),
            SimpleNamespace(owner='market', price=9, quantity=2000)]
    assert depth(book) == [(10, 5), (9, 2000)]
    PARENT['self_check']()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--phase', required=True)
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--bands', type=int, nargs='+', default=[1000])
    parser.add_argument('--weights', type=float, nargs='+', default=[1, 1.5, 2])
    args = parser.parse_args()
    self_check()
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert sha256(args.data) == DATA_HASH
    assert all(1 <= band <= 1000 for band in args.bands)
    assert all(0 < weight < 100 for weight in args.weights)
    attribution = resolve_attribution(ROOT).model_dump()
    out = Path(__file__).parent / args.phase
    out.mkdir(exist_ok=False)
    request = dict(command=sys.argv, config=CONFIG, data_sha256=DATA_HASH,
                   attribution=attribution, script_sha256=sha256(Path(__file__)),
                   commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                   sources={p: sha256(ROOT / p) for p in ('max_gain.py', 'simulator/simulator.py',
                       'simulator/models.py', 'simulator/strategy.py',
                       'archive/round2/experiments/r2-20261107-210700z-oracle-ioc/optimize.py')})
    (out / 'request.json').write_text(json.dumps(request, indent=2) + '\n')
    if CACHE.exists():
        with CACHE.open('rb') as stream:
            tape = pickle.load(stream)
    else:
        print('Reconstructing full Round 3 market tape', flush=True)
        tape = replay_tape(args.data)
        with CACHE.open('wb') as stream:
            pickle.dump(tape, stream)
    if args.reference:
        ops, final, baseline = conditional_books(args.reference, tape, args.data)
        (out / 'reference.json').write_text(json.dumps(dict(source=str(args.reference),
            sha256=sha256(args.reference), result=baseline), indent=2) + '\n')
        print('Reference PnL', baseline['pnl'], flush=True)
    else:
        ops = [(2 * i, TAKER, (c, bids, asks)) for i, c, bids, asks in tape['taker_slots']]
        final = tape['final']
    print(len(ops), 'IOC opportunities', flush=True)
    for band in args.bands:
        for weight in args.weights:
            if band <= 100 and weight != args.weights[0]:
                continue
            gc.collect()
            start = time.monotonic()
            target = out / f'band-{band}-p{weight:g}'
            target.mkdir()
            try:
                store = PARENT['backward_ioc'](ops, final, tape['T'], band, penalty_multiplier=weight)
                plan, alternatives = forward_plan(ops, store, band)
                policy = PARENT['RecordedOracle'](ops, store, tape['T'], band, plan, alternatives)
                result = ExchangeSimulator(policy, SimulationConfig(**CONFIG)).run(args.data)
                assert result.inventory == policy.inv
                source = target / 'strategy.py'
                export(policy.schedule, source)
                standalone = load_strategy_from_file(source)
                check = ExchangeSimulator(standalone, SimulationConfig(**CONFIG)).run(args.data)
                assert check.model_dump() == result.model_dump(), (check, result)
                row = dict(band=band, weight=weight, result=result.model_dump(mode='json'),
                           planning_value=float(store[0][band]), schedule_orders=len(policy.schedule),
                           strategy_sha256=sha256(source), standalone_exact_parity=True,
                           elapsed_seconds=time.monotonic() - start)
                (target / 'result.json').write_text(json.dumps(row, indent=2) + '\n')
                print(json.dumps(row), flush=True)
                policy._ctx = standalone._ctx = None
                del policy, standalone, store
                gc.collect()
            except Exception as error:
                (target / 'outcome.json').write_text(json.dumps(dict(error=repr(error),
                    elapsed_seconds=time.monotonic() - start), indent=2) + '\n')
                raise


if __name__ == '__main__':
    main()
