"""Bounded prefix extraction, causal label purge, independent OLS, literal exports."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np
from scipy.linalg import lstsq
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

END = 1_350_000_000
HASH = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
def save(name, obj):
    (HERE / name).write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n')
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    source = ROOT / 'research/ifj_fast_gauntlet_20261107/baseline.py'
    assert sha(source) == 'e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e'
    cache = ROOT / 'logs' / HERE.name
    cache.mkdir(parents=True, exist_ok=True)
    prefix = cache / 'prefix.csv'
    # Read timestamps only until first excluded event; never replay suffix.
    with (ROOT / 'data/snapshots' / (HASH + '.csv')).open() as inp, prefix.open('w') as out:
        out.write(next(inp))
        for line in inp:
            if float(line.split(',', 1)[0]) >= 1350:
                break
            out.write(line)
    s = load_strategy_from_file(source)
    s.QUOTE = s.TAKE_TH = s.SNIPE = s.IMPJ_K = 0
    s.start_recording()
    def no_order(*args, **kwargs):
        raise AssertionError('Extraction must not trade')
    s.send_order = no_order
    config = SimulationConfig(public_depth=20, max_position=100, max_potential_position=1000,
        position_breach_penalty_per_second=10000., order_accept_delay_ms=5)
    started = time.monotonic()
    ExchangeSimulator(s, config).run(prefix, end_us=END)
    rec, mids = np.asarray(s.rec), np.asarray(s.rec_mid)
    np.savez_compressed(cache / 'prefix.npz', rec=rec, mids=mids)
    t = rec[:, 0]
    endpoints = t + 500000
    idx = np.searchsorted(mids[:, 0], endpoints, side='right') - 1
    # Every target lies strictly in prefix; enough observed market support exists.
    mask = (t >= 60000000) & (endpoints < END) & (endpoints <= mids[-1, 0])
    x = np.column_stack((rec[mask, 5:], np.ones(mask.sum())))
    y = mids[idx[mask], 1] - rec[mask, 1]
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    qr, _, qrank, _ = lstsq(x, y, lapack_driver='gelsy')
    assert rank == qrank == 16
    assert np.max(np.abs(beta-qr)) < 1e-10
    assert np.max(np.abs(x.T @ (y-x@beta))) / len(y) < 1e-8
    original = np.array([*s.COEF, s.INTERCEPT])
    # Alternative 2: refit scalar slope and intercept of original raw score, same prefix labels.
    raw = x @ original
    z = np.column_stack((raw, np.ones(len(raw))))
    calibration = np.linalg.lstsq(z, y, rcond=None)[0]
    affine = original * calibration[0]
    affine[-1] += calibration[1]
    for name, weights in [('prefix-ols', beta), ('prefix-affine', affine)]:
        tree = ast.parse(source.read_text())
        lines = source.read_text().splitlines(keepends=True)
        for n in ast.walk(tree):
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ('COEF', 'INTERCEPT'):
                value = tuple(map(float, weights[:-1])) if n.targets[0].id == 'COEF' else float(weights[-1])
                lines[n.lineno-1] = ' ' * n.col_offset + n.targets[0].id + ' = ' + repr(value) + '\n'
        (HERE / (name + '.py')).write_text(''.join(lines))
        exported = load_strategy_from_file(HERE / (name + '.py'))
        np.testing.assert_allclose([*exported.COEF, exported.INTERCEPT], weights, rtol=0, atol=0)
    prior = json.loads((ROOT/'experiments/r2-20261107-225000z-top-four-full-refit/prefix-parity.json').read_text())
    save('audit.json', dict(member='Dominik Huml', model='gpt-6-astra', effort='high',
        backend=ExchangeSimulator.__module__, dataset=HASH, prefix_sha256=sha(prefix),
        baseline_sha256=sha(source), extraction_seconds=time.monotonic()-started,
        feature_rows=len(rec), midpoint_changes=len(mids), fitted_rows=int(mask.sum()),
        feature_start_us=int(t[mask][0]), feature_end_us=int(t[mask][-1]),
        max_label_endpoint_us=int(endpoints[mask][-1]), model_available_us=END,
        prefix_end_exclusive_us=END, rank=int(rank), qr_max_error=float(np.max(abs(qr-beta))),
        max_error_historical_literals=float(np.max(abs(beta-original))),
        max_error_previous_prefix_refit=float(np.max(abs(beta-np.array(prior['fitted'])))),
        coef=beta[:-1].tolist(), intercept=float(beta[-1]), affine=calibration.tolist(),
        training_mse=dict(zero=float(np.mean(y*y)), original=float(np.mean((y-raw)**2)),
            ols=float(np.mean((y-x@beta)**2)), affine=float(np.mean((y-z@calibration)**2))),
        recording_sha256=sha(cache/'prefix.npz'), fitter_sha256=sha(Path(__file__)),
        exports={p.name:sha(p) for p in HERE.glob('prefix-*.py')}))
    print((HERE/'audit.json').read_text())
if __name__ == '__main__':
    main()
