# r2-20261107-230000z-gauntlet-ablations

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-astra · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T230019809651Z-f16daab9854c](../runs/20261107T230019809651Z-f16daab9854c/outcome.json) | ifj-gauntlet-ablations-baseline | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 181377 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36275.4 | 4836.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34933.0; F2: 54241.0; F3: 41971.0; F4: 24466.0; F5: 25766.0 |
| [20261107T230108161950Z-b1d21e0f283a](../runs/20261107T230108161950Z-b1d21e0f283a/outcome.json) | ifj-gauntlet-ablations-no-jump | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 178689 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35737.8 | 4765.04 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 33521.0; F2: 54628.0; F3: 40406.0; F4: 24466.0; F5: 25668.0 |
| [20261107T230157340360Z-88b230e9ffe3](../runs/20261107T230157340360Z-88b230e9ffe3/outcome.json) | ifj-gauntlet-ablations-no-confidence | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 179183 | 3211 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35836.6 | 4778.21 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 35054.0; F2: 52778.0; F3: 41353.0; F4: 24247.0; F5: 25751.0 |
| [20261107T230246040121Z-69bae575e605](../runs/20261107T230246040121Z-69bae575e605/outcome.json) | ifj-gauntlet-ablations-no-slow-pull | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 179503 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35900.6 | 4786.75 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34027.0; F2: 54466.0; F3: 42261.0; F4: 24012.0; F5: 24737.0 |
| [20261107T230333604592Z-28c9e3779774](../runs/20261107T230333604592Z-28c9e3779774/request.json) | ifj-gauntlet-ablations-take-only | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Nedokončeno | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. Registration: gpt-6.1-sol / high. Assigned worker: gpt-6-astra / high.

## 1. Hypothesis

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Measure causal component contribution: at most four predeclared ablations of jump-take, confidence, slow-volatility pull, passive/take mix. Preserve mechanisms and report all negative results; prioritize attribution over tuning.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline.py, SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e. Reconstructed prior score 181377 is unverified and must be remeasured. Baseline includes original prefix-fitted weights, not recent full-tape refits.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. Fixed original learned weights available at 1350000000us must be declared honestly; no OOS coefficient claim. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Proposed, not measured. Worker fills concrete hypothesis and predeclares alternatives before running. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

Completed original-source attempts are archived below; user corrected the target mid-batch. These results do not measure the corrected HB25 strategy.

### Premeasurement plan (2026-11-07 23:00 UTC)

Dominik Huml / gpt-6-astra / high. Clean assigned branch `t3/ifj-ablation-attribution`, HEAD `0449c50ca69433d4e902127be00166af366f612a`, descends from registration `8c13142a`. No checkout reset.

Four predeclared single-component removals, in execution order: `IMPJ_K=0` (no jump takes), `CF_MODE=0` (no confidence scaling), `PULL_TH_E=None` (ordinary pull threshold in elevated slow-volatility regime), `QUOTE=0` (take-only). Each retains all other components and original learned literals. No grid or coefficient fitting. Prediction: removing jump takes and passive quotes reduces total PnL; confidence and slow-pull benefit may be regime-specific, so their removal could improve some folds. Attribution is conditional on the frozen remaining policy, including its changed subsequent book/inventory trajectory; component deltas are not additive.

Fresh exact baseline first. Four variants maximum; stop adding variants after ten minutes, prioritize jump and confidence. Compare only identical runner plans. Historical 181377 must not be used as a denominator or certified component attribution if it fails to reproduce; fresh paired results remain descriptive within this protocol. Historical extraction/fit mismatch remains unresolved (top-four-full-refit report); fixed availability 1350000000us is declared provenance, not independently verified coefficient OOS refitting.

Verification choice: L0 actual callback consumer checks for disabled actions and quote cancellation, L1 finite confidence bounds over insert counts and unchanged learned feature code/literals. Native five-fold receipts verify market outcomes. No synthetic PnL edge claim. No new lifecycle implementation is introduced.

### Completed old-source measurements; superseded by source correction

These are **wrong-target archived evidence**, never relabelled as HB25 results. All completed attempts: Dominik Huml / gpt-6-astra / high. Fresh e20f baseline reproduced181377 exactly; learned provenance remains unresolved. User source correction arrived during the fourth ablation (take-only), which was interrupted immediately; no further old-model run started.

| Variant | Run | PnL | Delta | Penalty | Fills / lots | Worst sampled DD | Runtime s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | `20261107T230019809651Z-f16daab9854c` | 181377 | +0 | 250 | 4240 / 458532 | 3099 | 47.43 |
| no-jump | `20261107T230108161950Z-b1d21e0f283a` | 178689 | -2688 | 250 | 4237 / 456753 | 3099 | 48.21 |
| no-confidence | `20261107T230157340360Z-88b230e9ffe3` | 179183 | -2194 | 250 | 4258 / 459984 | 3211 | 47.77 |
| no-slow-pull | `20261107T230246040121Z-69bae575e605` | 179503 | -1874 | 250 | 4467 / 475843 | 3099 | 46.62 |

| Variant | Fold PnL | Paired fold deltas | End inventory by fold |
| --- | --- | --- | --- |
| baseline | 34933, 54241, 41971, 24466, 25766 | baseline | 100, 100, -1, 58, 97 |
| no-jump | 33521, 54628, 40406, 24466, 25668 | [-1412.0, 387.0, -1565.0, 0.0, -98.0] | 100, 100, -1, 58, 100 |
| no-confidence | 35054, 52778, 41353, 24247, 25751 | [121.0, -1463.0, -618.0, -219.0, -15.0] | 100, 100, -1, 58, 97 |
| no-slow-pull | 34027, 54466, 42261, 24012, 24737 | [-906.0, 225.0, 290.0, -454.0, -1029.0] | 79, 100, 59, 58, 97 |

No completed removal passed the improvement criterion. No-jump, no-confidence and no-slow-pull all lost aggregate PnL. Components interact through subsequent book/inventory state, so deltas are conditional and not additive. Confidence removal raises sampled DD from3099 to3211. None establishes private/unseen performance.

Take-only run `20261107T230333604592Z-28c9e3779774` was interrupted: immutable request/source and an append-only explanatory runner note remain; no completed result. The runner did not create an outcome after SIGINT.

Verification:6/6 synthetic checks passed; all three completed comparisons accepted by `experiment.py compare`; original fold results agree with aggregate receipts. `verdict.json` retains exact source hashes, folds, inventory quantiles, runtime and comparison commands; `commands.json` retains actual CLI invocations; runner records retain snapshots/fit declarations/result/metadata/pnl.csv. Native build succeeded using source Python3.13 with checkout-local outputs and one active simulation. Dataset cache first failed because the manifest was absent, then succeeded after byte-identical restoration from source; no alternate dataset registration.

Decision: archive as superseded, retain every attempt. Corrected work is in [HB25 report](../r2-20261107-230400z-hb25-gauntlet-ablations/README.md). Parent must refresh generated catalog; no runtime.json or shared catalog edits were made.
