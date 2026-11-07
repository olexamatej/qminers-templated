"""Freeze one directional gate, same-time random-side control, and matched TSL0 baseline."""
import hashlib
import json
from pathlib import Path

ROOT = Path('experiments/r2-20261107-211500z-jump-risk')
source = Path('strategies/hybrid_mm_hb5.py').read_text()
source = source.replace('    TSL_MIN_US = 100_000', '    TSL_MIN_US = 0')
assert '    TSL_MIN_US = 0' in source
variants = ROOT/'variants'
variants.mkdir(exist_ok=True)
configs = {}
for name, mode in [('baseline',0),('flow-edge',1),('same-time-null',2)]:
    s = source
    if mode:
        s = s.replace('    MAX_POS = 100',f'    JUMP_MODE = {mode}\n    JUMP_FLOW = 507\n    JUMP_NULL_SEED = 73129\n    MAX_POS = 100',1)
        marker = '        h = self.HYST\n'
        block = '''        jump_flow = self.cf - self.ev_f[self.fp[0] - 1]
        if abs(jump_flow) >= self.JUMP_FLOW:
            jump_direction = 1 if jump_flow > 0 else -1
            if self.JUMP_MODE == 2:
                # Same activation times and one-side price budget, independent block direction.
                block_id = now // 100_000
                word = (block_id ^ self.JUMP_NULL_SEED) & 0xffffffff
                word = ((word ^ (word >> 16)) * 0x45d9f3b) & 0xffffffff
                word = ((word ^ (word >> 16)) * 0x45d9f3b) & 0xffffffff
                word = word ^ (word >> 16)
                jump_direction = 1 if word & 1 else -1
            if jump_direction < 0 and buy:
                buy -= 1
                if buy < b1 - self.MAX_DEPTH:
                    buy = 0
            elif jump_direction > 0 and sell:
                sell += 1
                if sell > a1 + self.MAX_DEPTH:
                    sell = 0
'''
        assert s.count(marker)==1
        s = s.replace(marker,block+marker)
    path = variants/(name+'.py')
    path.write_text(s)
    cfg = {'candidate':'r2-jump-'+name,'dataset':'88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4',
           'hypothesis_revision':'r2-20261107-211500z-jump-risk-r1','strategy':str(path),'params':{},'artifacts':[],'seed':73129}
    (ROOT/('candidate-'+name+'.json')).write_text(json.dumps(cfg,indent=2))
    configs[name] = {'source':str(path),'sha256':hashlib.sha256(s.encode()).hexdigest()}
(ROOT/'hypothesis.json').write_text(json.dumps({
    'id':'r2-20261107-211500z-jump-risk','revision':1,
    'claim':'Flow100 burst >=507 lots: move vulnerable passive quote one tick back, no change to HB25 forecast or takes; compare TSL0 and same-alarm-time random-side control.',
    'rationale':'Prefix p95=506.6; preliminary train diagnostic finds 30/170 timely onset warnings vs 5-10/169 shifted-window controls. Coverage limited; execution test required. Random control has identical activation rule and price budget, not guaranteed matched traded volume.',
    'success_criterion':'R2 expanding5 init.375 causal hb25-ols-v1: higher total and >=4/5 paired wins vs both TSL0 and same-time random-side control. All attempts retained; no validation/test, no submission.'},indent=2))
print(json.dumps(configs,indent=2))
