# r2-20261107-230400z-hb25-gauntlet-compliance

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. Registration: gpt-6.1-sol / high. Assigned worker: gpt-6-astra / high.

## 1. Hypothesis

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Audit final standalone baseline against submission import/AST restrictions, size and callback/state bounds; native/reference parity on bounded synthetic streams, feature prefix-invariance and action-accounting checks. Prove concrete counterexamples; no economic tuning.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline_hb25.py, SHA256 80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da. User corrected exact target to attached regime-switch IFJ with gated HB25. Prior181377 baseline belongs to another policy and is not this target. Hidden validation score is excluded from tuning; user-estimated public full490k is unverified and is not WF evidence.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. IFJ literals state first1350s fit; HB25 learned literals require separate provenance/availability audit before causal-score claims. Never invent availability; unresolved provenance limits to technical evidence until resolved. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Premeasurement corrected-target plan, 2026-11-07 23:04 UTC, Dominik Huml / gpt-6-astra / high.
Run the same four bounded synthetic tape generators against the exact corrected bytes. Test known-rule
AST/import restrictions, construction, native/reference callback/action/feature parity, independent
private-fill accounting, and suffix invariance. Re-test old-target witnesses rather than transferring
findings. Add HB25 forecast/state tracing and examine its training evidence. No coefficient changes,
parameter variants or economic runs. Accepted observable rules: delivered market flow is accounted,
expired buffers can be retired even with an absent side, and cancellation remains live until confirmed.
Methods: feature-verification L0/L1/L2, actual strategy consumers, deterministic histories and value
relations. Old findings are quarantined in the old experiment; a passing witness reproduction proves
only the actual corrected-source behavior. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

**Source correction confirmed. Audit the 37,937-byte exact user model `80123c78…ec9da`,
not the earlier `e20f…` policy. No strategy bytes or parameters were changed.**
The corrected model passes the documented static checks and ordinary bounded parity checks,
but it has a reproducible HB25 callback crash. It is not certified submission-ready.

| Finding | Actual evidence | Consequence / limit |
| --- | --- | --- |
| HB25 flow compaction crashes | `hb-compaction-native/outcome.json`, `hb-compaction-reference/outcome.json`; same synthetic tape hash | 50,001 market trades at timestamp 2us, then callbacks at 100003/100004us produce `IndexError` at baseline line 738 in both engines. No market-frequency claim. |
| Pending cancel does not reserve inventory | `evidence-02/cancel-race.csv`, four rows, native/reference receipts identical | Resting buy fills 100 before cancel; replacement then fills 99 before its cancel. Inventory reaches +199. This breaches the strategy's nominal free band, not the engine hard limit1000. |
| One-sided callbacks bypass expiry | `evidence-02/one-sided-growth.csv.gz`, 42,005 events | 21,001 insert entries retained, 20,501 older than500ms. Restoring the ask side trims history to499 in one callback, proving deferred linear work as well as retained state. |
| One-sided callbacks drop delivered flow | `evidence-02/empty-side-flow.csv`, four rows | Market buy of20 removes the ask; `cf` stays0 after replenishment. The early return also bypasses `_hb`; neither forecast consumes that delivered batch. Changing this feature contract needs a matching fitter. |
| HB25 fixed weights use future fold data | `hb-provenance.json` | All25 coefficients and intercept exactly equal the saved all-R2-train fit [67,3600000000)us. Availability at1350000000us is invalid. |

The crash root is baseline lines740–748: with `hb_fp[0] > 50000` but `hb_fp[4] == 1`,
`cut = 0`. Deleting `[1:0]` removes nothing, while subtracting `cut - 1` **increments every pointer**.
The observed fast pointer becomes50003 with array length50002; the next `_hb` indexes outside it.
Recommended first repair: only compact when there is a removable old prefix (`cut > 1`), then
subtract the actual removed length and re-run the retained witness and ordinary parity suite.
This recommendation was not applied to the baseline. Existing IFJ compaction has an additional
slow-pointer guard; the HB25 copy lacks it.

The cancellation witness is deletion-minimal among its four rows (single-row deletions were tested,
recorded in `evidence-02/minimization.json`); it is not a claim of globally minimal prices/volumes.
Its final inventory is199 and penalty0 because EOF has no subsequent elapsed interval; the longer
seed703 replay demonstrates accrued penalty. Final inventory/cash/fill accounting still reconciles.
Potential fixes must treat cancellation as live until confirmation and account for old fills during
replacement latency. There is no claim that eliminating this risk improves economic performance.

**Passing evidence.** Four deterministic602-event streams (seeds7,41,703,20261107) pass exact
native/reference equality of public/private/action/IFJ feature traces, final results and live strategy
orders. Independent signed private fills reconcile inventory, cash, volume and distinct filled IDs;
accepted, partial, filled, canceled and rejected events are exercised. Altered future suffixes preserve
all pre-cutoff traces. Uninstrumented runs reproduce the observed final results/orders.
`evidence-03-hb-trace/summary.json` repeats these checks with explicit HB25 prediction and flow/mid
pointer tracing: 594/599/535/562 HB callbacks, including positive and negative forecasts, match exactly
and are prefix invariant. These are bounded deterministic properties, not a proof over all histories
or the server implementation. No separately refitted coefficients were used.

The AST scan finds only `math`, public `simulator.models`, and `BaseStrategy` imports; one
no-argument subclass calls its base initializer. No known prohibited call/attribute appears.
The organizer's complete server checker is unavailable: passing this scan does not certify acceptance.
The normal callback loops over visible **orders**, not20 objects (20 denotes price ticks), delivered
trades, own orders and expired history. Rolling windows and periodic trimming provide no fixed
per-callback/event-count ceiling; enabled HB25 has60s mid history and10s trade history. Research
recording defaults toNone. No2GB/15-minute server-budget certification or performance benchmark.

**Weight provenance.** At pinned local ref `c56823e4469b73583b45315204eb4f19d03add75`,
`experiments/r2-20261107-202500z-hb5-vol-extension/results/train_fit/fit.json` exactly matches
COEF_HB/INTERCEPT_HB. It records1,290,711 training rows, first60000857us, last3598990512us,
and label extension1005000us (last label3599995512us). The pnl-max report explicitly preserves these
all-train literals while its evaluator refits each fold. The source's Round1 comment is stale.
This is artifact correspondence and historical fit evidence; the fit was not re-executed here.
The IFJ1350s extraction/fit discrepancy remains unresolved. No causal coefficient-OOS claim is made.

**No economic measurement.** Baseline/candidate `experiment.py` run IDs: none. Folds, paired deltas,
market penalty/fills/inventory/sampledDD: not measured. Synthetic result fields are retained only as
accounting receipts. The hidden-validation score was excluded; the estimated public-full score was
not used. No validation/test data, market tape replay, refit, parameter sweep, submission or promotion.

| UTC / attempt | Member / model / effort | Result |
| --- | --- | --- |
| 23:04 / corrected evidence-01 | Dominik Huml / gpt-6-astra / high | Known-rule audit +4 seeds, native/reference, prefix and accounting pass |
| 23:04 / corrected evidence-02 | Dominik Huml / gpt-6-astra / high |3 counterexamples reproduced on actual native/reference engines; recovery control passes |
| 23:05 / HB compaction | Dominik Huml / gpt-6-astra / high | Expected callback `IndexError` reproduced in both engines; exact tracebacks retained |
| 23:05 / evidence-03-hb-trace | Dominik Huml / gpt-6-astra / high | Explicit HB forecast/state trace parity and prefix invariance pass, four seeds |
| 23:06 / provenance | Dominik Huml / gpt-6-astra / high | Exact match to all-train fit; first-fold availability disproved |

Decision: **retain technical findings; no automatic promotion**. Recommended concrete artifact:
`hb_compaction.py` plus its two engine receipts and exact compressed synthetic CSV. Parent should
repair the pointer corruption before relying on this model as a general standalone strategy; coordinate
cancel-exposure changes with the execution lane and use a matching fitter for changed flow features.

Reproduction (fresh output directories; scripts refuse overwriting attempts):

```bash
PY=/home/dev/projects/personal/qminers-templated/.venv/bin/python
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PY" experiments/r2-20261107-230400z-hb25-gauntlet-compliance/audit_hb_trace.py --output /tmp/hb25-audit-new
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PY" experiments/r2-20261107-230400z-hb25-gauntlet-compliance/counterexamples.py --output /tmp/hb25-witnesses-new
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PY" experiments/r2-20261107-230400z-hb25-gauntlet-compliance/hb_compaction.py --output /tmp/hb25-crash-native-new
QMINERS_PYTHON=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$PY" experiments/r2-20261107-230400z-hb25-gauntlet-compliance/hb_compaction.py --output /tmp/hb25-crash-reference-new
```

Native was built in this checkout with `UV_CACHE_DIR=/tmp/ifj-compliance-uv
UV_PROJECT_ENVIRONMENT=/home/dev/projects/personal/qminers-templated/.venv OPENBLAS_NUM_THREADS=1
OMP_NUM_THREADS=1 uv run --no-sync --extra native python build_native.py`. The existing environment
was used without synchronization. Each native run asserts the backend; reference runs use a separate
QMINERS_PYTHON=1 process. Simulations/builds ran sequentially. All file hashes and commands are
in receipts; large inputs/traces are losslessly compressed with byte hashes in `archive-manifest.json`.
The ancestor registration8c13142a was verified from clean initial HEAD0449c50c. Corrected registration
8b4742ed was imported via exact `git show` files without switching/resetting/merging. No catalog/runtime
edits. Generated catalog sections await parent refresh.


## Source correction before new measurements

User supplied exact standalone strategy on2026-11-07; parent compared AST and found a different IFJ policy with an extra HB25 volatile-state trigger. Original attempts stay with original IDs; no relabelling. This new report is registered before corrected-source measurements.
