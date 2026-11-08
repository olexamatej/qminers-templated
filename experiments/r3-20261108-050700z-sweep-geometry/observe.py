"""Record only Round 3 train public book geometry; sends no orders."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
from book_state import geometry
from experiment_tools.attribution import resolve_attribution
from simulator.strategy import BaseStrategy
from simulator.simulator import ExchangeSimulator, SimulationConfig


class Observer(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.bucket = -1

    def on_order_book_change(self, snapshot, trades):
        bucket = snapshot.timestamp_us // 100_000
        if bucket != self.bucket:
            self.rows.append((snapshot.timestamp_us, *geometry(snapshot)))
            self.bucket = bucket


if __name__ == '__main__':
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert not (HERE/'observations.npz').exists()
    data_id = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
    data = ROOT/'data/snapshots'/f'{data_id}.csv'
    assert hashlib.sha256(data.read_bytes()).hexdigest() == data_id
    attr = resolve_attribution(ROOT).model_dump()
    print('attribution:', attr, flush=True)
    strategy = Observer()
    result = ExchangeSimulator(strategy, SimulationConfig(public_depth=20,
        order_accept_delay_ms=5, max_position=100, max_potential_position=1000,
        position_breach_penalty_per_second=10000.)).run(data, start_us=1095, end_us=3_600_000_000)
    assert result.pnl == 0 and result.fills == 0
    a = np.asarray(strategy.rows)
    names = ['timestamp_us', 'sweep1000', 'sweep100', 'missing1000', 'deep_imbalance']
    np.savez_compressed(HERE/'observations.npz', **{k:a[:,i] for i,k in enumerate(names)})
    meta = {'attribution':attr, 'dataset':data_id, 'window_us':[1095,3_600_000_000],
            'samples':len(a), 'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
              for p in (HERE/'book_state.py', HERE/'observe.py')},
            'artifact_sha256':hashlib.sha256((HERE/'observations.npz').read_bytes()).hexdigest()}
    (HERE/'observations.json').write_text(json.dumps(meta, indent=2)+'\n')
    print(json.dumps(meta), flush=True)
