# r0-20261107-114338z-qi-withdrawal — QI filter

| Pole | Hodnota |
| --- | --- |
| ID / round / author | r0-20261107-114338z-qi-withdrawal / playground / GPT-6.1 Sol medium |
| Branch | experiments/r0-20261107-114338z-qi-withdrawal |
| Status / decision | planned / pending |
| Parent / baseline | Frozen train-selected plan03 inventory maker hash/soft; own-off control if implementation differs. |
| Code / promoted artifact | not implemented / none |

## 1. Hypotéza

QI gate improves fill quality and net PnL versus identical inventory-controlled alpha-off maker.

**Baseline:** Frozen train-selected plan03 inventory maker hash/soft; own-off control if implementation differs.

**Parameters and preregistered selection:** qty1/H90,fixed inventory policy,no price skew/IOC/OFI. QI aggregated market-only best depth. side quality=s*QI; three pooled train quantile off/add pairs Q20/Q40,Q30/Q50,Q40/Q60. Callback-weighted fit after5s; choose highest train PnL,tie first pair. Labels mid(t+5ms+h)-mid(t+5ms),h50/250/1000ms,naive zero,purge boundaries. Last causal mid at/before target.

**Success criterion:** correct private ledger, zero penalty, positive aggregate delta and positive delta in BOTH later validation blocks; trading candidate also positive net PnL vs no-trade at qty1; signal needs fill-quality evidence. Failures/sparse evidence archive; no profitability assumed.

**Data/protocol:** [split-plan.json](split-plan.json) fixes hash and40/60/80% chronological boundaries. Bundled sample provenance unknown, previously inspected aggregates; development evidence only. Common5s train warmup; validation uses entire causal prefix, zero prior trading/inventory. Standard isolated-prefix inclusive E plus EOF pending drain; not continuous-live PnL. Final80-100% NEVER run in this batch. Fit/choose only train, freeze before both validation windows; purge post-latency labels. Full file byte hash and prior known endpoints do not inspect final trading outcomes.

## 2. Čo funguje a ako to funguje

**Proposed, unverified.** Standalone one BaseStrategy subclass, integer orders, market-only aggregated L1, private per-match inventory, pending-send/cancel/modify reservations, H90. Identical baseline/candidate5ms/20tick/100/1000/10000. Core/API verified by source and tests before economics. Source reports remain original and hashes recorded. Plans01/02 are ongoing external prerequisites: validate own equivalent or pin verified output; reuse optional. Helpers may be new/local, final strategy standalone.

Diagnostics: PnL/delta by block, maker/taker matches/volume, filled IDs versus matches, ledger parity, wait/cancel/reject, post-fill markouts with horizons/censoring, TW abs inventory/q95, drawdown sampling, penalty, terminal sweep/EOF, runtime. Signal metrics include causal label/naive predictor. Missing metrics explicitly unknown.

## 3. Výsledky po spustení

**not run**

### Reprodukcia a dôkazy

Immutable runs/<run-id>/strategy.py actually executed, exact command.txt, provenance.md with source/data/environment/commit/settings/params/role/baseline hashes and UTC, original result.json/metadata.json/stdout/stderr/status/runtime, supporting diagnostics. Commit source before measuring or preserve exact diff. All trials retained; large data/logs ignored.

### Merania

| Window/run | Baseline PnL | Candidate PnL | Delta | Penalty | Volume | Inventory | Runtime |
| --- | --- | --- | --- | --- | --- | --- | --- |
| not run | — | — | — | — | — | — | — |

### Záver a rozhodnutie

pending/not run. Respect full market-experiment skill and AGENTS.md. Commit checkpoints<=30min, no squash/rebase/force-push; preserve useful alternatives. Root centrally coordinates index and --no-ff merge to main; keep branches. No push/submission/final selection; private repo/access unverified.

### Priebežné pokusy

| UTC/run/commit | Attempt | Outcome |
| --- | --- | --- |
| registration before code/runs | hypothesis, selection budget and windows fixed | not run |
