# r2-20261107-230400z-hb25-gauntlet-regimes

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

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Break down paired fold performance, concentration, sampled drawdown and volatility/thin-book regimes inside train. At most two simple volatility-gate/take-threshold alternatives; no broad grid or unseen-suffix access.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline_hb25.py, SHA256 80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da. User corrected exact target to attached regime-switch IFJ with gated HB25. Prior181377 baseline belongs to another policy and is not this target. Hidden validation score is excluded from tuning; user-estimated public full490k is unverified and is not WF evidence.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. IFJ literals state first1350s fit; HB25 learned literals require separate provenance/availability audit before causal-score claims. Never invent availability; unresolved provenance limits to technical evidence until resolved. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Technical scope selected after source correction: audit exact HB25 literal provenance, then test regime transitions and actual take routing. Economic alternatives are blocked if the frozen model was not available before the first scored fold. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

No corrected-model economic run was started. The provenance gate fails: the exact HB25 weights were fitted on essentially the entire requested train window. Eight focused tests pass in both native-enabled and Python-reference processes. Archive the technical findings; do not promote a policy.

## Source correction before new measurements

User supplied exact standalone strategy on2026-11-07; parent compared AST and found a different IFJ policy with an extra HB25 volatile-state trigger. Original attempts stay with original IDs; no relabelling. This new report is registered before corrected-source measurements.

## Confirmed source and provenance blocker

Worker: **Dominik Huml / gpt-6-astra / high**. Checkout `t3/regime-fold-analysis`, initial HEAD `0449c50ca69433d4e902127be00166af366f612a`, registration ancestor `8c13142acd0cc3fc05ef6c9b41851d3b04dd0cb6` verified. Clean initial worktree; no branch reset/switch, main edit, remote push, or submission. Corrected source/report extracted with `git show 8b4742ed519a976d061786df0ee337bee7d7d540:<path>`. Strategy bytes exactly hash to `80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da`.

[audit_provenance.py](audit_provenance.py) compares all 25 `COEF_HB` values and `INTERCEPT_HB` against the retained [fit receipt](hb25-fit-source.json). Every float matches exactly. Original evidence is commit `c56823e4469b73583b45315204eb4f19d03add75`, path `experiments/r2-20261107-202500z-hb5-vol-extension/results/train_fit/fit.json`; receipt SHA-256 `956a79cc11a65345875a78c5090569acfd1c4d4390a454f01e9f6e40a42e811b`.

- Fit training interval: `[67, 3600000000)` us, 1,290,711 rows.
- Last feature row: `3598990512` us; label support offset `1005000` us; latest reported label support `3599995512` us.
- First requested scored fold starts at `1350000041` us. The fit's information overlaps all five scored windows.
- Therefore `--model-available-us 1350000000` is invalid for this exact model. No substitute timestamp was supplied and no coefficient OOS claim is made.
- Related committed `pnl-max/README.md` explains that its all-train literals were replaced by prefix fits in HB25 evaluations. This combined IFJ source has a separate `COEF_HB` path; the current fixed IFJ runner does not replace that path. Historical scores do not repair this mismatch.

The IFJ15 historical extraction/fit discrepancy also remains unresolved. Hidden-validation and estimated public full-tape scores are excluded from tuning and comparison. No new market-data replay, feature extraction, validation/test access or full-tape economic measurement occurred after the source correction.

## Regime findings verified on actual consumers

The tests call the exact strategy's public/private callbacks, `_vol`, `_hb` and the native simulator on a generated synthetic tape. Controlled-forecast callback fixtures isolate the decision rule; they do not establish predictive quality.

| Check | Actual result | Meaning / limit |
| --- | --- | --- |
| Exact target | hash and seven requested constants match | No extraction edits |
| Gated take-margin increase | At spread 1, IFJ +0.7 and HB25 -1.0: margin 0.15 buys 100; margin 0.25 sells 100 | Raising IFJ margin can switch direction through HB fallback; it is not a monotonic trade filter |
| HB25 eligibility | HB magnitude must be strictly >0.8; mid-change age strictly <100000 us; gate on; spread exactly 1 | Boundary examples verified for both signs |
| Volatility gate | Equality at 1.5 does not gate; exceeding it gates; increments expire at the exact 2-second cutoff | Price-translation invariance checked at three offsets |
| Thin-book regime | One lot per side with stable midpoint leaves gate off and HB prediction finite | Depth alone is not a volatility trigger; no claim that thin books are safe |
| Pending/fill lifecycle | Pending same-side take is not duplicated; partial fill updates inventory and remaining size; cancellation removes the order | A bounded callback history, not an exhaustive lifecycle proof |
| HB25 feature translation | 100 synthetic histories translated by +1000 ticks preserve forecasts | Value relationship, not correspondence proof for the historical fitter |
| Native engine consumer | Synthetic tape generates actual fills; strategy inventory equals engine inventory and ends within +/-100 | Technical integration only; synthetic PnL is not market edge |

All **8/8** tests pass with native enabled and **8/8** with `QMINERS_PYTHON=1`. Logs: [native](verification-native.txt), [Python reference](verification-python.txt). These are the same assertions in two engine modes, not a comprehensive trace-parity proof. The only parameter probe is the synthetic 0.15→0.25 counterexample; zero corrected economic variants were measured.

## Economic deliverable and next concrete step

Corrected baseline/candidate run IDs: **none**. Paired fold deltas, concentration, sampled drawdown, volatility/thin-book market-conditioned performance, penalties, fills and inventory for this exact model are **unmeasured**. The earlier 181377 result belongs to the superseded `e20f...` policy and remains solely in [its own report](../r2-20261107-230000z-gauntlet-regimes/README.md); it is not a control for this source.

Recommend retaining [provenance-audit.json](provenance-audit.json) and [test_regimes.py](test_regimes.py). The next prerequisite is a verified prefix-causal HB25 fitter matching this source's `_hb` feature semantics, plus a fresh identically fitted baseline and candidate. That would be a separately declared refitted model, not the exact frozen submission. Any take-margin study must record which forecast actually triggered and the chosen side; an aggregate drop in take count does not isolate the effect of a stricter threshold. No automatic promotion.

## Reproduction and evidence ownership

From repository root, using the existing Python 3.13 environment:

```bash
/home/dev/projects/personal/qminers-templated/.venv/bin/python experiments/r2-20261107-230400z-hb25-gauntlet-regimes/audit_provenance.py
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python experiments/r2-20261107-230400z-hb25-gauntlet-regimes/test_regimes.py
PYTHONPATH=. QMINERS_PYTHON=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python experiments/r2-20261107-230400z-hb25-gauntlet-regimes/test_regimes.py
```

The source checkout lacked the registered Round 2 manifest; its exact existing source-repository copy was restored locally before the old cache restoration. The corrected source/provenance are exact copies of the parent's registration commit and remain integration prerequisites, not separately modified shared research files. Generated catalog/runtime files are left for the parent as instructed. No shared engine/runner modifications. Required feature verification is proportionate to the technical-only outcome; no economic success is inferred from tests.

| Attempt | Attribution | Outcome |
| --- | --- | --- |
| Corrected source audit | Dominik Huml / gpt-6-astra / high | Exact 25/25 weights + intercept match all-train fit; causal five-fold measurement blocked |
| Synthetic regime/consumer checks | Dominik Huml / gpt-6-astra / high | 8/8 native-enabled and 8/8 Python-reference passed; take-direction substitution reproduced |
