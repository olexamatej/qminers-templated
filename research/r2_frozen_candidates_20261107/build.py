"""Explicitly authorized artifact preparation; no validation or submission."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import tempfile
import time
import numpy as np
from experiment_tools import hb25
from experiment_tools.time_splits import Fold
from simulator.simulator import ExchangeSimulator
from simulator.main import load_strategy_from_file

L = Path('/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first')
OUT = Path(__file__).resolve().parent
DATA = L / 'data/round2.csv'
END = 3600000000

def sha(p):
    return hashlib.file_digest(p.open('rb'), 'sha256').hexdigest()

def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')

def freeze(source, fit):
    text = source.read_text()
    tree = ast.parse(text)
    edits = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            key = n.targets[0].id
            if key in ('COEF', 'INTERCEPT'):
                value = tuple(fit['coef']) if key == 'COEF' else fit['intercept']
                edits.append((n.value.lineno, n.value.col_offset, n.value.end_lineno, n.value.end_col_offset, repr(value)))
    assert len(edits) == 2
    lines = text.splitlines(keepends=True)
    for sl, sc, el, ec, replacement in sorted(edits, reverse=True):
        lines[sl-1:el] = [lines[sl-1][:sc] + replacement + lines[el-1][ec:]]
    frozen = ''.join(lines)
    # Normalize only the two literals and require identical full ASTs.
    def normalized(s):
        t = ast.parse(s)
        for n in ast.walk(t):
            if isinstance(n, ast.Assign) and any(isinstance(a, ast.Name) and a.id in ('COEF', 'INTERCEPT') for a in n.targets):
                n.value = ast.Constant(value=None)
        return ast.dump(t, include_attributes=False)
    assert normalized(text) == normalized(frozen)
    return frozen

def scan(path):
    banned = set('os sys io pathlib socket subprocess threading importlib inspect gc open eval exec getattr type'.split())
    allowed = {'math','numpy','pandas','scipy','sklearn','simulator.models','simulator.strategy'}
    problems = []
    imports = []
    for n in ast.walk(ast.parse(path.read_text())):
        names = []
        if isinstance(n, ast.Name): names = [n.id]
        if isinstance(n, ast.Attribute): names = [n.attr]
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): names = [n.name]
        if isinstance(n, ast.arg): names = [n.arg]
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            modules = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or '']
            imports.extend(modules)
            if getattr(n, 'level', 0) or any(m not in allowed and not any(m.startswith(a+'.') for a in ('numpy','pandas','scipy','sklearn')) for m in modules):
                problems.append({'line':n.lineno,'import':modules})
            names += [a.asname or a.name for a in n.names]
        for name in names:
            if name in banned or ('__' in name and name != '__init__') or (isinstance(n, ast.Attribute) and name == 'format'):
                problems.append({'line':n.lineno,'name':name})
    return {'bytes':path.stat().st_size,'within_1_MiB':path.stat().st_size <= 1048576,'imports':imports,'violations':problems,'pass':not problems and path.stat().st_size <= 1048576}

assert ExchangeSimulator.__module__ == 'simulator._engine_native', ExchangeSimulator.__module__
assert sha(DATA) == '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
assert not (OUT/'fit.json').exists(), 'Do not overwrite a frozen fit'
print('Native backend and data hash verified; preparing train prefix', flush=True)
with tempfile.TemporaryDirectory(prefix='hb25-frozen-', dir='/tmp') as tmp:
    cache = Path(tmp)
    hb25.prepare(DATA, cache, END)
    fold = Fold('full_train_refit', 0, ((67,END),), (END,END+1))
    fit = hb25.fit(fold, cache, OUT)
    z = np.load(cache/'labels.npz')
    mask = fold.training_mask(z['information_start'],z['information_end']) & z['label_available']
    assert z['ts'].max() < END
    assert z['information_end'][mask].max() < END
    assert z['information_start'][mask].min() >= 67
    write('containment.json', {'market_max_us':int(z['ts'].max()),'max_training_information_end_us':int(z['information_end'][mask].max()),'min_training_information_start_us':int(z['information_start'][mask].min()),'extraction':json.loads((cache/'extraction.json').read_text()),'mask_sha256':hashlib.sha256(np.packbits(mask).tobytes()).hexdigest()})
print('Fit completed', fit, flush=True)
variants = L/'experiments/r2-20261107-193000z-information-first/variants'
sources = {'k1_frozen.py':variants/'tsl0_noimp_noflip.py','vol21_frozen.py':variants/'tsl0_vol21.py','tsl0_frozen.py':variants/'hb5_tsl0.py','hb5_frozen.py':L/'strategies/hybrid_mm_hb5.py'}
provenance = {}
for name, source in sources.items():
    frozen = freeze(source,fit)
    (OUT/name).write_text(frozen)
    diff = ''.join(difflib.unified_diff(source.read_text().splitlines(True),frozen.splitlines(True),fromfile=str(source),tofile=name))
    (OUT/(name+'.diff')).write_text(diff)
    provenance[name] = {'source':str(source),'source_sha256':sha(source),'sha256':sha(OUT/name),'only_COEF_INTERCEPT_changed':True}
write('sources.json',provenance)
write('static_checks.json',{name:scan(OUT/name) for name in sources})
fold5_path = L/'experiments/runs/20261107T203857195521Z-9384d1d9921f/folds/5/fit.json'
(OUT/'k1_fold5_sanity.py').write_text(freeze(sources['k1_frozen.py'],json.loads(fold5_path.read_text())))
(OUT/'fold5_fit.json').write_bytes(fold5_path.read_bytes())
results = {}
for name in ('k1_frozen.py','k1_fold5_sanity.py'):
    start = time.monotonic()
    sim = ExchangeSimulator(load_strategy_from_file(OUT/name),hb25.config())
    result = sim.run(DATA,start_us=3150000008,end_us=END)
    results[name] = {'result':result.model_dump(mode='json'),'seconds':time.monotonic()-start,'start_us':3150000008,'end_exclusive_us':END,'backend':ExchangeSimulator.__module__,'config':{'public_depth':20,'max_position':100,'max_potential_position':1000,'position_breach_penalty_per_second':10000,'order_accept_delay_ms':5},'account':'cold strategy/account, market-only prefix reconstruction'}
    write('sanity.json',results)
    print(name,results[name],flush=True)
