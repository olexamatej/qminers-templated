# r2-20261107-230400z-hb25-gauntlet-inventory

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

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Adversarially test position capacity, delayed fills, penalty and forced unwind on sparse/empty books. At most two bounded risk/sizing alternatives; avoid the concurrent inventory-value mechanism.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline_hb25.py, SHA256 80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da. User corrected exact target to attached regime-switch IFJ with gated HB25. Prior181377 baseline belongs to another policy and is not this target. Hidden validation score is excluded from tuning; user-estimated public full490k is unverified and is not WF evidence.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. IFJ literals state first1350s fit; HB25 learned literals require separate provenance/availability audit before causal-score claims. Never invent availability; unresolved provenance limits to technical evidence until resolved. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Premeasurement declaration (Dominik Huml / gpt-6-astra / high):
1. `reserve.py`: reserve cancel-pending remaining quantity until terminal acknowledgement, including cancellations sent within the current callback, for passive quotes, takes, jump takes and sniper capacity. Hypothesis: less transient over-band inventory and penalty; cost: missed fills during the 5ms cancellation interval. No inventory-value mechanism or forecast changes.
2. `sparse.py`: allow excess-position unwind on a one-sided book when the reducing side exists; block an unwind when its required side is absent. Hypothesis: avoid stuck excess positions and unnecessary penalty without changing ordinary two-sided decisions.
Verification: real strategy callback histories with delayed fill/cancel events and asymmetric/empty snapshots, plus same-protocol native market receipts. No learned features or weights change. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

**Technical findings established; causal economic measurement blocked. No corrected baseline or candidate market run IDs exist. No promotion.**

Worker: Dominik Huml / gpt-6-astra / high. The exact user source SHA256 `80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da` is retained byte-for-byte in `baseline.py`. It was retrieved from registration commit `8b4742ed519a976d061786df0ee337bee7d7d540` without switching/resetting/merging the checkout. The checkout remains `t3/inventory-capacity-risk`, originally HEAD `0449c50c`, a descendant of initial registration `8c13142a`.

### Why no corrected market score

`weight-audit.json` checks **every one of the 25 COEF_HB values and INTERCEPT_HB**, exactly, against the retained `hb25-origin-fit.json` from the HB5 volatility-extension train fit. Its recorded training interval is `[67,3600000000)`us, 1290711 rows, last training timestamp3598990512us and label horizon1005000us. Thus these literals use information through3599995512us, while the first requested scored fold starts1350000041us. The regime-switch source explicitly identifies these as r2-pnlmax literals; the prior volatility-extension report identifies them as the all-train refit. They cannot honestly be declared available at1350s. A verified causal dual-model fitter would be required for a different artifact; none was introduced here. The old IFJ extraction/fit mismatch also remains unresolved.

No hidden-validation score or user-estimated public full score was used for tuning/comparison. No suffix or full-tape replay was opened. Prior `181377` results belong to the wrong `e20f...` target and stay in the [old report](../r2-20261107-230000z-gauntlet-inventory/README.md); they are not HB25 results.

### Actual consumer evidence

Both alternatives retain unchanged forecast methods, HB25 method, coefficient literals and feature names. Disabled flags reproduce baseline on the bounded native histories. Full evidence: `verification.json`, `verification-reference.json`, `verify.py`, `verdict.json`; native and Python-reference evidence agree exactly apart from backend name.

| Synthetic mechanism | Corrected baseline | Alternative | Result |
| --- | --- | --- | --- |
| Requote at6ms; old bid fills8ms before cancel11ms; replacement fills12ms before guard cancel13ms | Peak inventory200, penalty50; forced unwind restores100 at17ms | reserve: peak100, penalty0 | Cancel-pending capacity bug reproduced on actual engine |
| Initial excess +/-150; reducing liquidity disappears6ms; first IOC expires10ms; reducing side alone returns12ms | Inventory remains +/-150; penalty150 through20ms | sparse: +/-100 at17ms; penalty120 | Early empty-side return prevents a feasible unwind retry |
| Both book sides absent, or required reducing side absent | Not an executable unwind | sparse submits none | No invented liquidity; both signs checked |
| Pending unwind / canceled unwind / repeat callback | One in-flight unwind | sparse waits for terminal event, then retries | Lifecycle behavior checked |

1098 bounded capacity cases per backend cover inventory[-100,100] in10-lot increments, both sides, remaining capacity/half/zero pending quantity, sent/live/cancel-pending states, and quote/take/jump consumers. Six empty/asymmetric snapshot cases per backend check send/no-send, quantity50, correct side, duplicate suppression and retry after cancellation. Native fixtures exercise actual5ms send/cancel matching, private fills, terminal cancellation and penalty accrual. No synthetic PnL is evidence of market edge. Checks are lane-local and outside normal CI discovery.

**Recommendation:** retain `sparse.patch` and its consumer checks for a robustness integration review. Retain `reserve.py` as a conservative risk alternative; its economic tradeoff is unmeasured on this exact target. Neither meets the registered economic promotion gate because no valid corrected market measurement exists. Existing unwind sizing against other in-flight reducing orders and empty-side liveness without liquidity remain outside these fixes.

Commands (sequential, one simulation at a time):
```bash
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python experiments/r2-20261107-230400z-hb25-gauntlet-inventory/verify.py
PYTHONPATH=. QMINERS_PYTHON=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python experiments/r2-20261107-230400z-hb25-gauntlet-inventory/verify.py --reference
```
Draft candidate JSON files are retained but **unregistered and unrun**. No availability value is declared for the corrected model. The native engine was built in this checkout with the supplied Python3.13 interpreter after `uv` dependency resolution failed DNS; native assertion and experiment doctor passed. No engine, runner, catalog, runtime, main or remote changes. Parent owns catalog regeneration and integration.

## Source correction before new measurements

User supplied exact standalone strategy on2026-11-07; parent compared AST and found a different IFJ policy with an extra HB25 volatile-state trigger. Original attempts stay with original IDs; no relabelling. This new report is registered before corrected-source measurements.
