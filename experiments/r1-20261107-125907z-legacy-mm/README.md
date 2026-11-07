# Legacy market maker versus current replenishment on Round 1 train

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Report names LufyCZ + Codex; model and effort assumed.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / author | r1-20261107-125907z-legacy-mm / LufyCZ + Codex |
| Branch | `experiments/r1-20261107-125907z-legacy-mm` |
| Status / decision | completed / archive |
| Parent | [Current market-maker audit](../r1-20261107-123100z-inventory-mm-audit/README.md), main `62e7727` |
| Baseline | Original untracked `research/baseline_market_maker.py`, preserved in stash `48b59e3`; lot size 100, one order per side, cap 100 |
| Candidate | Current `strategies/inventory_market_maker.py`; lot size 200, up to three orders per side, cap 100 |
| Data | [Locked Round 1](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), train only `[8661,7200000000)` microseconds |

## 1. Hypothesis

The current capacity-replenishing policy earns more train PnL than the original single-order policy by placing newly available same-side capacity without canceling incumbent orders. Both reserve pending and canceling exposure and use the same ±100 inventory cap, zero skew, half-tick edge, and one-tick price improvement.

Success criterion fixed before this experiment: current PnL > original PnL, both breach penalties zero, both runtimes <=900 seconds. This comparison changes both lot size and replenishment; it does not isolate their individual contributions. No tuning, validation, test, submission, or promotion is planned. Existing current-strategy train evidence (+245851) was already read before registration; this is a reproduction and comparison, not an unseen discovery.

## 2. Mechanism

Both strategies read market-owned best bid/ask, quote LIMIT orders around their midpoint, improve the touch by at most one tick without intentionally crossing, and cancel stale quotes. Inventory changes only on private fills. In-flight cancellations retain reserved capacity until termination.

The original sends at most 100 lots and waits for its one order per side to terminate. The current version can send up to 200 lots when reversing inventory and keep up to three same-side orders, filling spare capacity behind incumbents. There is no forecast or directional signal. Adverse selection, stale quotes during 5 ms latency, and nonreactive replay liquidity limit conclusions.

Use the skill's manual evidence workflow so the existing native engine runs without full logs. Preserve exact strategy snapshots, a reproduction script, input/source hashes, Git state, environment, config, original results, PnL curves, runtime, and exit status. Verify the native module and locked train event count, with flat initial account, prefix reconstruction and EOF drain. No simulator changes.

## 3. Results

Both native runs completed with exit 0 over exactly 2,646,627 train events. The locked data hash, identical engine source hashes between the worktree and shared native checkout, native backend, and ±100 maximum observed inventory were checked by assertions. Both started flat; no validation or test events were simulated. The existing native build was current, so it was reused without engine edits or rebuilding.

| Frozen policy / evidence | PnL | Sampled drawdown | Penalty | Filled IDs / volume | End / max abs inventory | Abs inventory q50 / q95 | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [original](runs/20261107T130040097809Z-95b1f6141b6b-original/outcome.json) | 154,944 | 922 | 0 | 16,212 / 1,153,760 | 0 / 100 | 49 / 100 | 10.85 s |
| [current](runs/20261107T130051005396Z-4ec1022ec4f6-current/outcome.json) | 245,851 | 899 | 0 | 17,800 / 1,571,277 | 49 / 100 | 97 / 100 | 11.94 s |

Current minus original: **+90,907 PnL (+58.67%)**. Current exactly reproduces the earlier audit's +245851 despite the new native backend and local environment. This is a reproduction of an observed training result, not independent validation. Position exposure is materially different even with identical caps: median absolute inventory increases from 49 to 97.

Six consecutive 20-minute PnL increments (diagnostics on already observed train):

- Original: [25109.0, 22700.0, 24690.0, 26980.0, 28010.0, 27455.0].
- Current: [39934.0, 36907.0, 42619.0, 40783.0, 40757.0, 44851.0].

Exact snapshots: [original.py](original.py), [current.py](current.py). Reproduce with [run.py](run.py) using the shared engine checkout as its sole argument. Each linked run directory contains its own strategy snapshot, original result, metadata, PnL curve, provenance (data/strategy/engine/binary hashes, parameters, environment, Git state, command, timestamps), runtime and exit status. Implementation was committed as `0aed281` before measurement. Normal no-log configuration was used; full event/explorer logs were intentionally not generated.

### Decision and usefulness of the old files

**archive** this comparison; leave the current promoted strategy unchanged. The prespecified improvement criterion passes, but train reproduction adds no new validation or private-round evidence. Lot sizing and replenishment change together, so this result does not assign the gain to either individually.

- `baseline_market_maker.py`: useful reproducible control; superseded for active trading by the current maker.
- `rules_candidate.py`: reusable experimental alternatives (hysteresis, inventory skew, depth imbalance, OFI); their contributions have not been demonstrated here on Round 1.
- `measure_markouts.py`: useful quantity-weighted diagnostic logic and self-check, but its input is hardcoded to the historical fit prefix and its default output overwrites a historical artifact. Adapt and register a new experiment before applying it to Round 1.
- `train_strategy.py` and `audit_experiments.py`: legacy searches with obsolete sample splits and shared historical output locations; not the current Round 1 workflow.
- Old JSON/CSV/report files: retain as historical evidence and provenance. Their PnL is from a different dataset and should not be interpreted as Round 1 performance.

The remaining historical research files are preserved and indexed in [the legacy archive](../../research/LEGACY_MARKET_MAKER.md); the user's requested deletions were limited to `sample.csv` and the two untracked tests. Validation and reserved test remain closed. No submission, parameter search or strategy promotion was performed.
