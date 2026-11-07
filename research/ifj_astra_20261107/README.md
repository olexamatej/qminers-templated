# IFJ execution campaign — completed, no promotion

Dominik Huml / **gpt-6-astra / high**, 2026-11-07. Branch `experiments/r2-ifj-astra-20261107`. Starting source commit `4139a959b670905be7a3e971240eac216bfc7188`. Three parallel implementation workers used the same model/effort; one coordinator owned all remote submissions and campaign state.

## Decision

**Archive A/B/C as bounded research alternatives. Keep the existing IFJ incumbent.** None of 240 enabled candidates passed the preregistered >=2% aggregate gain, >=4/5 paired wins, penalty <=baseline+250 and max-fold sampled DD <=1.15×baseline. This is a negative result for these execution refinements on the selected development windows, not a general impossibility claim.

| Source / mechanism | Train WF PnL | Delta vs exact IFJ | Paired wins | Penalty | Max fold sampled DD | Lots | New full-tape PnL |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Exact submitted IFJ | 171682 | 0 | — | 250 | 3311 | 509057 | unavailable |
| A: marginal-price reach, gated only | 172092 | +410 (+0.24%) | 4/5 | 250 | 3201 | 509157 | unavailable |
| B: slow pooled online margin | 173101 | +1419 (+0.83%) | 4/5 | 250 | 3311 | 508005 | unavailable |
| C: gated signal reinforcement/reversal | 172210 | +528 (+0.31%) | 3/5, 2 ties | 250 | 3311 | 509061 | unavailable |

Historical `s5_SLIP1.5` scored 173027; it is a different source from the submitted baseline. Our numeric best is only 74 above that historical refinement and is not a demonstrated replacement. Historical continuous submitted IFJ full PnL469088 is prior evidence, not a new full measurement of these candidates.

## Hypothesis → mechanism → actual outcomes

- [A reachable edge](../../experiments/r2-20261107-213200z-ifj-reachable-edge/README.md): 72 variants price IOC limits from the actual visible marginal level and optionally cap quantity by depth. A .35tick extra safety haircut and fractional depth caps hurt; gated multi-level reach gives only +410. Stop A without another grid.
- [B online margin](../../experiments/r2-20261107-213200z-ifj-online-margin/README.md): 72 initial +24 preregistered adaptive variants. Only matured .5s directional residuals update a bounded EWMA; coefficients stay fixed. Fast adaptation loses; slower pooled adaptation reaches173101 but misses the 2% gate. Stop B.
- [C signal timing](../../experiments/r2-20261107-213200z-ifj-signal-timing/README.md): 72 variants shorten the50ms cooldown only on stronger/reversed/confirmed signals, retaining pending-order guards. Best172210, mostly tiny changes because available inventory capacity often remains binding. That capacity explanation is a hypothesis; no claim of measured missed-profit accounting. Stop C.

Exactly **247 completed remote native evaluations**: 216 initial enabled variants,24 adaptive B variants, exact baseline+repeat, no-IOC/no-quotes controls, and3 disabled-family controls. No failed economic evaluation. Transport retry counts by HTTP status: {502: 1, 409: 20}. Every attempt and retry is retained; no unsuccessful trial was deleted.

## Protocol and verification

Dataset SHA256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`; locked train `[67,3600000000)` us. Five expanding folds, initial fraction.375, distinct reset accounts and market-prefix reconstruction. [RESULTS.md](RESULTS.md) lists the exact scored microsecond boundaries. PnL is the sum of these reset accounts, never a continuous-tape total. Fixed original15-feature OLS fit uses first1350s; actual parent fit.py target is `mid(t+.5s)-mid(t)`, unlike the parent report's+5ms-offset description. This discrepancy is recorded, not silently repaired. No offline refit, label/prefix change or future-fold coefficients.

Fresh baseline171682 and exact repeat have identical five fold metrics and all five pnl.csv hashes. Each disabled A/B/C mechanism also reproduces those exact metrics/hashes. Returned backend is `simulator._engine_native` for every completed trial; identical execution config and fold boundaries, aggregate sums and uploaded-source hashes are asserted by `summarize.py`.

Local checks: A8, B7, C11 strategy synthetic tests and4 client tests. They exercise symmetry, causal maturity, bounded online state, timing, pending orders, disabled action parity,409/429 retry, ambiguous POST no-resubmit and accepted-job resume. They are not economic backtests. All economic runs used the remote HTTP service. Tests pin the captured exact baseline bytes rather than a concurrently changing parent strategy.py.

## Evidence boundary and replay

[runner-records/](runner-records/) contains the exact uploaded standalone source, a clearly labelled **client-generated request receipt**, untouched returned server JSON/outcome, job/run IDs, fold metrics, curve hashes and explicit full-tape status. The verified HTTP API exports outcomes, not original server filesystem request/build/fold-fit receipts. We do not fabricate environment, engine-source hashes, model recipes or remote request contents. Native-module identity is observed; complete native-build provenance is not exported. Server-side strategy upload identity is the client byte hash, not a separately signed server attestation.

Client receipts are intentionally outside canonical `experiments/runs/`, whose consumers require complete original runner requests. They were initially staged there, then moved intact after checking the dashboard/store schema. No originals were modified or erased; Git preserves that history. The standard generated experiment catalog links the research reports; [RESULTS.csv](RESULTS.csv) is the derived complete per-candidate table with all fold deltas, inventories, source hashes and both WF/full fields. `runtime.json` is the only campaign state owner.

The capability URL is read only from `RUNNER_URL` in process memory; no secret/poll URL is persisted. Reproduce captured candidates by passing their exact source to the documented remote upload API. Client manifests use explicit source/parameter combinations; baseline manifest is pinned to the captured source. `client.py` maintains bounded/adaptive inflight<=28, checks health every20s, retries409/429 and avoids ambiguous POST duplication. Independent FIFO research was allocated<=4 slots; our jobs are now drained.

## Full tape and scope

The user first explicitly requested whole-public-tape replay reporting, then deferred full-mode infrastructure. Every new candidate therefore reports full-tape PnL **unavailable**, reason: verified remote API only exposes WF and new full mode is deferred. No local economic substitute, extrapolation or fold sum is labelled full. Public R2 is exposed development data, not independent holdout. No organizer submission, promotion, active-strategy replacement, new HB5 sweep or full replay occurred.
