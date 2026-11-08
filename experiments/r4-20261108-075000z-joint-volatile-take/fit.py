"""Freeze one prefix-fitted joint 500 ms forecast and an activity-matched scale."""
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
source = HERE / "baseline.py"
spec = importlib.util.spec_from_file_location("joint_base", source)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
base = module.HybridTakeReplace
sample_path = Path("sprint/r4/q/t6/samples.npz")
s = np.load(sample_path)
t, x = s["t"], s["x"]
tt, tm = s["tape_t"], s["tape_mid"]
assert np.isfinite(x).all()
np.testing.assert_allclose(s["p_main"], base.INTERCEPT + x @ np.asarray(base.COEF), atol=1e-12)


def at(query):
    return tm[np.maximum(0, np.searchsorted(tt, query, side="right") - 1)]


delta = np.diff(tm, prepend=tm[0])
cumulative = np.cumsum(delta * delta)
right = np.searchsorted(tt, t, side="right") - 1
left = np.maximum(0, np.searchsorted(tt, t - 5_000_000, side="right") - 1)
vol = np.sqrt(np.maximum(0, cumulative[right] - cumulative[left]) / 5)
gated = vol > 1.5
valid = t + 500_000 <= tt[-1]
train = gated & valid & (t + 500_000 < 3_000_000_000)
development = gated & valid & (t >= 3_000_000_000)
target = at(np.minimum(t + 500_000, tt[-1])) - at(t + 5000)
design = np.column_stack((np.ones(len(t)), x, s["r3_signal"], s["fv_signal"]))
beta, _, rank, _ = np.linalg.lstsq(design[train], target[train], rcond=None)
joint = design @ beta
old = s["p_main"] + s["r3_signal"] + s["fv_signal"]
active_share = np.mean(np.abs(old[train]) > base.VT_TH)
threshold = np.quantile(np.abs(joint[train]), 1 - active_share)
scale = base.VT_TH / threshold


def metrics(mask):
    old_ic = float(np.corrcoef(old[mask], target[mask])[0, 1])
    joint_ic = float(np.corrcoef(joint[mask], target[mask])[0, 1])
    return dict(n=int(mask.sum()), old_ic=old_ic, joint_ic=joint_ic, delta_ic=joint_ic-old_ic,
                old_activity=float(np.mean(np.abs(old[mask]) > base.VT_TH)),
                new_activity=float(np.mean(np.abs(joint[mask] * scale) > base.VT_TH)))


stats = {"fit": metrics(train), "second_half": metrics(development),
         "3000_4500": metrics(development & (t < 4_500_000_000)),
         "4500_6000": metrics(development & (t >= 4_500_000_000))}
passed = stats["second_half"]["delta_ic"] >= 0.02 and all(
    stats[key]["delta_ic"] > 0 for key in ("3000_4500", "4500_6000"))
report = dict(attribution=dict(member="Dominik Huml", model="gpt-6-astra", effort="xhigh"),
              source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
              samples_sha256=hashlib.sha256(sample_path.read_bytes()).hexdigest(),
              horizon_us=500_000, fit_end_us=3_000_000_000, scale=float(scale),
              beta=beta.tolist(), rank=int(rank), metrics=stats, passed=bool(passed))
(HERE / "fit.json").write_text(json.dumps(report, indent=2) + "\n")
print("attribution: Dominik Huml / gpt-6-astra / xhigh")
print(json.dumps({"scale":scale,"metrics":stats,"passed":bool(passed)},indent=2))
if not passed:
    raise SystemExit(0)

src = source.read_text()
marker = "    COEF2 = None              # optional second-horizon forecast on the same features\n"
assert src.count(marker) == 1
src = src.replace(marker, f"    COEF2 = {tuple(float(v) for v in beta[1:26])!r}\n"
                  "    VT_JOINT = 0.0\n"
                  f"    VT_JOINT_SCALE = {float(scale)!r}\n"
                  f"    VT_JOINT_R3 = {float(beta[26])!r}\n"
                  f"    VT_JOINT_FV = {float(beta[27])!r}\n")
src = src.replace("    INTERCEPT2 = 0.0\n", f"    INTERCEPT2 = {float(beta[0])!r}\n")
marker = "        elif not gated and self.CT_FV:\n            t_pred += self.CT_FV * self.fv_signal\n"
assert src.count(marker) == 1
src = src.replace(marker, marker + "        if gated and self.VT_JOINT:\n"
                  "            t_pred = self.VT_JOINT * self.VT_JOINT_SCALE * (\n"
                  "                self.pred2 + self.VT_JOINT_R3 * self.r3_signal\n"
                  "                + self.VT_JOINT_FV * self.fv_signal)\n")
for name, flag in (("off",0.0),("on",1.0),("placebo",-1.0)):
    (HERE / f"{name}.py").write_text(src.replace("    VT_JOINT = 0.0\n", f"    VT_JOINT = {flag}\n"))
