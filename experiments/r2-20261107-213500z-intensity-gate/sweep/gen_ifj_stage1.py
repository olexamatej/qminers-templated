"""Stage-1 IFJ grid for r2-20261107-213500z-intensity-gate (35 configs).

mode 1: win {0.2,0.5,1.0} s x th {3,5,8,12} x hold {0,0.5} s   (24)
mode 2: win 0.5 s, imb 0.7 x th {3,5,8,12} x hold {0,0.5} s     (8)
mode 1: win 0.1 s x th {5,8,12} x hold 0                        (3)
TI_SLOW_US stays at the file default 30 s; refined in stage 2. Budget: 1 parity + 35 + <=24 refine <= 60.
"""
import json

cfgs = []
for win in (200_000, 500_000, 1_000_000):
    for th in (3, 5, 8, 12):
        for hold in (0, 500_000):
            cfgs.append({'name': f'ifj_m1_w{win}_th{th}_h{hold}',
                         'params': {'TI_MODE': 1, 'TI_WIN_US': win,
                                    'TI_TH': float(th), 'TI_HOLD_US': hold}})
for th in (3, 5, 8, 12):
    for hold in (0, 500_000):
        cfgs.append({'name': f'ifj_m2_w500000_i07_th{th}_h{hold}',
                     'params': {'TI_MODE': 2, 'TI_WIN_US': 500_000,
                                'TI_IMB': 0.7, 'TI_TH': float(th), 'TI_HOLD_US': hold}})
for th in (5, 8, 12):
    cfgs.append({'name': f'ifj_m1_w100000_th{th}_h0',
                 'params': {'TI_MODE': 1, 'TI_WIN_US': 100_000,
                            'TI_TH': float(th), 'TI_HOLD_US': 0}})
assert len(cfgs) == 35 and len({c['name'] for c in cfgs}) == 35
with open('experiments/r2-20261107-213500z-intensity-gate/sweep/ifj_stage1.json', 'w') as f:
    json.dump(cfgs, f, indent=1)
print(len(cfgs))
