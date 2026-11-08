# r2-20261107-230000z-gauntlet-regimes

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-astra · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T230028703213Z-628c0c557954](../runs/20261107T230028703213Z-628c0c557954/outcome.json) | r2-20261107-230000z-gauntlet-regimes-baseline | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 181377 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36275.4 | 4836.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34933.0; F2: 54241.0; F3: 41971.0; F4: 24466.0; F5: 25766.0 |
| [20261107T230140367589Z-86ac12bf3887](../runs/20261107T230140367589Z-86ac12bf3887/outcome.json) | r2-20261107-230000z-gauntlet-regimes-elevtake06 | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261107T230229933329Z-5c5537aa5923](../runs/20261107T230229933329Z-5c5537aa5923/outcome.json) | r2-20261107-230000z-gauntlet-regimes-observer | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 181377 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36275.4 | 4836.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34933.0; F2: 54241.0; F3: 41971.0; F4: 24466.0; F5: 25766.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. Registration: gpt-6.1-sol / high. Assigned worker: gpt-6-astra / high.

## 1. Hypothesis

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Break down paired fold performance, concentration, sampled drawdown and volatility/thin-book regimes inside train. At most two simple volatility-gate/take-threshold alternatives; no broad grid or unseen-suffix access.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline.py, SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e. Reconstructed prior score 181377 is unverified and must be remeasured. Baseline includes original prefix-fitted weights, not recent full-tape refits.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. Fixed original learned weights available at 1350000000us must be declared honestly; no OOS coefficient claim. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Proposed, not measured. Worker fills concrete hypothesis and predeclares alternatives before running. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

Not run. Decision pending. Worker owns this report and experiment directory on isolated branch; main catalog integrated by parent. Exact model/effort and outcomes recorded per attempt.

## Premeasurement commitment (2026-11-07, worker)

Dominik Huml / gpt-6-astra / high. Test exactly one alternative: TAKE_TH_E=0.6 versus frozen baseline TAKE_TH_E=None (effective 0.4). All learned features and literals remain unchanged. Hypothesis: a 0.2 tick elevated-volatility cushion removes marginal aggressive adverse-selection losses. Success uses the registration gates above. No full-history weights, no coefficient OOS refit claim; original extraction/fit provenance remains unresolved. Fresh same-protocol baseline first; historical 181377 is not assumed comparable. Inspect one-second fold curves for concentration and sampled drawdown. Standard runner curves do not contain book depth or realized volatility; direct regime attribution requires separately observed regime state and will not be inferred from PnL volatility.

Observer precommit: an extra baseline-only runner replay logs one state per integer second, after the unchanged `_vol` update and before execution. Regimes use existing policy boundaries: fast-gated (`vol>1.5`), elevated (`rvol>1.05`, fast gate off), otherwise calm. Thin means minimum visible market depth within 20 ticks <1000 lots, the existing jump policy depth cutoff. Labels are carried forward from the last observer sample at or before each PnL interval's start; this is sampled baseline-state conditioning, not continuous occupancy or fill-level attribution. Require observer and exact baseline fold curves/results to match before using labels. No trading or learned logic changes in this observer; stdout only, research-only file.

Candidate attempt `20261107T230140367589Z-86ac12bf3887` failed before fold 1: runner kwargs are constructor arguments, and IFJ has a no-argument constructor. No economic result. Retain failed config/run; retry same predeclared threshold using a standalone source differing only in TAKE_TH_E=0.6.

## Closure after user source correction

Wrong-target work, kept separately. Exact original baseline reproduced 181377 (folds 34933, 54241, 41971, 24466, 25766). Maximum sampled fold drawdown 3099; penalty 250. Candidate kwargs attempt failed before trading; frozen retry was prepared but never run after correction. Baseline observer completed before the correction and matches every fold metric and every PnL curve byte for byte; regime samples are archived in `baseline-observed-regimes.csv`. No candidate paired economic claim. Correct target/report is `../r2-20261107-230400z-hb25-gauntlet-regimes/README.md`.

| Attempt | Run ID | Outcome |
| --- | --- | --- |
| Original baseline | 20261107T230028703213Z-628c0c557954 | completed, wrong target |
| Candidate kwargs | 20261107T230140367589Z-86ac12bf3887 | failed before fold 1, constructor TypeError |
| Baseline observer | 20261107T230229933329Z-5c5537aa5923 | completed, exact baseline parity |

All attempts: Dominik Huml / gpt-6-astra / high. Metrics, runtime and fold inventory are in `verdict.json`; full immutable evidence is in `../runs/<id>/`. Five synthetic consumer/value checks passed. Native engine built locally using `UV_CACHE_DIR=/tmp/regimes-uv-cache UV_PROJECT_ENVIRONMENT=/home/dev/projects/personal/qminers-templated/.venv uv run --no-sync --extra native python build_native.py`. No suffix replay.
