# r2-20261107-230400z-hb25-gauntlet-ablations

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

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Measure causal component contribution: at most four predeclared ablations of jump-take, confidence, slow-volatility pull, passive/take mix. Preserve mechanisms and report all negative results; prioritize attribution over tuning.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline_hb25.py, SHA256 80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da. User corrected exact target to attached regime-switch IFJ with gated HB25. Prior181377 baseline belongs to another policy and is not this target. Hidden validation score is excluded from tuning; user-estimated public full490k is unverified and is not WF evidence.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. IFJ literals state first1350s fit; HB25 learned literals require separate provenance/availability audit before causal-score claims. Never invent availability; unresolved provenance limits to technical evidence until resolved. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Proposed, not measured. Worker fills concrete hypothesis and predeclares alternatives before running. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

No corrected economic runs: documented HB25 training scope blocks the requested causal five-fold comparison. Actual technical results appear below.

## Source correction before new measurements

User supplied exact standalone strategy on2026-11-07; parent compared AST and found a different IFJ policy with an extra HB25 volatile-state trigger. Original attempts stay with original IDs; no relabelling. This new report is registered before corrected-source measurements.

### Corrected premeasurement decision and mechanism

Dominik Huml / gpt-6-astra / high. Exact committed extraction `80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da` was obtained with `git show 8b4742ed519a976d061786df0ee337bee7d7d540:<path>`; no reset/switch/merge and no extraction edits. Hidden-validation score excluded. Historical public estimate is not a baseline.

Predeclare two corrected ablations: `HB_ON=0` removes the second forecast and fallback trigger; `HB_AGREE=1` keeps HB25 but permits it only when the otherwise silent IFJ forecast has the same strict sign. The ordinary IFJ take branch has priority, so disagreement cannot reverse an IFJ take that already crosses its threshold. Neither changes learned coefficients/features. Hypothesis: HB25 contributes through fresh, fast-volatility-gated spread-one opportunities where IFJ does not trigger; agreement may suppress complementary information as well as adverse disagreement. No parameter tuning.

**Economic gate blocked before any corrected run.** All 25 `COEF_HB` literals and `INTERCEPT_HB` exactly match `2b5a9f44:strategies/hybrid_mm_r2_pnlmax.py`. The PnL-max report at `fa43adae`, line153, explicitly says those literals use all Round2 train and its WF runner replaces them per prefix. These fixed HB25 literals therefore cannot legitimately be declared available at1350s for the requested train-only five-fold protocol. This is positive provenance evidence of a conflict, not just a missing timestamp. No corrected baseline/candidate run ID exists, and no causal/OOS PnL is claimed. See `hb25-provenance-audit.json` for exact hashes and source excerpt. Original IFJ extraction/fit mismatch also remains unresolved.

Verification: actual public/private callback consumers with controlled upstream signals exercise trigger priority, volatility/spread/freshness boundaries, sign agreement, IOC capacity and private fill lifecycle; finite and sign-symmetric trigger properties are checked over a bounded grid. Native engine is already built. No new market data read/replay; synthetic PnL is not measured.

### Actual technical results and verdict

**9/9 tests passed**, including54 trigger-grid cases (24 volatility/spread/age combinations and30 sign/threshold combinations), actual `_hb` finite cold-start values, unchanged methods/learned literals, HB_OFF fallback removal, IFJ priority, and the actual accepted→partial40→filled60 private lifecycle reaching inventory100 and clearing the IOC record. Synthetic forecasts are controlled inputs to the real public callback, not a replacement execution policy.

A specific measurement caveat is reproduced: at inventory+100, an otherwise qualifying buy fallback increments `n_hb` to1 but sends zero IOC and leaves `n_take=0`. Treat `n_hb` as a qualifying-trigger counter, not sends/fills or contribution. This follows current code rather than proving a trading defect. `TAKE_TH=0` disables both ordinary IFJ takes and the HB fallback, so it is not a valid independent HB-only control.

No corrected economic baseline/candidate run exists. Both `hb-off.py` and `hb-agree.py` remain **unmeasured** alternatives, not improvements. Recommend the concrete `test_hb_ablations.py` trigger-isolation harness and `hb25-provenance-audit.json` as integration evidence. Before a causal economic ablation, build/verify an HB25 fitter matching this `_hb` extraction at each expanding prefix and apply it consistently to the baseline and both controls; this will measure a refitting procedure, not the exact frozen uploaded artifact. Do not invent availability or silently substitute weights here.

Project catalog tests:11/12 passed; the repository-current-view check failed only because the generated old report/index lack the new runs. Parent owns `catalog --write` integration under the explicit no-shared-catalog instruction. This is reported as an outstanding integration check, not a pass. No full suite or submission sandbox claim. The pre-staging tracked-prose `git diff --check` passed; the full staged check flagged trailing whitespace in exact strategy snapshots and CRLF runner CSVs. Those immutable measured bytes are preserved; see `whitespace-check.json`. This is not reported as a passing full-commit whitespace check. Commands, source hashes and exact limitations are retained in `verdict.json`, `verification.txt`, `catalog-tests.txt` and the audit. All attempts: Dominik Huml / gpt-6-astra / high.
