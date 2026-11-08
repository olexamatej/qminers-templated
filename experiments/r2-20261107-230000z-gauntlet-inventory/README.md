# r2-20261107-230000z-gauntlet-inventory

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-astra · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T225953532863Z-9d65e4e360fa](../runs/20261107T225953532863Z-9d65e4e360fa/outcome.json) | r2-20261107-230000z-gauntlet-inventory-baseline | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 181377 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36275.4 | 4836.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34933.0; F2: 54241.0; F3: 41971.0; F4: 24466.0; F5: 25766.0 |
| [20261107T230057311742Z-b278ddae4e8a](../runs/20261107T230057311742Z-b278ddae4e8a/outcome.json) | r2-20261107-230000z-gauntlet-inventory-reserve | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 169924 | 3099 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33984.8 | 4531.31 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 29628.0; F2: 54008.0; F3: 39806.0; F4: 22641.0; F5: 23841.0 |
| [20261107T230159833884Z-19403c897b0f](../runs/20261107T230159833884Z-19403c897b0f/outcome.json) | r2-20261107-230000z-gauntlet-inventory-sparse | Dominik Huml · gpt-6-astra · high | 88ff641e / train | Dokončeno | 181377 | 3099 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36275.4 | 4836.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34933.0; F2: 54241.0; F3: 41971.0; F4: 24466.0; F5: 25766.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. Registration: gpt-6.1-sol / high. Assigned worker: gpt-6-astra / high.

## 1. Hypothesis

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Adversarially test position capacity, delayed fills, penalty and forced unwind on sparse/empty books. At most two bounded risk/sizing alternatives; avoid the concurrent inventory-value mechanism.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline.py, SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e. Reconstructed prior score 181377 is unverified and must be remeasured. Baseline includes original prefix-fitted weights, not recent full-tape refits.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. Fixed original learned weights available at 1350000000us must be declared honestly; no OOS coefficient claim. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Premeasurement declaration (Dominik Huml / gpt-6-astra / high):
1. `reserve.py`: reserve cancel-pending remaining quantity until terminal acknowledgement, including cancellations sent within the current callback, for passive quotes, takes, jump takes and sniper capacity. Hypothesis: less transient over-band inventory and penalty; cost: missed fills during the 5ms cancellation interval. No inventory-value mechanism or forecast changes.
2. `sparse.py`: allow excess-position unwind on a one-sided book when the reducing side exists; block an unwind when its required side is absent. Hypothesis: avoid stuck excess positions and unnecessary penalty without changing ordinary two-sided decisions.
Verification: real strategy callback histories with delayed fill/cancel events and asymmetric/empty snapshots, plus same-protocol native market receipts. No learned features or weights change. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

**ARCHIVE: user source correction establishes this is the wrong target.** All three economic runs completed before the correction; none is evidence about the corrected HB25 strategy. Preserve these immutable IDs and artifacts. New work lives in [the corrected report](../r2-20261107-230400z-hb25-gauntlet-inventory/README.md).

Member / AI / effort for every attempt: Dominik Huml / gpt-6-astra / high. Baseline reproduced 181377 exactly under the declared fixed-weight five-fold protocol. Historical IFJ extraction/fit mismatch remains unresolved; no coefficient OOS refit claim. No validation/test access.

| Variant | Run ID | PnL | Delta | Penalty | Fills / lots | Worst sampled DD | Runtime s |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |

| baseline | 20261107T225953532863Z-9d65e4e360fa | 181377.0 | +0 | 250.0 | 4240 / 458532 | 3099.0 | 46.40 |
| reserve | 20261107T230057311742Z-b278ddae4e8a | 169924.0 | -11453 | 0.0 | 4167 / 425130 | 3099.0 | 49.03 |
| sparse | 20261107T230159833884Z-19403c897b0f | 181377.0 | +0 | 250.0 | 4240 / 458532 | 3099.0 | 49.02 |

Reserve loses all five folds while eliminating 250 penalty; reject as an economic improvement. Sparse is exactly neutral on all five market folds, retaining a synthetic robustness finding. See `verdict.json` for per-fold PnL, penalty, terminal inventory, quantiles, fills and sampled drawdown; compare outputs check matching protocol and execution. Runtime is single-run elapsed time on a shared busy host, not a speed comparison.

Synthetic evidence: `verification-initial.json` retains the initial cases. `verification.json` strengthens the real-engine histories: cancel/fill race peaks at 200 versus 100 inventory (50 versus zero penalty); first unwind fails after reducing liquidity disappears, then liquidity returns on only one side—baseline stays at +/-150 while sparse recovers to +/-100 (150 versus 120 penalty). 1098 bounded capacity properties and six empty/asymmetric book cases pass. Synthetic PnL is not market evidence. Tests are lane-local, outside normal CI discovery.

Reproduction: `commands.sh`, exact source deltas in `*.patch`, frozen runner sources and source hash verification in `source-verification.json`. Setup attempts: cache initially failed because this checkout lacked the existing R2 manifest; copied the unchanged source-repo registration locally and cache/doctor then passed. `uv run --extra native` failed PyPI DNS; direct supplied Python3.13 build succeeded and native module assertion passed. Dataset manifest is setup-only and omitted from this lane commit. No shared runner/engine/catalog/runtime changes.
