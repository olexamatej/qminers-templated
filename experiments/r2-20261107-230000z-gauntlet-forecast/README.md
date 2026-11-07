# r2-20261107-230000z-gauntlet-forecast

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-astra · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T230047388363Z-0ae01f7b917b](../runs/20261107T230047388363Z-0ae01f7b917b/outcome.json) | r2-20261107-230000z-gauntlet-forecast-baseline | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 181377 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36275.4 | 4836.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34933.0; F2: 54241.0; F3: 41971.0; F4: 24466.0; F5: 25766.0 |
| [20261107T230157289777Z-2fdddadbdaab](../runs/20261107T230157289777Z-2fdddadbdaab/outcome.json) | r2-20261107-230000z-gauntlet-forecast-prefix-ols | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 175389 | 3099 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35077.8 | 4677.04 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 35398.0; F2: 54441.0; F3: 37015.0; F4: 23291.0; F5: 25244.0 |
| [20261107T230302225360Z-593753afb463](../runs/20261107T230302225360Z-593753afb463/outcome.json) | r2-20261107-230000z-gauntlet-forecast-prefix-affine | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 178782 | 3123 | 150 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35756.4 | 4767.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34997.0; F2: 53772.0; F3: 41447.0; F4: 23254.0; F5: 25312.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. Registration: gpt-6.1-sol / high. Assigned worker: gpt-6-astra / high.

## 1. Hypothesis

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Audit causal feature/label boundaries and original-weight provenance; independently reproduce prefix features/OLS. Compare at most two causal forecast calibration alternatives, only with honest availability and compatible fitting. Do not refit on full tape.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline.py, SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e. Reconstructed prior score 181377 is unverified and must be remeasured. Baseline includes original prefix-fitted weights, not recent full-tape refits.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. Fixed original learned weights available at 1350000000us must be declared honestly; no OOS coefficient claim. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Proposed, not measured. Worker fills concrete hypothesis and predeclares alternatives before running. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

Not run. Decision pending. Worker owns this report and experiment directory on isolated branch; main catalog integrated by parent. Exact model/effort and outcomes recorded per attempt.

### Premeasurement alternatives (2026-11-07 23:00 UTC)

Current causal prefix OLS and affine score calibration may improve paired walk-forward PnL; unchanged features and execution policy. Exactly two alternatives: raw 15-feature OLS plus intercept; scalar affine recalibration of the original raw score. Both use current strategy market-only prefix features, 0.5s midpoint targets, 60s warmup and strict label endpoints before 1350s. No policy parameter changes. Fixed coefficients thereafter; no expanding-fold coefficient refit claim. Prefix training MSE is descriptive, not an out-of-sample score.

### Completed old-target evidence; superseded by source correction

These results apply **only** to `e20f…`, not the user-corrected HB25 strategy. The last affine run was already active when correction arrived; no further old-target measurements were started. No promotion. Attribution for every attempt: Dominik Huml / gpt-6-astra / high.

| Variant | Run | PnL | Delta | Wins | Penalty | Fills / lots | Sampled max fold DD | Runtime s |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| baseline | `20261107T230047388363Z-0ae01f7b917b` | 181377 | +0 | 0/5 | 250 | 4240 / 458532 | 3099 | 49.08 |
| prefix-ols | `20261107T230157289777Z-2fdddadbdaab` | 175389 | -5988 | 2/5 | 200 | 4244 / 455272 | 3099 | 47.96 |
| prefix-affine | `20261107T230302225360Z-593753afb463` | 178782 | -2595 | 1/5 | 150 | 4220 / 454309 | 3123 | 47.04 |

Fold PnLs / paired deltas / final inventories:

- baseline: [34933.0, 54241.0, 41971.0, 24466.0, 25766.0] / [0.0, 0.0, 0.0, 0.0, 0.0] / [100, 100, -1, 58, 97].
- prefix-ols: [35398.0, 54441.0, 37015.0, 23291.0, 25244.0] / [465.0, 200.0, -4956.0, -1175.0, -522.0] / [100, 100, 36, 59, 97].
- prefix-affine: [34997.0, 53772.0, 41447.0, 23254.0, 25312.0] / [64.0, -469.0, -524.0, -1212.0, -454.0] / [100, 100, -1, 59, 97].

Both comparisons passed `experiment.py compare`; both candidates fail the preregistered improvement criterion. Baseline independently reproduces historical181377 under this protocol, but does not establish performance for the corrected source. No new validation/test/full-tape economic access.

The fresh prefix recorded 25459 feature rows and 4892 mid changes. Reproducing the previous 24314-row recipe gives exactly the previous coefficients, still inconsistent with historical literals (max difference0.04856136). The candidates use24310 rows with additional conservative endpoint support. Independent QR/SVD agrees within8.33e-16. Training MSE is in `audit.json`; not OOS prediction evidence. Synthetic verification passes1500 window/value cases and300 actual callback cases; source AST changes only COEF/INTERCEPT. Historical fit receipt agrees with rounded original literals within4.41e-7, but old extraction/engine provenance remains unresolved.

Setup failures before economic attempts: cache restore initially lacked dataset manifest; copied the exact existing source manifest locally. `experiment.py new` refused the already registered directory; no record overwritten. Native build and doctor passed. Source snapshots/diffs live in runner records. Full retained metrics, hashes, folds and inventory quantiles are in original outcomes and `verdict.json`; prefix recording remains ignored at `logs/r2-20261107-230000z-gauntlet-forecast/prefix.npz` with its hash in `audit.json`. Catalog/runtime intentionally left to parent.
