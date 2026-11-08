# M03 — whole-policy opening maker selector economics

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: olexamatej · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T034212496052Z-47858e12c063](../runs/20261108T034212496052Z-47858e12c063/outcome.json) | r3-20261108-034000z-M03-maker-economics-parent | olexamatej · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 217913 | 9624 | 350 | expanding-walk-forward-v1 / fit=maker-value-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43582.6 | 5811.02 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27277.0; F2: 41347.0; F3: 72278.0; F4: 29755.0; F5: 47256.0 |
| [20261108T034212509900Z-690d1102d052](../runs/20261108T034212509900Z-690d1102d052/outcome.json) | r3-20261108-034000z-M03-maker-economics-M00 | olexamatej · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 217913 | 9624 | 350 | expanding-walk-forward-v1 / fit=maker-value-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43582.6 | 5811.02 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27277.0; F2: 41347.0; F3: 72278.0; F4: 29755.0; F5: 47256.0 |
| [20261108T034332767956Z-ee5f7042e4e4](../runs/20261108T034332767956Z-ee5f7042e4e4/outcome.json) | r3-20261108-034000z-M03-maker-economics-M01 | olexamatej · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 214867 | 1299 | 700 | expanding-walk-forward-v1 / fit=maker-value-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42973.4 | 5729.79 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 21760.0; F2: 39904.0; F3: 80860.0; F4: 28899.0; F5: 43444.0 |
| [20261108T034333044790Z-b600500aa9e4](../runs/20261108T034333044790Z-b600500aa9e4/outcome.json) | r3-20261108-034000z-M03-maker-economics-M02 | olexamatej · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 213088 | 1299 | 850 | expanding-walk-forward-v1 / fit=maker-value-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42617.6 | 5682.35 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 20956.0; F2: 38651.0; F3: 80446.0; F4: 29647.0; F5: 43388.0 |
| [20261108T034608001900Z-bb81dfe5afb7](../runs/20261108T034608001900Z-bb81dfe5afb7/outcome.json) | r3-20261108-034000z-M03-maker-economics-M02-v2 | olexamatej · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 213131 | 1299 | 800 | expanding-walk-forward-v1 / fit=maker-value-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42626.2 | 5683.5 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 20802.0; F2: 38651.0; F3: 80545.0; F4: 29745.0; F5: 43388.0 |
| [20261108T034608016267Z-65f95da67440](../runs/20261108T034608016267Z-65f95da67440/outcome.json) | r3-20261108-034000z-M03-maker-economics-M01-v2 | olexamatej · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 214946 | 1299 | 700 | expanding-walk-forward-v1 / fit=maker-value-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42989.2 | 5731.9 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 21760.0; F2: 39984.0; F3: 80860.0; F4: 28898.0; F5: 43444.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Attribution: olexamatej / gpt-6.1-sol / high, automatically detected and saved in all six worker requests.

## Authorization, hypothesis and protocol

User explicitly requested the complete economic test after M01's failed predictive gate. That earlier negative evidence remains in [M01](../r3-20261108-033000z-M01-maker-value/README.md). Hypothesis: selecting new opening quotes by expected FIFO fill value improves total C003 PnL. [Preregistered protocol and budgets](PROTOCOL.md), [registered hypothesis](../hypotheses/r3-20261108-034000z-M03-maker-economics/r1.json).

Four final policies: parent, M00 OFF, M01 selector, M02 reversed Improve/Touch preference. Two initial enabled attempts were superseded by a queue-input accounting correction, with all records retained below. Six physical jobs, four policy types; no threshold/feature/model grid.

## Implementation

[Selector source](M01_selector.py) is a standalone C003 derivative with `MAKER_MODE=0` by default, `1` for M01, `-1` for M02. Constructor params are in frozen configs. `_side()` keeps the parent management and order-capacity rules, then splits ONLY a newly sent maker quantity. Closing=min(qty,max(0,-side*inventory-all same-side outstanding residuals)), including pending cancels and IOC. Closing is sent first at the parent's price. The opening remainder chooses Improve (touch+side), Touch, or Wait by fitted expected values. Live selected Touch queues survive a subsequent parent Improve recommendation; Wait does not discard existing queues. Actual fill roles can change as inventory moves; the quantity split is a reservation at submission, not permanent attribution.

Eligible domain: parent target at touch or better, spread>=2. Spread1 and deeper parent quotes use parent behavior; an improved spread1 quote would be marketable. No extra inventory cap, forecast threshold, IOC change or closing-price restriction. Same order-slot limit applies, with closing sent first if only one slot remains.

Six inputs: signed original forecast, signed FV, spread, log(queue ahead), log(market touch volume), tanh(signed1s flow/1000). Queue ahead includes known own outstanding volume at touch or better, including closing orders just sent; touch volume stays market-only. This is a causal expected-activation approximation: pending cancels and opposite fills can change the actual arrival queue. The initial enabled attempts incorrectly duplicated market volume into queue-ahead; corrected M01-v2/M02-v2 are the final economic results.

The inherited six-input ridge model has lambda32 and targets Touch value and Improve−Touch, Wait=0. Model reversal swaps Improve/Touch after choosing a non-Wait action. Training remains the frozen approximate flat-inventory M01 FIFO dataset: own-queue and market-volume inputs were collinear in training, so live-own-queue extrapolation is a limitation. The 100-lot/250ms probe labels approximate opening quantities of different sizes and live orders managed for the parent's lifetime. No claim that this is a perfect counterfactual execution model.

## Fitting and comparability

All policies use unchanged literal C003 base forecast/FV coefficients, available before first scored fold (model_available_us=1350000000). Only the maker action model is fitted per past prefix, then frozen during the fold. `maker-value-v1` verifies the dataset hash and base-feature ASTs; every `folds/N/fit.json` records prefix mask size, means/scales, coefficients and last label endpoint strictly before that fold's OOS start. No scheduled future-fold weights live inside the strategy.

Native simulator, locked Round3 train [1095,3600000000)us, five expanding folds (.375), cold accounts and prefix-reconstructed book, standard 5ms/100/1000/10000 risk settings. No validation/test replay, Arena action or external messaging. All original worker requests, sources, fits, outcomes and curves are retained.

Fresh fixed-weight parent PnL is **217913**, not the prior refitted baseline 195388.53; only these matched fixed-weight runs are economic comparators. OFF matches all five fold metrics and PnL curve hashes exactly. [Comparison](comparison.json), [paired screens](SCREEN.md).

## Results and decision

**Archive the economic selector; no promotion.** It fails the +2% PnL, paired t>=2, >=3/5 wins and non-increasing penalty gates. Lower sampled drawdown is a risk tradeoff, not proof of higher economic value. Retain optional research code without changing canonical C003.

| Policy | PnL | Delta | Delta % | Paired t | Positive folds | Penalty | Max sampled fold DD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent | 217913 | — | — | — | — | 350 | 9624 |
| M00 | 217913 | +0 | +0.00% | identical | 0/5 | 350 | 9624 |
| M01 | 214946 | -2967 | -1.36% | -0.2226034424596467 | 1/5 | 700 | 1299 |
| M02 | 213131 | -4782 | -2.19% | -0.3622669337118421 | 1/5 | 800 | 1299 |

M01 95% paired CI is [-29091, +23157]; the PnL difference is unresolved at this noise level. Only 1/5 folds improves. After removing the three largest absolute 30s difference blocks, M01−parent becomes +901. Hence both the apparent drawdown benefit and much of the PnL change require caution about concentrated market moves. M01−M02 is +1815, paired t=1.267; beating the reversal numerically does not establish meaningful learned preference.

`drawdown_sampled` is from 1s equity sampling, not a bound on intrasecond risk. Penalties double from 350 to 700 for M01 and rise to 800 for M02. No risk budget was relaxed after measurement.

## Original run records

- parent: [20261108T034212496052Z-47858e12c063](../runs/20261108T034212496052Z-47858e12c063/request.json).
- M00: [20261108T034212509900Z-690d1102d052](../runs/20261108T034212509900Z-690d1102d052/request.json).
- M01: [20261108T034608016267Z-65f95da67440](../runs/20261108T034608016267Z-65f95da67440/request.json).
- M02: [20261108T034608001900Z-bb81dfe5afb7](../runs/20261108T034608001900Z-bb81dfe5afb7/request.json).

Superseded technical attempts (missing own queue input; not promoted or selected on PnL):

- M01 initial: [20261108T034332767956Z-ee5f7042e4e4](../runs/20261108T034332767956Z-ee5f7042e4e4/request.json), PnL 214867.
- M02 initial: [20261108T034333044790Z-b600500aa9e4](../runs/20261108T034333044790Z-b600500aa9e4/request.json), PnL 213088.

## Validation and reproduction

10 focused tests pass: opening/closing price/size separation, Wait preserving closing, buy/sell symmetry, cancel-pending closing reservations, queue retention, OFF preserving an unsplit parent order, reversal keeping Wait, order-slot handling, own queue vs market volume and prefix-only fits. Existing evaluation suite: 24 tests pass.

```sh
.venv/bin/python experiments/r3-20261108-034000z-M03-maker-economics/run_suite.py
.venv/bin/python experiments/r3-20261108-034000z-M03-maker-economics/run_suite.py --correct-queue
.venv/bin/python experiments/r3-20261108-034000z-M03-maker-economics/analyze.py
.venv/bin/python -m unittest discover -s tests -p test_maker_value.py
```

Completed runs are reused, original configs/records are immutable. Corrected versions are distinct IDs. No further grid or holdout test is authorized by this result.

## Why the selector differs

[Verified replay decomposition](explain.json) reproduces both recorded totals:
M01−parent = **−6178 spread capture +3561 inventory carry −350 additional penalty = −2967** (rounded). The maker policy lost more spread than its changed inventory path earned. 1s fill-markout difference is −14037 tick-lots, block t=−1.12; it also does not support the hypothesized improvement.

The newly selected opening-intended send site filled 8369 lots, with 1s signed markout −0.042 ticks/lot; 527 were taker lots because prices can move during activation latency. This is a submission-intention cohort, not a permanent fill-time opening classification. IOC code was unchanged, yet IOC fills differ through changed inventory/account state. First order divergence: F1 at 1350.971911s. None of these fill diagnostics replaces the complete PnL comparison.
