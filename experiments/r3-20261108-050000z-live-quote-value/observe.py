"""Record native public-only book features over locked Round 3 train."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from book_state import LiveQuotes
from experiment_tools.attribution import resolve_attribution
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

DATA = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--end', type=int, default=3600)
    parser.add_argument('--output', type=Path, default=HERE/'observations.npz')
    args = parser.parse_args()
    assert 0 < args.end <= 3600 and not args.output.exists()
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    data = ROOT / 'data/snapshots' / (DATA + '.csv')
    assert hashlib.sha256(data.read_bytes()).hexdigest() == DATA
    strategy = load_strategy_from_file(HERE / 'baseline.py')
    for name in ('_side', '_take', '_unwind', '_flat'):
        setattr(strategy, name, lambda *args: None)
    detector = LiveQuotes()
    original = strategy.on_order_book_change
    rows = []
    last_bucket = -1

    def callback(snapshot, trades):
        nonlocal last_bucket
        values = detector.update(snapshot, trades)
        original(snapshot, trades)
        bucket = snapshot.timestamp_us // 100_000
        if bucket != last_bucket:
            rows.append((snapshot.timestamp_us, *values, strategy.pred, strategy.fv_signal, strategy.r3_signal))
            last_bucket = bucket

    strategy.on_order_book_change = callback
    config = SimulationConfig(public_depth=20, order_accept_delay_ms=5, max_position=100,
                              max_potential_position=1000, position_breach_penalty_per_second=10000.)
    attr = resolve_attribution(ROOT).model_dump()
    print('attribution:', attr, flush=True)
    started = time.monotonic()
    result = ExchangeSimulator(strategy, config).run(data, start_us=1095, end_us=args.end*1_000_000)
    assert result.fills == 0 and result.pnl == 0
    import numpy as np
    a = np.asarray(rows)
    columns = ['timestamp_us', 'survivor_center', 'survivor_count_imb', 'fresh_center',
               'survivor_minus_fresh', 'parent_pred', 'parent_fv', 'parent_r3']
    np.savez_compressed(args.output, **{c:a[:,i] for i,c in enumerate(columns)})
    metadata = {'dataset':DATA, 'end_us':args.end*1_000_000, 'scope':'train-only public callbacks',
        'samples':len(a), 'runtime_seconds':time.monotonic()-started, 'attribution':attr,
        'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (HERE/'baseline.py', HERE/'book_state.py', HERE/'observe.py')},
        'artifact_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest()}
    args.output.with_suffix('.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(metadata),flush=True)


if __name__ == '__main__':
    main()
