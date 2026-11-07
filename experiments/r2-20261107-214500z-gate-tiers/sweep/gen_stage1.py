"""Stage 1 configs for the two-tier volatility gate (r2-20261107-214500z-gate-tiers).

Grid: VT_LO_TH x VT_ZERO x VT_CAP with VT_HOLD_US 0, plus a small VT_HOLD_US probe at the
mid thresholds. VT_ZERO=1 is meaningless when VT_CAP=0 (cap 0 leaves no room at inventory 0),
so those combinations are skipped rather than run as duplicates.
"""
import json

HOLD = 0
cfgs = []
for cap in (0, 25, 50):
    zeros = (0,) if cap == 0 else (0, 1)
    for th in (0.9, 1.0, 1.1, 1.2, 1.3):
        for zero in zeros:
            cfgs.append({"name": f"lo{th}_z{zero}_c{cap}_h0",
                         "params": {"VT_LO_TH": th, "VT_ZERO": zero, "VT_CAP": cap, "VT_HOLD_US": 0}})
# hold probe: does keeping the lower tier on after vol drops help?
for cap in (0, 25):
    for th in (1.0, 1.2):
        for zero in ((0,) if cap == 0 else (0, 1)):
            for hold in (1_000_000, 3_000_000):
                cfgs.append({"name": f"lo{th}_z{zero}_c{cap}_h{hold // 1000000}s",
                             "params": {"VT_LO_TH": th, "VT_ZERO": zero, "VT_CAP": cap, "VT_HOLD_US": hold}})

print(len(cfgs))
print(json.dumps(cfgs))
