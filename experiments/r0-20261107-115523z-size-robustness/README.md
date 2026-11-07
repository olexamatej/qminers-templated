# r0-20261107-115523z-size-robustness

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / round / author | r0-20261107-115523z-size-robustness / playground / Codex |
| Branch | `experiments/r0-20261107-115523z-size-robustness` |
| Status / decision | blocked / pending (technical implementation verified; economics awaits baseline03) |
| Parent | [verified lifecycle](../r0-20261107-114016z-order-lifecycle/README.md), commit 2de69a9, strategy SHA ee393f116bd64799b008e4062635c669de658998e0e5a0c1df58b82a0a86e912 |
| Economic baseline | [03 one-lot](../r0-20261107-114338z-one-lot-passive/README.md): measured frozen evidence unavailable at registration |
| Artifact | [strategy.py](strategy.py); no promotion |

## 1. Hypotéza

Maker economics survives q1 and train best-depth fractions 1%,2.5%,5%, rounded down and capped at 5; no other mechanism changes.

No predictive model. H90, integer q>=1 only with capacity. Each mechanism has its own branch/worktree. Separate controls disable participation, price skew and IOC; size comparison fixes all three off. No factorial sweep. Risk success uses strict PnL criterion, no loss tolerance: zero penalty, correct ledger, positive aggregate delta and delta in BOTH later blocks, positive net PnL at q1. IOC additionally requires lower drawdown or terminal liquidation cost; prevention of nonexistent penalty is insufficient. Size needs positive q1 economics and nonnegative PnL/volume at all declared sizes, without claiming exact scalability.

Data protocol: copied split-plan.json from 03; bundled sample is previously inspected development data of unknown round. Train only fitting/selection; two isolated causal-prefix validation windows; final80–100% reserved and never run. Common5s warmup, no pre-window trading, EOF pending drain disclosed. If baseline03 evidence is absent, implement/test independently but do not tune/run economic comparisons or claim promotion.

## 2. Čo funguje a ako to funguje

Technically verified in contracts-05; economic mechanism unverified. Reuse pinned lifecycle ledger and conservative per-side reservations, including sends/cancels/modifies and IOC. Same-price keep and reduction use existing-order capacity; new sends use remaining room. No tape-end flatten. See strategy.py parameters. Original reports preserved; CORE §5.3/7/10 and simulator source are authority for accounting/execution.

Parameters: `all policy flags=False`, H90,q1. calibrate.py replays only causal train prefix with no orders, collects event-weighted market best depth per available side, stores median/fractions/floor/cap5 and emits q1/1%/2.5%/5% snapshots. Duplicate rounded sizes remain explicit. No sample calibration run while baseline03 is missing.

The standalone file has one no-argument BaseStrategy subclass and only public simulator imports. Inherited reference ledger preserves fill-only accounting and pending modify quantity; max16 active IDs. It assumes engine private events are delivered exactly once. Market snapshot filtering cannot recover prices hidden by own orders. No unknown-tape-end flatten. Configuring soft75 is legal without panic; panic ordering is validated only when valve is enabled.

[diagnostics.py](diagnostics.py) observes private-event timing for time-weighted inventory, q95 and time above100, public/private sampled drawdown, terminal sweep contribution, PnL/volume, visible own share, all-trade volume share including EOF user matches, fill midpoint markout5ms with explicit observation delay/EOF censoring, and IOC send-best slippage/midpoint concession/volume. Diagnostics are local research helpers and are not imported by the strategy. Full matched counterfactual shared-book change is **not implemented**; consumed IOC market volume and observed depth share are proxies. Drawdown misses extrema between public/private events. Slippage references send-time visible market liquidity, not a promise of fill cost.

## 3. Výsledky po spustení

**Technical implementation verified; economic comparison: not run.** Baseline03 is registered but has no frozen measured report/artifact on main at registration. Own alpha-off control is implemented; its equivalence to future baseline03 is unverified. To continue economics, pin measured03 source/hash, establish execution equivalence (or report this as a separate maker), then run the declared train and both validation windows. Final80–100% remains reserved; no sample replay/calibration/holdout use occurred here. No promote/archive economic decision is manufactured; `blocked / pending` records this concrete prerequisite.

| Evidence | Actual result |
| --- | --- |
| [contracts-05](runs/contracts-05/stderr.txt) | 12/12 pass on final source; ledger parity with real engine, reservation races, partial IOC residual, EOF fill, integer capacity, soft75 and invalid-panic guard |
| [direct engine results](runs/contracts-05/engine-results.json) | EOF IOC risk case I78, volume82; partial IOC residual I1; fill during cancel latency I2; all penalty0; exact synthetic tapes and local diagnostics retained |
| [smoke-02 baseline](runs/smoke-02-baseline/result.json) / [candidate](runs/smoke-02-candidate/result.json) | Both PnL+2, delta0, volume2, fills2, finalI0, absI q95=1, penalty0. q1 CLI integration only; IOC does not trigger and higher thresholds are not exercised by this fixture |
| [prior contracts-02](runs/contracts-02/stderr.txt) / [contracts-04](runs/contracts-04/stderr.txt) | 9/9 and 12/12 pass; preserved intermediate snapshots |
| smoke-01 baseline/candidate | Both PnL+2, delta0, penalty0 on preceding guard version; retained, not overwritten |

Each run has exact command, immutable snapshot, data/source/engine/lock hashes, Python version, code revision, elapsed seconds, exit code and stdout/stderr. CLI runs preserve original result.json/metadata.json/pnl.csv. Direct contracts preserve SimulationResult dumps and exact synthetic tapes rather than inventing CLI metadata. Reports cannot infer scalable profit or private robustness from these fixtures. IOC risk fixture deliberately buys80 as a scripted inventory seed; it is a contract test, not the default q1 trading strategy.

### Reproduction

From repository root, Python3.13 and uv.lock dependencies:

```bash
PYTHONPATH=. .venv/bin/python experiments/r0-20261107-115523z-size-robustness/test_strategy.py
.venv/bin/python experiments/r0-20261107-115523z-size-robustness/run_evidence.py contracts-retest-01
.venv/bin/python experiments/r0-20261107-115523z-size-robustness/run_smoke.py smoke-retest-01
```

Runners refuse to overwrite run directories; use new IDs. Direct test writes engine-results.json beside the test, so immutable retained evidence should be produced through run_evidence.py. Actual original absolute commands and timings are in `runs/*/command.txt` and `provenance.json`; their worktrees remain available. For economic isolated windows after baseline03 is pinned, use [validated harness](../r0-20261107-114016z-validation-harness/harness.py) with this split-plan.json and an explicit alpha-off matched baseline. No trade before activation; exact prefix and EOF-drain semantics must remain identical.

### Attempts and limitations

- Registered before measurement, isolated branch/worktree per mechanism; original reports and other work untouched.
- contracts-02: initial contracts passed; contracts-04 added diagnostic checks and saved direct engine results. Risk experiment also retains contracts-01 failed helper probe (wrong engine attribute), corrected to `_inventory`/`_cash`, plus contracts-03 12/12 pass.
- Code review found soft75 was incorrectly rejected even with panic disabled. Fixed guard and added regression; final contracts-05 and smoke-02 pass. No economic tuning followed.
- [sources.json](sources.json) pins original hypothesis documents and reference implementation; organizer/API behavior is distinguished from proposed economics.
- train-fitted median/selected soft, economic drawdown, IOC benefit, replay-size effect, validation deltas and private robustness: **not run / unknown**. Technical scripts and policy controls are ready; no profitable contribution claimed.
- No promotion, push, submission or final selection. Private repo/antoninkriz Read access remains unverified.


After baseline03 prerequisite, explicit train-only sizing command (new output directory):

```bash
PYTHONPATH=. .venv/bin/python experiments/r0-20261107-115523z-size-robustness/calibrate.py experiments/r0-20261107-115523z-size-robustness/split-plan.json /home/metju/qminers-templated/data/sample.csv experiments/r0-20261107-115523z-size-robustness/calibration-train-01
```

This command is documented, **not run**. Calibration samples are event-weighted, both available sides; no midpoint/price outcomes determine size. The output stores median, exact integer sizes, cap and training bounds. Quantities are clipped again by live hard room, never raised to1 after a zero-capacity decision. Variant source snapshots must be committed and measured with new immutable run IDs. Equal rounded sizes are not independent robustness evidence.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
