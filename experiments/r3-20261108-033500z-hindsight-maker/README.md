# Round 3 hindsight maker/taker — target 2 million

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Current-session detection and manual phase request.json under experiments/r3-20261108-033500z-hindsight-maker.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member / model / reasoning effort: LufyCZ / gpt-6.1-sol / high (current session detection).
Created: 2026-11-08 03:35 UTC. Branch: `experiments/r3-20261108-033500z-hindsight-maker`.
Parent: [full-tape IOC search](../r3-20261108-024100z-full-hindsight/README.md), [existing maker/taker planner](../../max_gain.py), [historical maker displacement evidence](../r1-20261107-140335z-oracle-max-gain/README.md).
Baseline: [round3_hindsight_ioc.py](../../strategies/round3_hindsight_ioc.py), SHA-256 `2e42b7a261e01e91217603a0a947b4cbbe0466feeb4cc76a541da3fe72d65a90`, independently native/reference verified full Round 3 net PnL **1747782.89**, final inventory zero.

## 1. Hypothesis

If the hindsight inventory planner includes price-time/FIFO maker opportunities as well as IOC takes, it can capture additional spread and queue execution profit and reach **2000000 actual net PnL** on the exact full Round 3 tape. Earlier IOC construction excluded every maker operation. Reuse the existing maker queue-frontier extraction and displacement iteration; add the same inventory-duration penalty to the joint DP. Distinguish planning values from achieved engine PnL.

User explicitly requests continued full-tape overfitting with 2m as the next target. This remains a deliberate full-future oracle, overriding train-only/paired-development benchmarks for this objective. No OOS, unseen-holdout, private scoring, global optimality or submission claim.

Data: complete organizer Round 3, 2412805 events, CSV SHA-256 `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`. Continuous new account, unchanged engine settings: 5 ms latency; depth 20; free inventory ±100; hard potential ±1000; actual outside-band penalty 10000/s.

Premeasurement budget: ±100 maker/taker control, up to three displacement iterations; ±1000 at planning penalty weights 1/1.5/2, up to three displacement iterations each. Stop the batch if a standalone artifact independently reaches 2m; retain all completed and interrupted attempts. A new mechanism/budget requires a dated note before measuring. Promotion requires higher actual PnL than baseline, exact exported-file replay and file size <=1 MiB. Native/reference parity for the frozen winner.

## 2. Mechanism

Proposed, not yet measured on Round 3: use the existing `max_gain.replay_tape`, `build_ops`, `forward_plan` and `Oracle`. The backward recurrence charges time outside ±100 between operations; passive alternative prices remain mutually exclusive per market taker. Oversized maker orders can be trimmed while preserving priority and cancelled after their target taker; fills and guards come from actual private events. On each displacement iteration cap missed maker opportunities using actual fills.

Record every actual send/cancel/modify using public/private callback indices and ordinal order references. Export one no-argument BaseStrategy class that replays those actions with public APIs only. Require the exported artifact to reproduce every SimulationResult field; no helper files, runtime tape access, relaxed risk settings or modified engine. Reuse the original IOC artifact as a preserved alternative.

Scope: new experiment helper, small checks and immutable evidence; only promote a demonstrated higher-PnL standalone strategy and refresh the registry/catalog. No simulator/API changes are proposed.

## 3. Results

Not run. Target is actual net PnL >=2000000; no global optimum certificate.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 03:35 | LufyCZ / gpt-6.1-sol / high | Register maker/taker complement to IOC-only baseline | not run |
