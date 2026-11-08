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

Completed: target exceeded. Selected actual net PnL **2454768.70**, flat ending; no global optimum certificate.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 03:35 | LufyCZ / gpt-6.1-sol / high | Register maker/taker complement to IOC-only baseline | not run |

### Completed outcome — 2026-11-08 03:41 UTC

**Decision: promote the [mixed hindsight strategy](../../strategies/round3_hindsight_mixed.py) as an oracle reference.** It is byte-identical to [band1000-p1.5/iteration-0/strategy.py](band1000-p1.5/iteration-0/strategy.py). The prior [IOC-only strategy](../../strategies/round3_hindsight_ioc.py) is preserved. No causal submission recommendation or Arena selection was changed.

| Trial | Net actual PnL | Cash | Actual penalty | Final inventory | Filled order IDs | Traded lots |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous IOC-only baseline | 1747782.89 | 2492430 | 744647.11 | 0 | 4165 | 461216 |
| Mixed planned band ±100 / iteration 0 | 2004405.33 | 2015599 | 11193.67 | 0 | 24751 | 1373760 |
| **Mixed band ±1000 / weight 1.5 / iteration 0** | **2454768.70** | **3468549** | **1013780.30** | **0** | **25863** | **1821600** |

The selected result is **+706985.81 / +40.45%** above the old IOC-only result and **454768.70 above the 2m target**, after all actual penalties. Both initial parallel trials reached the stopping criterion; no displacement re-plans or remaining planning weights were run. No incomplete run is assigned a score. The ±100 planning control still has transient actual band overshoots during the guard's true 5 ms delay, hence its nonzero penalty.

Observed mechanism: adding the existing 43027 maker opportunities to 32341 IOC slots gives 75368 joint decisions. The selected path actually fills **1409135 maker lots** and **412465 taker lots**. It records 46472 public-channel actions and no private-channel actions; 30764 sends plus cancels/modifications. There are 84 rejected maker sends and 19 rejected takes, included in real execution and reproduced by the exported file. This is an achieved joint-policy improvement, not a claim that independently measured maker and taker PnLs can simply be added.

The exported artifact uses relative callback gaps and ordinal order references for compact send/modify/cancel replay. Size **829807 bytes**; SHA-256 `f9fff135bef24040a8b6652ce2a614731fb076a141bc37f399c044a3b1ef1322`. One no-argument BaseStrategy subclass; only public simulator imports; no runtime files, network, fitter or planner. Native CLI replay: **6.95 s**, peak resident memory **286792 KiB**, one CPU. These are local measurements, not organizer-private runtime guarantees.

### Evidence and verification

- [Selection and both attempts](selection.json), each trial's request/source/result and stdout: [band100](band100/), [band1000-p1.5](band1000-p1.5/).
- [Final native CLI result](final-verification/result.json), [metadata](final-verification/metadata.json), [PnL curve](final-verification/pnl.csv), [runtime/memory](final-verification/resources.txt).
- [Python-reference result](python-reference/result.json), [metadata](python-reference/metadata.json), [runtime/memory](python-reference/resources.txt).
- [Verification](verification.json), [exact source/config/data provenance](provenance.json).

Construction, standard native CLI and Python-reference replays match **every SimulationResult field exactly**. Both completed trial exports reproduce their respective construction runs exactly. The joint penalty-aware DP passes an independent tiny brute-force check over taker choices and mutually exclusive maker prices. A small export control checks public/private callback timing, ordinal IDs and send/modify/cancel order. Static size, import, constructor and action bounds pass. All 16 existing planner/catalog regression tests pass.

### Limits

Full future information from this exact Round 3 tape is intentionally embedded, with prior user authorization. The original reserved segments are development data here. This file has no fresh-data or private-score evidence. The callback schedule is brittle on a different tape. There is no global optimum certificate: the market-only planning book, future queue displacement, approximate timing and unused planner alternatives leave further headroom. The 3254005.84 planning value is **not** achieved PnL or a certified full-simulator upper bound. No submission, final-selection change, remote publication or network action was performed.

| UTC / attempt | Member / model / effort | Actual outcome |
| --- | --- | --- |
| 2026-11-08 03:38–03:39 / planned band ±100, iteration 0 | LufyCZ / gpt-6.1-sol / high | 2004405.33 net, flat; standalone exact parity |
| 2026-11-08 03:38–03:39 / band ±1000, planning weight 1.5, iteration 0 | LufyCZ / gpt-6.1-sol / high | 2454768.70 net, flat; standalone exact parity |
| 2026-11-08 03:39–03:40 / frozen native CLI + Python reference | LufyCZ / gpt-6.1-sol / high | Every result field matches; target exceeded |
