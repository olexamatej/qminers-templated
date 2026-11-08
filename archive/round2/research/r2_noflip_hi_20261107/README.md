# TSL0 NOFLIP_HI — implementation handoff

Attribution: Dominik Huml / gpt-6.1-sol / low. Worker base `3e6313e42e681c9667c2e25d88ae52bfd4e41285`.
Parent: lead's `experiments/r2-20261107-193000z-information-first/variants/tsl0_volflag_off.py`.
Specification: lead's `research/r2_opus_b_carry_20261107/README.md`, decisive no-flip test.
This is an implementation diagnostic authorized for F2, not an economic WF decision. Lead owns registration, five-fold WF, catalog integration and promotion. Lead checkout was read-only throughout.

## Hypothesis and mechanism

Limiting passive reducing quotes to flat during high volatility removes flip-excess without changing forecast, take policy or passive edge. `NOFLIP_HI=1`, `VOL_HI=21.0`, `VOL_EDGE=0.0`, `VOL_WIN_US=10000000`. Volatility computation runs when `VOL_HI>0`, independently of VOL_EDGE. Inventory zero and flag-off retain baseline behavior.

`_side` caps new quantity by `-sign*inv-expo`. `_trim_noflip` shrinks newest live passive orders first; zero targets cancel. Takes, unwinds and state-2 cancels are excluded from modification. Pending cancels still reserve capacity in the no-flip branch, avoiding replacement exposure during cancel latency. Dictionary insertion order supplies newest-first order.

Remaining stays unchanged when sending modify. The separate pending map prevents repeated in-flight modifications. Successful `MODIFIED` updates remaining from the private event. A rejected pending modify also updates remaining, preserves the live order (including cancel-sent state), and clears the pending entry. Fill/cancel terminal events clear pending entries. No new order capacity is granted from an unacknowledged shrink.

Source contract checked in lead `simulator/simulator.py::_activate_modify`: new quantity is an **absolute remaining target at activation**, not a reduction amount; successful modify emits MODIFIED; a target >= current remaining emits REJECTED with current remaining; an already removed order emits no private event. Modify cannot increase quantity. Every user action has 5000 us delay.

## Verification and observed results

Method: feature-verification with real-engine controlled race histories, cap examples, exact disabled parity and F2 diagnostic replay. Native backend was asserted active. Eight synthetic histories plus unit checks were run on native and Python reference, with exact trace equality. Tests check newest-first shrink, unchanged remaining before ack, pending-cancel exclusion/reservation, take exclusion, zero/flag-off/disabled behavior, authoritative remaining against public book, no negative quantity and inventory accounting. Synthetic starting inventory is seeded in the strategy to isolate the reducing-order lifecycle; synthetic simulator PnL is not used.

Latency exceptions are explicit, not a strict instantaneous no-cross guarantee:

- Two histories (one per side) cross by 2 lots at 8000 us, before the first modify activation at 11000 us.
- Two additional histories fill 3 lots at 8000 us, receive the original absolute target 10 at 11000 us, then cross by 3 lots at 12000 us before corrective target 7 activates at 16000 us. The terminal fill safely removes the order and pending state; later modify of a removed order emits no event.
- In the paired recovery histories, the corrective modify activates at 16000 us and the later 7-lot fill reaches exactly zero. No post-correction crossing occurs.

Thus a stronger requirement of *no crossing after the first modify acknowledgement even with intervening fills* is not established and is contradicted by the recorded race. It cannot follow from this delayed absolute-target policy. The requested Opus B policy explicitly permits residual latency flips; this implementation does not change its economic policy to eliminate that latency.

F2 only: `[1800000032,2250000024)` us, cold strategy start with market prefix reconstruction; expanding-fold-2 `coef`/`intercept` injected from `20261107T200419379116Z-856547763c07/folds/2/fit.json`. Explicit config: depth 20, delay 5 ms, max position 100, max potential 1000, penalty 10000/s. No validation/test or full WF was run. Replays were serial.

| Source | PnL | fills (order IDs) | traded lots | high-vol flip-excess lots |
| --- | ---: | ---: | ---: | ---: |
| Parent TSL0 | -16090.17 | 1317 | 136104 | 18977 |
| Variant with NOFLIP_HI=0, VOL_HI=0 | -16090.17 | 1317 | 136104 | 18977 |
| Candidate | -6154.00 | 1310 | 112076 | 69 |

Disabled variant matches the entire SimulationResult exactly, not only PnL/fills. Independent trailing market-mid volatility instrumentation reproduces the 18977 reference, grouping passive fills by timestamp/sign as Opus B does. Candidate ratio is **0.363598%**, passing the <=15% mechanism threshold. Its one residual high-vol flip event is timestamp 2101759650 us, sell 100 lots from inventory +31, excess 69. This diagnostic does not establish WF profitability or promotion. F2 delta is +9936.17, a diagnostic observation only.

Data SHA-256: `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`.
Strategy SHA-256: `7d45d1e9d8d4a99c986213265bbfab83c27efdce337d7d645bf02997837830e3`.
Full compact results, traces, source identities and settings are in `verification.json`; source diff is `variant.diff`.

## Reproduce

From this worker root:

```bash
L=/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first
PYTHONPATH="$L" PYTHONDONTWRITEBYTECODE=1 "$L/.venv/bin/python" research/r2_noflip_hi_20261107/verify.py
```

This regenerates native synthetic results and serial reference/disabled/candidate F2 diagnostics. To check the Python-reference synthetic histories separately (no tape replay):

```bash
QMINERS_PYTHON=1 PYTHONPATH="$L" PYTHONDONTWRITEBYTECODE=1 "$L/.venv/bin/python" - <<'PY'
import json, runpy
from pathlib import Path
p = Path('research/r2_noflip_hi_20261107')
m = runpy.run_path(str(p / 'verify.py'))
assert m['synthetic']() == json.loads((p / 'verification.json').read_text())['synthetic']
print('PASS: reference synthetic parity')
PY
```

Fixtures and tests are task-scoped research evidence, outside the normal CI suite. No retained formal model, application harness or proof claim was created. No submission, merge, push or economic WF was performed by this worker.
