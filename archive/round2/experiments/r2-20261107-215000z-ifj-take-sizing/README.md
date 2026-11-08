# r2-20261107-215000z-ifj-take-sizing — Forecast-scaled IOC take sizing and passive take exits on IFJ

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-215000z-ifj-take-sizing / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-215000z-ifj-take-sizing` |
| Created | 2026-11-07 21:50 UTC |
| Parents | [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (IFJ baseline and its 845-configuration parameter sweep); related, not duplicated: [ifj-reload-and-mbo-v2](../r2-20261107-213100z-ifj-reload-and-mbo-v2/README.md) |
| Baseline | [strategies/insert_fair_mm.py](../../strategies/insert_fair_mm.py) (IFJ, TAKE_SLIP_TH 1.5): remote runner walk-forward 173027 (31808 / 52505 / 40641 / 23242 / 24831; penalty 250; run `20261107T213727609488Z-e844eec82313`) |
| Experimental code | `experiments/r2-20261107-215000z-ifj-take-sizing/strategy_ifj.py` on the experiment branch |
| Decision | pending |

## 1. Hypothesis

IFJ fires an IOC take when the forecast exceeds TAKE_TH and sizes it to the remaining ±100 band room (TAKE_MAX 200; only 3 of 845 parent configurations varied TAKE_MAX). Takes earn strongly positive short-horizon markouts, but the size ignores how strong the signal is and how much liquidity sits at the touch. **If** take size scales with forecast excess (|pred| − TAKE_TH) and is capped by a fraction of touch depth, and a filled take is exited by a passive order at entry + TX_TICKS (or a timer) instead of waiting for the forecast to flip, **then** remote walk-forward PnL improves over IFJ, because weak signals carry less inventory and strong ones more, and take profits are realised before the move fades.

- Success criterion: remote walk-forward above 173027 with ≥ 4/5 folds above the baseline folds, penalty ≤ 2250, and neighbouring settings also above 173027.
- Protocol: remote upload runner (`experiment.py run`, 5 expanding folds inside Round 2 train). IFJ's forecast coefficients are literals fitted on [0, 1350) s only, so all scored folds are out-of-sample for them; this experiment does not refit them. All-off parity must reproduce 173027. ≤ 60 configurations, all recorded. Validation and test are not opened.

## 2. Mechanism

Proposed, not yet verified.

## 3. Results

not run

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:50 | Padias / claude-opus-5-5 / high | Registration | not run |
