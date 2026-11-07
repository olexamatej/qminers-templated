# r2-20261107-230000z-gauntlet-execution

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-astra · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T225958631902Z-044a9b7994ec](../runs/20261107T225958631902Z-044a9b7994ec/outcome.json) | r2-20261107-230000z-gauntlet-execution-baseline | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 181377 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36275.4 | 4836.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34933.0; F2: 54241.0; F3: 41971.0; F4: 24466.0; F5: 25766.0 |
| [20261107T230110889601Z-96d41882d948](../runs/20261107T230110889601Z-96d41882d948/outcome.json) | r2-20261107-230000z-gauntlet-execution-reserve | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 169924 | 3099 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33984.8 | 4531.31 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 29628.0; F2: 54008.0; F3: 39806.0; F4: 22641.0; F5: 23841.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. Registration: gpt-6.1-sol / high. Assigned worker: gpt-6-astra / high.

## 1. Hypothesis

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Stress pending sends/cancels, reject/partial-fill accounting and take/replace at 5ms. Use targeted synthetic histories plus at most two narrowly justified execution alternatives. Avoid refresh-clock/reload-hysteresis mechanisms already researched concurrently.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline.py, SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e. Reconstructed prior score 181377 is unverified and must be remeasured. Baseline includes original prefix-fitted weights, not recent full-tape refits.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. Fixed original learned weights available at 1350000000us must be declared honestly; no OOS coefficient claim. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Proposed, not measured. Worker fills concrete hypothesis and predeclares alternatives before running. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

Not run. Decision pending. Worker owns this report and experiment directory on isolated branch; main catalog integrated by parent. Exact model/effort and outcomes recorded per attempt.

### Premeasurement decision, 2026-11-07 23:01 UTC

Dominik Huml / gpt-6-astra / high. One alternative only: `reserve_cancel.py`, `RESERVE_CANCEL=1`, retains same-side remaining quantity until cancellation acknowledgment in quote/take/jump-take sizing and exposure. Hypothesis: reduce 5ms cancel-fill-replace overshoot; success uses the registered criterion above. `RESERVE_CANCEL=0` retains original behavior. Coefficients and learned features unchanged; original availability declaration 1350000000 us is provenance-limited, not independently verified fitting. Synthetic tests check sends, partial fills, reject cleanup and exact 5ms ordering on the actual strategy consumers.

### Completed old-target evidence — superseded by user correction

Decision **archive**. These runs are for SHA256 `e20f0871…`, not the subsequently supplied HB25 strategy. They completed before the correction; no result is relabelled. Member Dominik Huml / gpt-6-astra / high. The premeasurement heading above has an approximate timestamp; immutable hypothesis publication was 22:59:57 UTC and baseline began 22:59:58 UTC.

Fresh baseline [20261107T225958631902Z-044a9b7994ec](../runs/20261107T225958631902Z-044a9b7994ec/outcome.json) exactly reproduced 181377. Candidate [20261107T230110889601Z-96d41882d948](../runs/20261107T230110889601Z-96d41882d948/outcome.json) returned 169924, delta −11453; **0/5** winning folds. `experiment.py compare` accepted identical protocol, plan, native backend and settings; see [comparison.json](comparison.json). Penalty decreased 250→0; sampled maximum fold drawdown stayed 3099. Fills 4240→4167; lots 458532→425130; runtime including captured build 47.24→48.23 seconds (not a benchmark).

| Fold | Baseline | Reserve | Delta | Final inventory baseline / reserve | Absolute inventory q95 both |
| --- | ---: | ---: | ---: | --- | ---: |
| 1 | 34933 | 29628 | -5305 | 100 / 100 | 100 |
| 2 | 54241 | 54008 | -233 | 100 / 100 | 100 |
| 3 | 41971 | 39806 | -2165 | -1 / -1 | 100 |
| 4 | 24466 | 22641 | -1825 | 58 / 87 | 100 |
| 5 | 25766 | 23841 | -1925 | 97 / 100 | 100 |

All five accounts reset; market prefix reconstruction only, scored windows [1350000041,1800000032), [1800000032,2250000024), [2250000024,2700000016), [2700000016,3150000008), [3150000008,3600000000). Fixed original IFJ coefficients with declared 1350000000us availability; historical extraction/fit mismatch remains unresolved and no coefficient OOS-refit claim is made.

Six synthetic checks passed: 600 fill partitions, 234 sizing/flag-off cases, six native boundary histories and six native rejection/IOC/pending-send histories. The cancel-fill-take race reaches inventory140 before the real unwind restores100 after another5ms, costing50 in the constructed case; reserve avoids that overshoot. Reject/partial-fill accounting stayed consistent with engine inventory. This is bounded technical evidence, not market edge.

Setup failure retained: first cache command failed because this checkout lacked the Round2 registration manifest. Restored the exact source-repository manifest locally, then cache succeeded; no economic run failed. Dataset restoration is not a new registration. Native build succeeded. Source/feature checks in [source-check.json](source-check.json); source diff [mechanism.patch](mechanism.patch). No simulator/runner edit. Parent owns catalog regeneration.

The alternative sacrifices immediate replacement capacity; delayed fills and changed inventory paths plausibly explain the observed loss, but no fill-level causal decomposition was measured. Do not promote. Current task evidence is in the [corrected report](../r2-20261107-230400z-hb25-gauntlet-execution/README.md).
