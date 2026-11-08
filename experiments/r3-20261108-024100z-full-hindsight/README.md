# Round 3 full-tape hindsight PnL optimization

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r3-20261108-024100z-full-hindsight / 3 |
| Member / model / reasoning effort | LufyCZ / gpt-6.1-sol / high (detected from current session) |
| Branch | `experiments/r3-20261108-024100z-full-hindsight` |
| Created | 2026-11-08 02:41 UTC |
| Parent | [Round 2 IOC impact optimizer](../r2-20261107-212100z-oracle-impact/README.md), [IOC DP](../../archive/round2/experiments/r2-20261107-210700z-oracle-ioc/optimize.py), [market replay](../../max_gain.py) |
| Baseline | Frozen [C006](../../strategies/hybrid_mm_r3_regime_fv_dmr.py), fresh continuous full-tape replay |
| Experimental / exported code | `optimize.py` / not run |

## 1. Hypothesis

If a penalty-aware perfect-foresight IOC schedule is fitted to the entire Round 3 tape and refined against conditional books from its own executions, it will outperform the causal C006 baseline on continuous full-tape net PnL. Future prices permit positioning before jumps, while actual simulator replays account for displaced liquidity and penalties.

The user explicitly requested an overfitted strategy maximizing PnL on **all Round 3 data**. This authorizes full-tape fitting and overrides the default train-only expanding benchmark for this experiment. This is deliberately noncausal development evidence, including original validation and test; no untouched holdout, generalization or submission claim. Preserve the immutable split manifest.

Data: organizer Round 3 CSV SHA-256 `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`, all 2,412,805 events, continuous fresh account. Five-fold evaluation would not answer this objective and is not used.

Premeasurement budget: initial market-only IOC DP at inventory bands 100 and 1000 with planning penalty weights 1, 1.5, 2 (band 100 needs only weight 1); up to three conditional-reference rounds, four weights each; up to eight coarse expert splices if conditional paths differ usefully. Additional mechanisms require a dated premeasurement note. Real engine rules always remain 5 ms latency, depth 20, free inventory ±100, hard potential inventory ±1000, penalty 10000/s. Planning penalty weights do not change actual penalties.

Success: highest independently reproduced full-tape net PnL above C006; standalone source <=1 MiB, one no-argument strategy class, permitted imports only. This is an achieved lower bound, not a proof of the unrestricted global optimum.

## 2. What works and how

Proposed, not yet measured: reuse the existing market replay, integer-inventory IOC dynamic program and closed-loop actual-inventory execution. Export only the exact callback-indexed IOC requests recorded in the actual engine; independently replay the standalone file and require equality of every SimulationResult field. Refit against conditional market depth excluding our orders to reduce model mismatch. Keep every failed or inferior attempt.

Scope: new experiment/report/artifacts, exported standalone strategy, active oracle-reference entry and generated catalog. Existing causal strategies, simulator behavior, historical evidence and other workers' files remain owned by their existing work.

## 3. Results after running

Not run. No global optimality claim. No upload authorized.

### Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 02:41 | LufyCZ / gpt-6.1-sol / high | Register user-authorized full-tape hindsight protocol | not run |

### Checkpoint — 2026-11-08 02:48 UTC

Native build restored from its verified source-hash cache. Doctor reports the pinned Python/dependencies and canonical Round 3 dataset ready. DP/brute-force and conditional-depth checks pass.

The initial ±100 control scores 1026103 net PnL with zero penalties. The best initial ±1000 path scores 1524658.65 at planning weight 1.5. Conditional round 1 uses initial weight 1 as its reference and weights 0.75/1/1.25/1.5; best 1664363.02 at 1.25. Conditional round 2 starts independently from initial weight 1.5, weights 1/1.25/1.5/2. Conditional round 3 starts from the completed round-1/1.25 path, weights 0.9/1/1.1/1.25. Each request/result file records exact identities; unfinished settings are not assigned scores.

The fresh causal C006 baseline is 565994.56, penalty 865.44, final inventory +100. Its CLI source/result/metadata/PnL curve are preserved under baseline/. Preliminary `python -m simulator` failed before replay because the package has no __main__; the corrected `python -m simulator.main` succeeded. No engine or strategy changes were needed.

The coarse selector is adapted from the preserved Round 2 implementation; its nonzero-origin timing regression passes. Every completed candidate so far passes exact standalone replay and static size/import/class/schedule checks. All attempts remain deliberately future-dependent.
