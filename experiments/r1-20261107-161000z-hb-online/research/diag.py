"""Run the strategy on CV folds with per-fill diagnostics and save one npz per fold.

    uv run python <this> OUT_DIR '{"PARAM": value}' [folds e.g. 0,1,2,3,4]

Each fill row: ts, sign, price, qty, ahead, pred, inv_before, kind (sign*(target-touch); 9 unwind),
b1, a1 at the last snapshot. LOFO v3 coefficients per fold as in cv.py.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cv import CV, MAIN, STRATEGY  # noqa: E402

sys.path.insert(0, str(MAIN))


def run(args):
    k, out, params = args
    from simulator import main as cli
    from simulator.simulator import ExchangeSimulator, SimulationConfig
    sys.path.insert(0, str(MAIN / 'experiments' / 'r1-20261107-135000z-hybrid-mm' / 'research'))
    from harness import DATA, WINDOWS
    strat = cli.load_strategy_from_file(Path(params.pop('_strategy', STRATEGY)))
    p = dict(params, COEF=tuple(CV['v3'][k]['coef']), INTERCEPT=CV['v3'][k]['intercept'])
    for key, v in p.items():
        assert hasattr(strat, key), key
        setattr(strat, key, v)
    strat.TRACK_AHEAD = True
    strat.diag = []
    cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                           position_breach_penalty_per_second=10_000.0, order_accept_delay_ms=5)
    sim = ExchangeSimulator(strategy=strat, config=cfg)
    s, e = WINDOWS[f'f{k}']
    res = sim.run(DATA, start_us=s or None, end_us=e)
    np.savez_compressed(f'{out}/f{k}.npz', fills=np.array(strat.diag, dtype=float), pnl=res.pnl)
    return k, res.pnl, res.traded_volume


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    params = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    folds = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(5)
    with ProcessPoolExecutor(3) as pool:
        for r in pool.map(run, [(k, str(out), dict(params)) for k in folds]):
            print(r, flush=True)


if __name__ == '__main__':
    main()
