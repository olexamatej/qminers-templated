"""Publish the pre-registered 24-config TP grid plus three controls; retain each exact upload source."""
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
        claim='Passive reducing exits TP_K ticks beyond ungated take fills improve the insert-fair maker-taker.',
        rationale='Parent diagnostics on WF windows: calm carry negative in all folds, calm edge peaks within seconds; gated moves trend.',
        success_criterion='Aggregate >= max(1.05*baseline,baseline+1000), >=3 paired fold wins, >=4 positive folds, '
                          'penalty <= baseline+500, max sampled fold drawdown <=1.10*baseline; exact selected repeat. '
                          '24 + 3 controls; stage 2 <= 12 only if a config beats baseline.'))
base = (HERE / 'strategy.py').read_text()
parent = (HERE / 'parent_strategy.py').read_text()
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


SLIP = dict(TAKE_SLIP_TH=1.5)
add('baseline-vol', SLIP, parent)          # name kept for the shared batch/analysis tooling: ifj-best
add('parent-plain', {}, parent)
add('disabled-parity', SLIP)
for k, us, scope in product((1, 2, 3), (500_000, 1_000_000, 3_000_000, 10_000_000), (0, 1)):
    add(f'k{k}-t{us // 1000}-s{scope}', dict(SLIP, TP_K=k, TP_US=us, TP_SCOPE=scope))
assert len(configs) == 27
(HERE / 'manifest.json').write_text(json.dumps(configs, indent=2) + '\n')
print('Published', len(configs), 'immutable candidates')
