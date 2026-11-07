# r0-20261107-114338z-l1-ofi — Standard L1 OFI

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
| ID / round / author | r0-20261107-114338z-l1-ofi / playground / GPT-6.1 Sol medium |
| Branch | experiments/r0-20261107-114338z-l1-ofi |
| Status / decision | completed / archive |
| Parent / baseline | Frozen train-selected plan03 maker hash/soft and own-off matched control. |
| Code / promoted artifact | [strategy.py](strategy.py), self-contained prototype / none |

## 1. Hypotéza

Standard signed L1 OFI improves passive fill quality and PnL against identical alpha-off maker.

**Baseline:** Frozen train-selected plan03 maker hash/soft and own-off matched control.

**Parameters and preregistered selection:** qty1/H90,no QI/IOC/price skew. Standard bid up+B,same B-Bprev,down-Bprev; ask up+Aprev,same Aprev-A,down-A. Corrects algebraic ask sign error in deep report/initial ignored plan BEFORE any runs; original reports preserved. tau50/250/1000ms decayed sum/depth EWMA same tau,clip+-10,train abs(x) enterQ50/exitQ25; side s*x add>=-exit,cancel<-enter,keep between. Select highest train PnL,tie smaller tau. Label mid(t+55ms)-mid(t+5ms),purged,naive zero. No combinations.

**Success criterion:** correct private ledger, zero penalty, positive aggregate delta and positive delta in BOTH later validation blocks; trading candidate also positive net PnL vs no-trade at qty1; signal needs fill-quality evidence. Failures/sparse evidence archive; no profitability assumed.

**Data/protocol:** [split-plan.json](split-plan.json) fixes hash and40/60/80% chronological boundaries. Bundled sample provenance unknown, previously inspected aggregates; development evidence only. Common5s train warmup; validation uses entire causal prefix, zero prior trading/inventory. Standard isolated-prefix inclusive E plus EOF pending drain; not continuous-live PnL. Final80-100% NEVER run in this batch. Fit/choose only train, freeze before both validation windows; purge post-latency labels. Full file byte hash and prior known endpoints do not inspect final trading outcomes.

## 2. Čo funguje a ako to funguje

**Implemented and mechanically tested; economic overlay failed on this development sample.** Standalone one BaseStrategy subclass, integer orders, market-only aggregated L1, private per-match inventory, pending-send/cancel/modify reservations, H90. Identical baseline/candidate5ms/20tick/100/1000/10000. Core/API verified by source and tests before economics. Source reports remain original and hashes recorded. Plans01/02 are ongoing external prerequisites: validate own equivalent or pin verified output; reuse optional. Helpers may be new/local, final strategy standalone.

Diagnostics: PnL/delta by block, maker/taker matches/volume, filled IDs versus matches, ledger parity, wait/cancel/reject, post-fill markouts with horizons/censoring, TW abs inventory/q95, drawdown sampling, penalty, terminal sweep/EOF, runtime. Signal metrics include causal label/naive predictor. Missing metrics explicitly unknown.



Implementation details: `features.py` is embedded in each standalone candidate. Quantity1, H90,
train-selected inventory participation soft cap25, best market prices unchanged, LIMIT only.
Quality=`side_sign*x`; an existing quote survives quality>=-enter, a new quote requires
quality>=-exit. All pending/live/cancel reservations remain in the frozen parent ledger.
`alpha_enabled=False` retains identical feature updates and reproduces plan03 alpha-off economics.
The engine only trades after the harness activation boundary; `on_warmup` updates features once
per prefix callback. No timestamp/count surrogate is used for warmup or decay.

Continuous-time feature units: impulse lots, decayed sum lots, depth mean lots, normalized x dimensionless.
`F=exp(-dt/tau)*F+impulse`, depth uses the same elapsed-time EWMA, x clipped±10. dt0 has decay1.
Empty side resets previous OFI book, ages F, holds last depth scale, exposes x0; trade impulses still
accumulate. Recovery initializes previous book without synthetic OFI. Market-only filtering cannot
recover market levels hidden by snapshot cutoff or remove all shared-book intervention effects.

Corrected OFI ask signs were preregistered before implementation: up +previous ask quantity,
same previous-current quantity, down -current ask quantity. The original deep report has reversed
ask price-change signs; original report preserved. Source hashes and pinned plan01/03 references:
[sources.json](sources.json). Market-flow requires BOTH owners market and sums all matches with ask+/bid-.

Checks: [tests.txt](tests.txt), [tests-new-data.txt](tests-new-data.txt), [tests-new-data-launch.txt](tests-new-data-launch.txt).
Ten synthetic tests cover all price directions, levels/owners, empty/recovery, dt0, trade signs and
multi-match quantities, fixed hysteresis, pending reservations, fresh-data manifest/no-overwrite/launcher.

### Ready for new data

`prepare_new_data.py` creates a fresh, non-overwriting workspace without fitting or trading.
It hashes arbitrary new input, freezes40/60/80 chronological windows and common5s warmup,
reserves final, and copies the standalone strategy plus fitting/replay helpers. Each `run.py`
invocation records source/manifest hashes, exact command, stdout/stderr, status and runtime;
trading uses the pinned harness's unique per-run source/result/metadata evidence. A prepared
strategy initially contains archived sample thresholds; new tape profitability is unknown.

```bash
PYTHONPATH=. /home/metju/qminers-templated/.venv/bin/python experiments/r0-20261107-114338z-l1-ofi/prepare_new_data.py --data /absolute/new.csv --output /tmp/fresh-r0-20261107-114338z-l1-ofi --origin user-supplied --round unknown
/home/metju/qminers-templated/.venv/bin/python /tmp/fresh-r0-20261107-114338z-l1-ofi/run.py fit
```

Use a new registered research ID/isolated workspace and declare selection before testing new economic
hypotheses. The interface does not authorize submission or automatically evaluate reserved final.

## 3. Výsledky po spustení

**Completed / archive.** Both predeclared later blocks have negative matched PnL delta. The code is
retained as a functioning prototype for new data; this is not a promoted strategy or a private-robustness claim.
No additional old-sample search was scheduled after the user's priority changed to new-data readiness.
Already-active CLI/observer/selected-tau diagnostic jobs were allowed to finish. No combined signal was tested.

### Frozen selection and exact evidence

Frozen tau=1000ms, soft25, enter=0.82475955684941338, exit=0.37898641450101078.
Standalone SHA256 `f1425af14d2177352ad6b91252aaa94bdb8efc22bdb3e5c429e062ff29aacc18`; selection saved in [selection.json](selection.json) before validation.


Training baseline equals frozen plan03 soft25 exactly: PnL2619, volume4236, cash62535, inventory-6,
penalty0. Both own-off branches independently reproduce it. Baseline/candidate inputs/settings match;
configuration5ms latency/20ticks/100 penalty-free/1000 acceptance/10000per second.
Every run directory retains actually executed source, original result/metadata/PnL curve, command,
provenance/hashes/commit/lock/Python, stdout/stderr/exit/runtime; generated gate snapshots were committed
before the train sweep. Final winner/selection was committed before either validation.

### All training attempts

| Window/config | PnL | Delta vs off | Penalty | Filled IDs/volume | Final I / full-prefix absI q95 | End-to-end s | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| train / off | 2619 | +0 | 0 | 4236/4236 | -6 / 24 | 37.59 | [run](runs/20261107T120819-a5163920c7/result.json) |
| train / 50ms | 615 | -2004 | 0 | 1765/1765 | 11 / 24 | 45.64 | [run](runs/20261107T120858-1de6a069db/result.json) |
| train / 250ms | 1346 | -1273 | 0 | 2429/2429 | -13 / 24 | 48.55 | [run](runs/20261107T120945-b830f854ec/result.json) |
| train / 1000ms | 1785 | -834 | 0 | 2608/2608 | -10 / 24 | 46.12 | [run](runs/20261107T121035-f0cb90239f/result.json) |

### Chronological matched validation

| Window | Off PnL | Candidate PnL | Delta | Penalty | Filled IDs/volume | Final I / full-prefix absI q95 | End-to-end s | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation1 | 1277 | 708 | -569 | 0 | 1334/1334 | -2 / 22 | 65.92 | [matched comparison](validation1-comparison.json) |
| validation2 | 1308 | 723 | -585 | 0 | 1363/1363 | 9 / 15 | 73.85 | [matched comparison](validation2-comparison.json) |

Aggregate later-block delta = -1154. Final80-100% was NOT RUN.

The original result quantiles include zero-inventory prefix time and are explicitly full-prefix
statistics; active-only TW inventory quantiles were not separately computed. Sampled drawdown
is in each summary.json, using active1s PnL samples plus EOF endpoint. CLI runtime includes local
prefix preparation. `fills` counts filled IDs; observer matches/volume are separate.

No-trade is zero. Independent frozen03 official CLI+observer no-trade references on identical windows:
[train](../r0-20261107-114338z-one-lot-passive/runs/20261107T115508-f07003cc06/result.json),
[val1](../r0-20261107-114338z-one-lot-passive/runs/20261107T120943-8b7d4a24dd/result.json),
[val2](../r0-20261107-114338z-one-lot-passive/runs/20261107T120944-a51145744a/result.json).
Candidates have positive sample net PnL versus zero but fail the incremental signal criterion.

### Signal-only diagnostics

Target midpoint(t+55ms)-midpoint(t+5ms), piecewise last public state<=target; labels are purged55ms
before each block end. Feature observations use the first valid public callback at least5ms after
previous sampled observation;5s elapsed warmup. OLS with no intercept is fitted on train only;
validation MSE uses that fixed coefficient. Descriptive block slope is not used to retune/sign-flip
the gate. Naive prediction is zero. Train bucket edges remain frozen; inclusive bucket bounds can
overlap at exact ties, and out-of-train-range values are not included in bucket rows. All rows still
contribute to global MSE/correlation. Targets use midpoint diagnostics, not executable liquidation.

| Block | N | Correlation | Descriptive slope | Naive zero MSE | Fixed train OLS MSE |
| --- | --- | --- | --- | --- | --- |
| train | 285044 | 0.103427 | 0.010466 | 0.01653078 | 0.01635381 |
| validation1 | 142796 | 0.104934 | 0.010855 | 0.01728865 | 0.01709843 |
| validation2 | 142798 | 0.102645 | 0.010454 | 0.01637803 | 0.01620464 |

See [fit.json](fit.json), [signal-validation.json](signal-validation.json), and immutable
[train signal evidence](signal-runs/train-fit-01/provenance.json)/[validation signal evidence](signal-runs/validation-01/provenance.json).
They retain return buckets, observation staleness, thresholds, all3 tau training fits and status.
The 5ms reference staleness is at most5ms; the55ms target can be older across sparse intervals,
with maximum exact staleness recorded per block. No statistical significance claim is made.

### Fill quality, lifecycle and endpoint diagnostics

| Window/role | Official CLI / private-ledger parity | Maker/taker matches | 50ms maker markout ticks (covered/censored) | Fill-ID/send / cancel/send | Evidence |
| --- | --- | --- | --- | --- | --- |
| validation1/off | True/True | 2148/0 | 0.587797 (2147/1) | 0.6361/0.3648 | [diagnostics](runs/20261107T121240-b839d87205/compact-diagnostics.json) |
| validation1/candidate | True/True | 1334/0 | 0.639535 (1333/1) | 0.5177/0.4823 | [diagnostics](runs/20261107T121404-37d1db55ea/compact-diagnostics.json) |
| validation2/off | True/True | 2184/0 | 0.582189 (2184/0) | 0.6492/0.3520 | [diagnostics](runs/20261107T121242-cd82391af0/compact-diagnostics.json) |
| validation2/candidate | True/True | 1363/0 | 0.622157 (1363/0) | 0.5236/0.4764 | [diagnostics](runs/20261107T121428-d2fb8f0ed0/compact-diagnostics.json) |

Compact observers never expose full engine state to the strategy. They replay exact measurement
snapshots and assert original official-CLI result equality, checking cash/inventory after every
private fill. Markouts use signed market-visible midpoint minus fill price at5/50/250ms, carry
piecewise last state and censor targets beyond scoring end; quantity1 makes per-match averaging
also per-lot averaging here. Each diagnostic includes match/volume roles, accepted/canceled/rejected
counts, send/cancel rates, mean/max fill wait, terminal full-book sweep, EOF delta and internal time.
Taker matches are measured rather than assumed impossible for LIMIT quotes after latency.
Quote spread at fill, queue-ahead and active-only inventory distribution are not implemented.
No extra old-data diagnostics were started after the user changed priority.

### Decision and limits

`archive`: the frozen overlay loses matched PnL in BOTH later blocks and aggregate. Positive standalone
sample PnL does not establish the signal contribution. OFI's positive post-latency predictive association
or flow's negative association is not proof of a profitable participation policy; no post-result
sign flip, grid expansion or combined signal was attempted. Reuse bounded correct feature mechanics,
standalone gates, private ledger, prefix scorer and new-data preparation interface. New tape and
execution behavior may differ. Sample origin remains unknown; private robustness, live response and
competition results are unverified. No push, submission, final selection or strategy promotion occurred.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
