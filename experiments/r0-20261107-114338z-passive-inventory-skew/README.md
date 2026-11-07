# r0-20261107-114338z-passive-inventory-skew — Passive inventory participation skew

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Status: **completed / archive**. Sample development evidence retained; no `strategies/` promotion, submission, final-selection change or push.
Branch: `experiments/r0-20261107-114338z-passive-inventory-skew`. Registered main: `1a83d78`.
Parent: one-lot passive maker f1f9f4a; same engine, only participation gate changes.
Code: [strategy.py](strategy.py). Frozen source SHA-256: `b61ef37ac768bb4a4e4e4cd2c51446f488b6faa7782c64a927ce891ecb8faec7`.

## 1. Hypotéza

Participation skew improves net PnL versus identical no-soft-skew maker.

**Baseline:** Frozen one-lot-passive source/hash; record before runs.

**Parameters and preregistered selection:** qty1,H90,soft25/50/75; stop adding side at signed I>=soft. Select highest train PnL,tie lower inventory q95 then smaller soft. Freeze before validation. Strict PnL criterion, no risk-tolerance exception.

**Success criterion:** correct private ledger, zero penalty, positive aggregate delta and positive delta in BOTH later validation blocks; trading candidate also positive net PnL vs no-trade at qty1; signal needs fill-quality evidence. Failures/sparse evidence archive; no profitability assumed.

**Data/protocol:** [split-plan.json](split-plan.json) fixes hash and40/60/80% chronological boundaries. Bundled sample provenance unknown, previously inspected aggregates; development evidence only. Common5s train warmup; validation uses entire causal prefix, zero prior trading/inventory. Standard isolated-prefix inclusive E plus EOF pending drain; not continuous-live PnL. Final80-100% NEVER run in this batch. Fit/choose only train, freeze before both validation windows; purge post-latency labels. Full file byte hash and prior known endpoints do not inspect final trading outcomes.


## 2. Čo funguje a ako to funguje

Observed implementation: standalone one `BaseStrategy` subclass, quantity1, H90, no predictive alpha, no IOC and no price skew. Market orders at the best visible market price are aggregated. Valid two-sided uncrossed books quote their best bid/ask. Missing/crossed sides cancel existing accepted quotes. Same price keeps FIFO. A changed price sends cancel and waits for confirmation and another public callback before replacement. Pending sends and pending cancels keep their residual reservation; at most one order per side and two records total. Private per-match fills alone update inventory/cash; late failed cancels cannot resurrect terminal IDs. No tuple deduplication of distinct equal-valued fills. Cancellation of pending sends waits for acceptance and a subsequent public callback. LIMIT can take after latency; role volumes below measure this.

soft_cap25/50/75 suppresses the inventory-adding side at signed inventory >=soft; the reducing side remains eligible. Quantity remains1. All three were committed a0ca357 before measuring. Train PnL selected25 by the preregistered rule, frozen in0d6eac6 before either validation outcome. The final strategy is byte-identical to soft25.py and all measured selected snapshots.

Technical evidence: [five lifecycle tests](../r0-20261107-114338z-one-lot-passive/test_strategy.py) passed, including pending reservations, fill during cancel/late reject, FIFO against the real engine, empty/crossed books, H90/soft gate, and prefix warmup guard. [stderr](../r0-20261107-114338z-one-lot-passive/test-stderr.txt) preserves the result. The external plan02 contract was reviewed at source2df2e49; no unverified dependency was imported into the standalone strategy. The first10s diagnostic had38 private ledger checks and exact CLI/observer result parity. Each economic run additionally asserts private inventory/cash parity, <=one slot/side and each worst-case exposure <=90. Full result dictionaries from separate official CLI and read-only observer replays matched for every run.

[split-plan.json](split-plan.json) defines exact train5s activation and later windows. Prefix reconstruction preserves the book; zero prior trading/inventory makes the window score isolated. Standard EOF pending drain is included. The observer captures before/after drain, terminal sweep and the exact internal final time. Public post-fill midpoint markout is the first callback **at/after** fill+5/50/250ms, with actual delay, coverage and missing/end censoring recorded; it is not executable liquidation or a price at exactly the target timestamp. Cash+inventory-at-anchor, inventory drift and terminal sweep-minus-mid are separate diagnostics, not causal profit attribution. Official abs inventory q95 includes the inactive zero prefix; active-period TW |I| and maximum |I| are separately retained. Drawdown uses engine1s samples plus endpoint and can miss intrasecond excursions. Wall runtime includes local process contention.

Reusable code stays in experiments; source has only allowed simulator imports and bounded persistent state. Signal followers may copy the frozen alpha-off engine and must retain their own matched alpha-off control. No claim of deployed server equivalence or private-data robustness.

## 3. Výsledky po spustení

All runs below exited0, penalty0 and exact observer/official CLI parity. `fills` counts distinct filled IDs, whereas diagnostics separately count maker/taker matches and volumes.

| Window / role / run | PnL | Delta vs matched baseline | Fills / volume | Final I / official abs q95 | Active TW abs I / max abs I | Sampled drawdown | CLI wall s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| train / soft25 / [20261107T115509-6f5acebbbf](runs/20261107T115509-6f5acebbbf/result.json) | 2619 | +763 | 4236 / 4236 | -6 / 24 | 13.032 / 25 | 203 | 29.30 |
| train / soft50 / [20261107T115522-90c1182101](runs/20261107T115522-90c1182101/result.json) | 2261 | — | 4261 / 4261 | 19 / 48 | 31.721 / 50 | 467 | 35.68 |
| train / soft75 / [20261107T115524-191cce9a5a](runs/20261107T115524-191cce9a5a/result.json) | 1856 | — | 4286 / 4286 | 44 / 68 | 43.877 / 75 | 1005 | 36.93 |
| validation1 / soft25 / [20261107T121201-153f240ac7](runs/20261107T121201-153f240ac7/result.json) | 1277 | +95 | 2148 / 2148 | -12 / 21 | 11.038 / 25 | 182 | 32.16 |
| validation2 / soft25 / [20261107T121238-f01a5cfa87](runs/20261107T121238-f01a5cfa87/result.json) | 1308 | +0 | 2184 / 2184 | 4 / 13 | 7.907 / 23 | 64 | 71.15 |

Matched IDs/settings are in [comparisons.json](comparisons.json), complete measurements and diagnostics in [metrics.json](metrics.json), and every immutable run contains exact strategy/source snapshots, literal command, source/data/prefix/environment hashes, original result/metadata/pnl/stdout/stderr, runtime/exit status and compact diagnostics. Initial train provenance used pending baseline labels while controls ran concurrently; comparisons.json resolves those exact IDs without editing historical artifacts. Engine SHA dictionaries, data, prefix, windows, endpoint, settings and lockfile all match; branch HEADs differ because experiments are isolated. Every setting is explicit5ms/20ticks/100/1000/10000. Data CSV SHA256 is `dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08`, bundled source/round unknown and previously inspected in aggregate. Data and bulk logs remain ignored/shared locally; reproduction requires that input.

Later validation deltas are +95 and +0, aggregate +95. The strict local sample criterion was not met: both later deltas had to be positive.

Decision: **archive**. The available data are development sample of unknown origin; passing local criteria does not establish an appropriate private-round contribution or justify production promotion. Preserve the working mechanism and all wins/losses for fresh-data evaluation. No final80–100% trading or diagnostics were run. No additional tuning was attempted after validation, and no unmeasured private robustness is claimed.

### Reproduction

Use Python3.13 from repository root, with dependencies matching uv.lock. `harness.py run split-plan.json <train|validation1|validation2> strategy.py <NEW-RUN-DIRECTORY>` creates a fresh immutable official CLI snapshot; `observe.observe(new_run)` performs the separate parity-checked local diagnostic replay. Keep source `on_warmup` present. The exact original command for each CLI execution is in its command.txt. Helpers were pinned from technical plan01 sourceef123e4; custom read-only observe.py and the untouched engine are separately archived. [Tooling/source provenance](../r0-20261107-114338z-one-lot-passive/tooling-provenance.json) records hashes, parent commits and original research-report hashes. No network is required for strategy execution.

### Attempts and checkpoints

- f1f9f4a: freeze alpha-off maker before measurements; f923c4f: targeted tests and pinned observer/harness.
- a0ca357: freeze every preregistered skew setting;0d6eac6: train-only soft25 selection.
- 6c025f9 /7808e94: preserve all train controls/sweep evidence. All three settings and the first10s technical diagnostic remain discoverable.
- Later validation: frozen source only, no tuning, exact two windows; final commit delegated to root because this worker's .git remained read-only.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
