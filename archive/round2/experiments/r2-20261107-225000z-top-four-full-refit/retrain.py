"""Full-history IFJ literal refit and four continuous native replays, no splits."""
import ast
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

DATA = Path('/tmp/qminers-round2-explorer.csv')
END = 5999996014


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def contract(source):
    cls = next(n for n in ast.parse(source).body if isinstance(n, ast.ClassDef))
    methods = {n.name: ast.dump(n, include_attributes=False)
               for n in cls.body if isinstance(n, ast.FunctionDef)}
    values = {n.targets[0].id: ast.literal_eval(n.value) for n in cls.body
              if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
    wanted = ('FEATURE_NAMES', 'FSET', 'INS_CLIP', 'INS_W1', 'INS_W2',
              'TYP_B0', 'TYP_A0', 'TYP_ALPHA', 'REC_GAP_US')
    return ({k: methods[k] for k in ('_ins', '_features')},
            {k: values[k] for k in wanted})


def without_fit(source):
    tree = ast.parse(source)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef))
    cls.body = [n for n in cls.body if not (isinstance(n, ast.Assign)
                and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id in ('COEF', 'INTERCEPT'))]
    return ast.dump(tree, include_attributes=False)


def main():
    assert ExchangeSimulator.__module__ == 'simulator._engine_native'
    assert sha(DATA) == '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
    entries = json.loads((HERE / 'selection.json').read_text())
    common = None
    for entry in entries:
        source = HERE / 'sources' / (entry['name'] + '.py')
        assert sha(source) == entry['sha256']
        c = contract(source.read_text())
        if common is None:
            common = c
        assert c == common, 'Policy feature contracts differ'
    provenance = dict(started_utc=now(), backend=ExchangeSimulator.__module__,
                      data=str(DATA), data_sha256=sha(DATA), rows=2193064,
                      range_us=[67, END], protocol='full-history-refit-continuous-v1',
                      member='Dominik Huml', model='gpt-6.1-sol', effort='high',
                      python=sys.version, numpy=np.__version__,
                      git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                      sources={str(p.relative_to(ROOT)):sha(p) for p in
                               [HERE / 'retrain.py', *sorted((ROOT/'simulator').glob('*.so')),
                                ROOT/'simulator/_native_manifest.py',ROOT/'simulator/simulator.py']})
    if (HERE / 'request.json').exists():
        assert not (HERE / 'request-extraction.json').exists()
        (HERE / 'request.json').rename(HERE / 'request-extraction.json')
    save(HERE / 'request.json', provenance)
    cache = ROOT / 'logs' / HERE.name
    cache.mkdir(parents=True, exist_ok=True)
    strategy = load_strategy_from_file(HERE / 'sources/jk2.py')
    strategy.QUOTE = strategy.TAKE_TH = strategy.SNIPE = strategy.IMPJ_K = 0
    strategy.start_recording()
    def no_order(*args, **kwargs):
        raise AssertionError('Market-only extraction attempted an order')
    strategy.send_order = no_order
    last_valid = 0
    features = strategy._features
    def tap(timestamp, *args):
        nonlocal last_valid
        last_valid = timestamp
        return features(timestamp, *args)
    strategy._features = tap
    cfg = SimulationConfig(public_depth=20, max_position=100,
                           max_potential_position=1000,
                           position_breach_penalty_per_second=10000., order_accept_delay_ms=5)
    started = time.monotonic()
    if (cache / 'recording.npz').exists():
        recorded = np.load(cache / 'recording.npz')
        rec, mids = recorded['rec'], recorded['mids']
    else:
        result = ExchangeSimulator(strategy, cfg).run(DATA)
        assert result.fills == 0 and result.traded_volume == 0
        rec = np.asarray(strategy.rec, dtype=float)
        mids = np.asarray(strategy.rec_mid, dtype=float)
        np.savez_compressed(cache / 'recording.npz', rec=rec, mids=mids)
    # Use an observed midpoint timestamp as conservative complete-label support.
    last_valid = int(mids[-1, 0])
    ts = rec[:, 0]
    assert np.all(np.diff(ts) >= 0) and np.all(np.diff(mids[:, 0]) >= 0)
    endpoint = ts + 500000
    idx = np.searchsorted(mids[:, 0], endpoint, side='right') - 1
    assert np.all(idx >= 0)
    y = mids[idx, 1] - rec[:, 1]
    design = np.column_stack((rec[:, 5:], np.ones(len(rec))))
    assert design.shape[1] == len(strategy.FEATURE_NAMES) + 1 == 16
    assert np.isfinite(design).all() and np.isfinite(y).all()
    prefix = (ts >= 60000000) & (endpoint < 1350000000)
    old_beta = np.linalg.lstsq(design[prefix], y[prefix], rcond=None)[0]
    old_literals = np.array([*strategy.COEF, strategy.INTERCEPT])
    prefix_error = float(np.max(np.abs(old_beta - old_literals)))
    save(HERE/'prefix-parity.json',dict(max_absolute_error=prefix_error,
         fitted=old_beta.tolist(),original=old_literals.tolist(),rows=int(prefix.sum())))
    mask = (ts >= 60000000) & (endpoint <= last_valid) & (endpoint < END)
    x, target = design[mask], y[mask]
    beta, residuals, rank, singular = np.linalg.lstsq(x, target, rcond=None)
    assert rank == 16 and np.isfinite(beta).all()
    residual = target - x @ beta
    normal_error = float(np.max(np.abs(x.T @ residual)) / len(target))
    assert normal_error < 1e-8
    fit = dict(recipe='original-ifj-ols-0.5s-full-history',feature_names=list(strategy.FEATURE_NAMES),
               coef=beta[:-1].tolist(),intercept=float(beta[-1]),rank=int(rank),
               training_rows=len(target),recorded_rows=len(rec),
               first_training_us=int(ts[mask][0]),last_training_us=int(ts[mask][-1]),
               last_label_endpoint_us=int(endpoint[mask][-1]),last_valid_callback_us=last_valid,
               label_us=500000,warmup_us=60000000,mask_sha256=hashlib.sha256(np.packbits(mask)).hexdigest(),
               normal_equation_error=normal_error,prefix_parity_max_absolute_error=prefix_error,
               historical_prefix_parity=prefix_error < 0.00000051,
               recording_sha256=sha(cache/'recording.npz'),
               training_r2=float(1-np.var(residual)/np.var(target)),
               extraction_and_fit_seconds=time.monotonic()-started)
    save(HERE/'fit.json',fit)
    print('FIT',json.dumps(fit),flush=True)
    output = HERE/'models'
    output.mkdir(exist_ok=False)
    for entry in entries:
        original=(HERE/'sources'/(entry['name']+'.py')).read_text()
        lines=original.splitlines(keepends=True)
        for node in ast.walk(ast.parse(original)):
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                name=node.targets[0].id
                if name in ('COEF','INTERCEPT'):
                    value=repr(tuple(fit['coef'])) if name=='COEF' else repr(fit['intercept'])
                    assert node.lineno == node.end_lineno
                    lines[node.lineno-1]=' '*node.col_offset+name+' = '+value+'\n'
        source=''.join(lines)
        assert without_fit(source)==without_fit(original)
        path=output/(entry['name']+'.py')
        path.write_text(source)
        exported=load_strategy_from_file(path)
        assert tuple(exported.COEF)==tuple(fit['coef']) and exported.INTERCEPT==fit['intercept']
        entry['retrained_sha256']=sha(path)
    save(HERE/'exports.json',entries)
    def replay(entry):
        name=entry['name']
        directory=HERE/'runs'/name
        directory.mkdir(parents=True,exist_ok=False)
        command=[sys.executable,'-m','simulator.main','--strategy',str(output/(name+'.py')),
                 '--backtest',str(DATA),'--log-dir',str(directory),'--no-logs','--progress']
        save(directory/'command.json',command)
        t0=time.monotonic()
        with (directory/'stdout.txt').open('w') as stdout,(directory/'stderr.txt').open('w') as stderr:
            process=subprocess.run(command,cwd=ROOT,stdout=stdout,stderr=stderr)
        receipt=dict(name=name,exit_code=process.returncode,runtime_seconds=time.monotonic()-t0,
                     strategy_sha256=sha(output/(name+'.py')),finished_utc=now())
        save(directory/'outcome.json',receipt)
        assert process.returncode==0, name
        actual=json.loads((directory/'result.json').read_text())
        progress=[json.loads(line) for line in (directory/'stderr.txt').read_text().splitlines()
                  if line.startswith('{')]
        save(directory/'progress.json',progress)
        import csv
        with (directory/'pnl.csv').open() as stream:
            curve=list(csv.DictReader(stream))
        save(directory/'curve-tail.json',curve[-2:])
        receipt['result']=actual
        receipt['progress_tail']=progress[-1:] 
        save(directory/'outcome.json',receipt)
        print('DONE',name,json.dumps(receipt),flush=True)
        return receipt
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(replay,entry) for entry in entries]
        results=[future.result() for future in as_completed(futures)]
    save(HERE/'summary.json',dict(fit=fit,results=results,finished_utc=now()))


if __name__=='__main__':
    main()
