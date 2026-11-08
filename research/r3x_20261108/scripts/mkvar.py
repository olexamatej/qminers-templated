import re, sys, json
from pathlib import Path
C006 = '/home/dev/.t3/worktrees/qminers-templated/r3-sprint/experiments/r3-20261108-005800z-r2regime-transfer/strategy_C006.py'
C008 = '/tmp/qm-paired/C008_c006_guard.py'
V = {
 'X01_slip1':   (C006, {'TAKE_SLIP': '1', 'VT_SLIP': '1'}),
 'X01_slip2':   (C006, {'TAKE_SLIP': '2', 'VT_SLIP': '2'}),
 'X01_vslip1':  (C006, {'VT_SLIP': '1'}),
 'X02_entu05':  (C006, {'ENTRY_U': '-0.5'}),
 'X02_entu10':  (C006, {'ENTRY_U': '-1.0'}),
 'X04_calm100': (C006, {'TAKE_TH': '1.0'}),
 'X04_calm120': (C006, {'TAKE_TH': '1.2'}),
 'X05_ga15':    (C008, {'GUARD_A_VOL': '1.5', 'GUARD_B_TICKS': '0'}),
 'X05_ga20':    (C008, {'GUARD_A_VOL': '2.0', 'GUARD_B_TICKS': '0'}),
 'X05_ga30':    (C008, {'GUARD_A_VOL': '3.0', 'GUARD_B_TICKS': '0'}),
 'X09_vcool20': (C006, {'VT_COOL_US': '20000'}),
 'X09_vcool0':  (C006, {'VT_COOL_US': '0'}),
 'X09_tcool100':(C006, {'TAKE_COOLDOWN_US': '100_000'}),
}
for name, (base, ps) in V.items():
    src = Path(base).read_text()
    for k, v in ps.items():
        src, n = re.subn(rf'^(    {k} = )\S+', rf'\g<1>{v}', src, count=1, flags=re.M)
        assert n == 1, (name, k)
    Path(f'/tmp/qm-paired/b2/{name}.py').write_text(src)
json.dump({k: [Path(b).name, p] for k, (b, p) in V.items()}, open('/tmp/qm-paired/b2/configs.json', 'w'), indent=1)
print(len(V), 'variants')
