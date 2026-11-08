import sys, re, json, importlib.util
from pathlib import Path
from simulator.simulator import ExchangeSimulator, SimulationConfig
def load(path, params):
    src = Path(path).read_text()
    for k, v in params.items():
        src, n = re.subn(rf'^    {k} = .*$', f'    {k} = {v!r}', src, count=1, flags=re.M); assert n == 1, k
    ns = {}
    exec(compile(src, path, 'exec'), ns)
    from simulator.strategy import BaseStrategy
    cls = [v for v in ns.values() if isinstance(v, type) and issubclass(v, BaseStrategy) and v is not BaseStrategy][0]
    return cls()
def run(path, params):
    cfg = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
                           position_breach_penalty_per_second=10000, order_accept_delay_ms=5)
    st = load(path, params)
    r = ExchangeSimulator(strategy=st, config=cfg).run(Path('/tmp/qminers-research-main/data/round2.csv'), start_us=600_000_000, end_us=900_000_000)
    return r.model_dump(mode='json'), st.stats(), getattr(st, 'n_sw', None)
base = run(sys.argv[1], {})
dis = run(sys.argv[2], {})
print('parity', base[0] == dis[0], base[0]['pnl'] if 'pnl' in base[0] else list(base[0])[:8])
for p in ({'SW_Q': 600, 'SW_HOLD_US': 1_000_000}, {'SW_Q': 600, 'SW_PULL': False, 'SW_SHIFT': 1.0}, {'SW_Q': 600, 'SW_WIN_US': 200_000}):
    r = run(sys.argv[2], p)
    print(p, 'pnl', r[0].get('pnl'), 'n_sw', r[2], r[1])
