# r0-20261107-114016z-validation-harness
ID: r0-20261107-114016z-validation-harness; branch: experiments/r0-20261107-114016z-validation-harness; author: Codex; playground; created UTC 2026-11-07 11:40.
Status: planned / pending. Parent: starter template at 02a8a82; baseline: strategies/template_strategy.py.

## 1. Hypotéza
Prefix reconstruction and identical EOF drain scoring reproduce official CLI accounting.
Technical, no alpha hypothesis. Acceptance: no-trade zero ledger, retained prefix orders,
two matches counted as one filled ID, executable sweep -56, EOF fill and CLI parity,
failure retention and unique runs. No tuning; only deterministic controls.
Data: bundled sample, origin/round unknown, previously inspected aggregates (core §4.2).
Freeze chronological splits at 40/60/80 percent of time span before measurements:
train, validation1, validation2, reserved final. Final never run by default.
Synthetic fixtures establish mechanics; development sample establishes no-trade integration.

## 2. Čo funguje a ako
Proposed: local CLI runner, manifest, gated callbacks preserving feature warmup and
zero preactivation ledger; independent runs from beginning through inclusive E.
Standard EOF drain is part of score, not continuous live performance.
No production engine edits or submission. Advanced diagnostics may be marked not implemented.

## 3. Výsledky
not run

### Priebežný pokus 2026-11-07 11:47 UTC
Initial evidence collection failed at comparison: simulator_commit differed because harness
commits were made while development replays were running. All six initial run directories
are retained, including the intentional failing process. Individual zero no-trade results
are observations, but the mismatched pair is not accepted as matched evidence. Re-run fixed
controls after freezing HEAD. Initial contract tests: 5 passed; first run exposed unclosed
CSV handles, corrected before evidence runs.
