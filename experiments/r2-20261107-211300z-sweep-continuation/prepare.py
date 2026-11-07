"""Publish the pre-registered stage-1 grid (54 + 2 controls) and retain each exact upload source."""
from itertools import product
import hashlib
import json
from pathlib import Path
import re
from experiment_tools.store import Store

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATASET = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
store = Store(ROOT)
if not (ROOT / 'experiments/hypotheses' / HERE.name / 'r1.json').exists():
    store.add_hypothesis(dict(
        id=HERE.name, revision=1,
        claim='Withdrawing or shifting the passive quote on the side a large aggressive sweep heads into improves volatility-gated HB5.',
        rationale='Prefix-only calibration: ungated sweeps >=600 lots continue +0.87 ticks within 0.5 s while the vol gate rarely fires.',
        success_criterion='Aggregate >= max(1.05*baseline,baseline+1000), >=3 paired fold wins, >=4 positive folds, '
                          'penalty <= baseline+500, max sampled fold drawdown <=1.10*baseline; exact selected repeat. '
                          'Stage 1 54 + 2 controls; stage 2 <= 18.'))
base = (HERE / 'strategy.py').read_text()
configs = []


def add(name, params, source=None):
    name = name.replace('.', 'p')
    src = source or base
    for key, value in params.items():
        pattern = re.compile(r'^    ' + key + r' = .*$', re.M)
        assert len(pattern.findall(src)) == 1, key
        src = pattern.sub('    ' + key + ' = ' + repr(value), src, count=1)
    path = HERE / 'uploads' / f'{name}.py'
    path.parent.mkdir(exist_ok=True)
    path.write_text(src)
    candidate = HERE.name + '-' + name
    if not (ROOT / 'experiments/configs' / (candidate + '.json')).exists():
        store.add_candidate(dict(candidate=candidate, hypothesis_revision=HERE.name + '-r1', dataset=DATASET,
                                 strategy=str(path.relative_to(ROOT))))
    configs.append(dict(name=name, candidate=candidate, params=params, strategy=str(path.relative_to(ROOT)),
                        sha256=hashlib.sha256(src.encode()).hexdigest()))


add('baseline-vol', {}, (ROOT / 'strategies/hybrid_mm_hb5_r2vol.py').read_text())
add('disabled-parity', {})
MODES = {'pull': dict(SW_PULL=True, SW_SHIFT=0.0), 'sh0.5': dict(SW_PULL=False, SW_SHIFT=0.5),
         'sh1': dict(SW_PULL=False, SW_SHIFT=1.0)}
for q, win, hold, mode in product((300, 600, 1000), (0, 200_000), (250_000, 1_000_000, 3_000_000), MODES):
    add(f'q{q}-w{win // 1000}-h{hold // 1000}-{mode}',
        dict(SW_Q=q, SW_WIN_US=win, SW_HOLD_US=hold, **MODES[mode]))
assert len(configs) == 56
(HERE / 'manifest.json').write_text(json.dumps(configs, indent=2) + '\n')
print('Published', len(configs), 'immutable candidates')
