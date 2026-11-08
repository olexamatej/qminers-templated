# EDGE2 1.5 combinations: implementation handoff

Attribution: Dominik Huml / gpt-6.1-sol / low. Worker base: `2fd131d9146665c7c02b24c2afbcc97023083190`.
Lead checkout `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first` was read-only. Parent experiment: `experiments/r2-20261107-193000z-information-first`. This task implements two variants for the lead's later expanding WF with refit. No WF, validation/test, promotion, submission, merge or push was performed.

## Hypothesis and mechanism

The lead will test whether inventory-reducing volatility widening or high-volatility no-flip sizing improves candidate A (TSL0, EDGE2=1.5). This worker checks implementation correspondence and disabled parity, not economic benefit.

- `a_volred.py`: C (`tsl0_e2_vol21.py`) plus exactly the `VOL_SIDE` constant and logic from lead `tsl0_vol21_red.py` (worker provenance supplied as commit `2070b85`). Default `VOL_SIDE=2`, `VOL_HI=21`, `VOL_EDGE=1`. Above threshold, widen buy edge only at negative inventory and sell edge only at positive inventory. At zero inventory neither edge widens. `VOL_SIDE=0` preserves C.
- `a_noflip.py`: verified Sol6 `tsl0_noflip_hi.py`, changed only from EDGE2=0.5 to 1.5. Defaults `NOFLIP_HI=1`, `VOL_HI=21`, `VOL_EDGE=0`. Same passive sizing, newest-first trim, pending-modify bookkeeping and pending-cancel reservation. Takes and unwinds are excluded. No-flip still permits residual flips during 5 ms action latency; no instantaneous no-cross guarantee is claimed.

Sol6 source: `/home/dev/.t3/worktrees/qminers-templated/t3-3763f3de/research/r2_noflip_hi_20261107/`. Its `verification.json` records exact disabled parity and a passing mechanism threshold; the source hash was checked against that evidence before reuse. Its README explains the observed latency exceptions.

## Verification and results

Method: structural equality after removing the VOL_SIDE graft; exact equality with Sol6 after changing EDGE2; full-result disabled parity on native F2; eight native controlled lifecycle histories plus cap checks rerun against `a_noflip.py`, matching Sol6 evidence exactly. These task-scoped checks are outside normal CI.

F2 `[1800000032,2250000024)` us, cold strategy/account start with market prefix reconstruction. All four runs inject identical expanding-fold-2 coefficients and intercept from lead `experiments/runs/20261107T200419379116Z-856547763c07/folds/2/fit.json`. Config: depth 20, acceptance delay 5 ms, max position 100, max potential position 1000, penalty 10000/s. Native backend asserted active. Data SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, checked before replay. Only Round 2 train was replayed.

| Pair | PnL, both | fills, both | volume, both | Entire SimulationResult |
| --- | ---: | ---: | ---: | --- |
| C vs a_volred with VOL_SIDE=0 | 21196.0 | 604 | 71964 | exactly equal |
| A vs a_noflip with NOFLIP_HI=0 | -2158.0 | 885 | 98086 | exactly equal |

NOFLIP_HI=0 parity keeps VOL_HI=21 and VOL_EDGE=0 in the combination, so the volatility tracker remains active. Enabled candidates were not economically measured by this worker. These diagnostic results do not establish WF profitability. Lead owns WF, registration/catalog integration and merge.

## Artifacts and reproduction

`a_volred.diff` is the complete diff against C. `a_noflip.diff` is the complete diff against A. `verification.json` contains full results, settings, source/data/fit hashes, prior Sol6 evidence identity and synthetic traces. `SHA256SUMS` lists artifact hashes.

From this worker root:

```bash
L=/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first
PYTHONPATH="$L" PYTHONDONTWRITEBYTECODE=1 "$L/.venv/bin/python" research/r2_edge2_combos_20261107/verify.py
```

The script requires the read-only lead fit/data and Sol6 evidence paths above. Synthetic fixtures are written to a temporary directory and removed. No persistent verification target was created.
