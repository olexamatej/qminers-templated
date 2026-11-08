"""Publish the pre-registered fixed grid and retain each exact upload source."""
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
if not (ROOT/"experiments/hypotheses"/HERE.name/"r1.json").exists():
 store.add_hypothesis(dict(id=HERE.name,revision=1,
    claim='Lagged price-channel downside breaks support bounded explicit short targets beyond volatility-gated HB5.',
    rationale='The parent withdraws in volatile regimes; test continuation, with opposite-side, symmetric, contrarian and protection-only controls.',
    success_criterion='Aggregate >= max(1.05*baseline,baseline+1000), >=3 paired fold wins, >=4 positive folds, penalty <= baseline+500, maximum sampled fold drawdown <=1.10*baseline; exact selected repeat. Fixed 175 uploads.'))
base = (HERE/'strategy.py').read_text()
configs = []
def add(name, params, source=None):
    name = name.replace(".", "p")
    src = source or base
    for key,value in params.items():
        pattern = re.compile(r'^    '+key+r' = .*$', re.M)
        assert len(pattern.findall(src)) == 1, key
        src = pattern.sub('    '+key+' = '+repr(value), src, count=1)
    path = HERE/'uploads'/f'{name}.py'
    path.parent.mkdir(exist_ok=True)
    path.write_text(src)
    candidate = HERE.name+'-'+name
    if not (ROOT/"experiments/configs"/(candidate+".json")).exists():
     store.add_candidate(dict(candidate=candidate,hypothesis_revision=HERE.name+'-r1',dataset=DATASET,
                             strategy=str(path.relative_to(ROOT))))
    configs.append(dict(name=name,candidate=candidate,params=params,strategy=str(path.relative_to(ROOT)),
                        sha256=hashlib.sha256(src.encode()).hexdigest()))

add('baseline-vol',{},(ROOT/'strategies/hybrid_mm_hb5_r2vol.py').read_text())
add('baseline-hb5',{},(ROOT/'strategies/hybrid_mm_hb5.py').read_text())
add('baseline-r2ref',{},(ROOT/'experiments/r2-20261107-191000z-hb8-params/hb5_r2ref.py').read_text())
add('disabled-parity',{})
for win, brk, hold, target, action in product((1,3,10),(.5,1.,2.),(.25,1.,3.),(25,75),(2,3)):
    add(f's-w{win}-b{brk:g}-h{hold:g}-q{target}-a{action}',
        dict(CB_ACTION=action,CB_WINDOW_US=win*1_000_000,CB_BREAK=brk,
             CB_HOLD_US=int(hold*1_000_000),CB_TARGET=target))
for family, direction, fade in [('both',0,False),('long',1,False),('fade',-1,True)]:
    for win,brk,action in product((1,3,10),(.5,1.,2.),(2,3)):
        add(f'{family}-w{win}-b{brk:g}-a{action}',dict(CB_ACTION=action,CB_WINDOW_US=win*1_000_000,
            CB_BREAK=brk,CB_DIRECTION=direction,CB_FADE=fade))
for win,brk in product((1,3,10),(.5,1.,2.)):
    add(f'protect-w{win}-b{brk:g}',dict(CB_ACTION=1,CB_WINDOW_US=win*1_000_000,CB_BREAK=brk))
assert len(configs)==175
(HERE/'manifest.json').write_text(json.dumps(configs,indent=2)+'\n')
print('Published',len(configs),'immutable candidates')
