# r2-20261107-230400z-hb25-gauntlet-execution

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

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Stress pending sends/cancels, reject/partial-fill accounting and take/replace at 5ms. Use targeted synthetic histories plus at most two narrowly justified execution alternatives. Avoid refresh-clock/reload-hysteresis mechanisms already researched concurrently.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline_hb25.py, SHA256 80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da. User corrected exact target to attached regime-switch IFJ with gated HB25. Prior181377 baseline belongs to another policy and is not this target. Hidden validation score is excluded from tuning; user-estimated public full490k is unverified and is not WF evidence.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. IFJ literals state first1350s fit; HB25 learned literals require separate provenance/availability audit before causal-score claims. Never invent availability; unresolved provenance limits to technical evidence until resolved. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Proposed, not measured. Worker fills concrete hypothesis and predeclares alternatives before running. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

Technical findings completed and integrated on main. Corrected economic runs are blocked by the documented HB25 training scope; no promotion. Detailed actual results and provenance follow below.

## Source correction before new measurements

User supplied exact standalone strategy on2026-11-07; parent compared AST and found a different IFJ policy with an extra HB25 volatile-state trigger. Original attempts stay with original IDs; no relabelling. This new report is registered before corrected-source measurements.

### Concrete technical hypothesis before checks

Dominik Huml / gpt-6-astra / high. The corrected model uses the same optimistic cancel-capacity release in its quote and take consumers, now also reached by HB25 gated takes. Test whether a fill during the 5ms cancel delay causes transient inventory above 100, and whether retaining cancel-pending exposure removes this constructed failure. One standalone alternative, `reserve_cancel.py` with `RESERVE_CANCEL=1`; 0 preserves parent execution. No feature/weight changes. Six bounded lifecycle/property tests and actual native-engine histories; no market edge inferred.

Economic runs are blocked before execution: exact HB25 coefficient/intercept match to the retained full-R2-train fit contradicts availability before the requested scoring folds. No fixed model timestamp is invented.

### Actual corrected-source results

**Technical evidence complete; economic evaluation blocked; no promotion.** Seven checks passed, with 600 partial-fill/cancel histories, 234 bounded sizing/flag-off equivalence cases, six native latency-boundary histories and six native terminal-event histories. See [test output](synthetic-test-output.txt), [exact evidence](synthetic-evidence.json), and [verdict](verdict.json). All work: Dominik Huml / gpt-6-astra / high.

Exact original [baseline_hb25.py](baseline_hb25.py), SHA256 `80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da`, is byte-preserved from registration commit `8b4742ed519a976d061786df0ee337bee7d7d540`; [extraction provenance](baseline_hb25.provenance.json). [reserve_cancel.py](reserve_cancel.py) changes only `_expo`, `_side`, `_take`, `_jtake` plus `RESERVE_CANCEL`; all original constants and other methods are AST-identical ([source check](source-check.json), [diff](mechanism.patch)). No weights or learned features changed.

Observed lifecycle: quote sent at1us accepts5001us. At6000us cancel and replacement take are requested; they activate11000us. A40-lot fill at10999us is still possible. Baseline then fills its100-lot take and reaches140; actual private-callback unwind restores100 at16000us, with50 penalty. A market fill at11000us or11001us cannot hit the canceled quote because due user actions run first. The reserve alternative avoids this constructed overshoot but can delay or suppress replacement takes. This is a risk-policy tradeoff, not an engine timing defect or proof of positive market edge.

Actual public callback check uses unchanged IFJ and HB25 calculations, a controlled already-active volatility gate, symmetric100-lot touch queues and a1000-lot aggressive-buy trade. IFJ forecast0.366623 is below its0.65 take threshold, HB25 forecast0.884198 exceeds0.8 and alone triggers the take path. Baseline sends once; reservation withholds it while cancel is pending. On the next qualifying callback, `n_hb` increments again while the existing IOC prevents a second send. Therefore `stats()['hb_takes']` counts trigger attempts, including blocked sends; do not interpret it as actual IOC order or fill count. The alternative retains this existing diagnostic behavior.

Actual engine send rejection cleans the order ledger; partial IOC fills40 then cancels60 residual, leaving inventory40; cancel issued before send acceptance produces accepted5001us then canceled5002us without reviving quote capacity. Filled orders followed by late cancel rejection do not double count inventory. These bounded histories do not prove arbitrary interleavings, live-server equivalence or private-feed redelivery safety.

### Provenance blocker established from retained source

All25 `COEF_HB` literals and `INTERCEPT_HB` exactly match [hb25-train-fit.json](hb25-train-fit.json), extracted from cached `origin/main` commit `c56823e4469b73583b45315204eb4f19d03add75`, path `experiments/r2-20261107-202500z-hb5-vol-extension/results/train_fit/fit.json`. It reports1290711 training rows on `[67,3600000000)`us, last training row3598990512us with1005000us label support, ending3599995512us. [provenance-audit.json](provenance-audit.json) records exact correspondence. Parent pnl-max report explicitly says its literal all-R2-train weights are preserved and the historical WF evaluator replaces them with prefix fits. The stale Round1 comment in an inherited source is not authoritative against this exact fit match.

These fixed HB25 weights are not available before first score1350000041us and overlap every requested scoring fold. **Zero corrected economic runs; baseline/candidate run IDs are null.** No availability timestamp is supplied, and no hidden-validation or approximate full-public score is used for tuning/comparison. A verified dual-model causal fitter and fresh paired baseline would be needed to measure the intended protocol. That would change the fitted model, so this lane does not silently substitute weights. Original IFJ historical extraction provenance remains separately unresolved.

Recommended concrete artifact: [check_execution.py](check_execution.py), with the source snapshot and bounded failure trace. Keep the one reservation variant as an unmeasured technical alternative, not a promoted strategy. The original wrong-target runs and their negative economic verdict remain exclusively in the [old report](../r2-20261107-230000z-gauntlet-execution/README.md); none transfers to this corrected model. Parent handles catalog/runtime integration.

### Parent integration verification

Dominik Huml / gpt-6.1-sol / high re-ran the merged seven-test suite on main: native7/7 passed. A supplementary Python-reference invocation passed6/7 and failed the deliberate native-backend assertion in `test_native_latency_race` before that test's race assertions; this suite does not claim reference race parity. The inventory lane separately checks its own risk scenarios in both engines. No measured strategy or immutable run bytes changed.
