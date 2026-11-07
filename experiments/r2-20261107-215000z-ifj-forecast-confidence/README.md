# r2-20261107-215000z-ifj-forecast-confidence — Forecast-confidence scaling of skew and takes on IFJ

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
| ID / round | r2-20261107-215000z-ifj-forecast-confidence / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-215000z-ifj-forecast-confidence` |
| Created | 2026-11-07 21:50 UTC |
| Parents | [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (IFJ baseline and its 845-configuration parameter sweep); related, not duplicated: [ifj-reload-and-mbo-v2](../r2-20261107-213100z-ifj-reload-and-mbo-v2/README.md) |
| Baseline | [strategies/insert_fair_mm.py](../../strategies/insert_fair_mm.py) (IFJ, TAKE_SLIP_TH 1.5): remote runner walk-forward 173027 (31808 / 52505 / 40641 / 23242 / 24831; penalty 250; run `20261107T213727609488Z-e844eec82313`) |
| Experimental code | `experiments/r2-20261107-215000z-ifj-forecast-confidence/strategy_ifj.py` on the experiment branch |
| Decision | pending |

## 1. Hypothesis

IFJ treats its forecast the same regardless of how much evidence supports it at that moment. The insert-price centre is noisier when few inserts arrived in the window (the feature icnt counts them), and the forecast is less reliable when its components disagree. **If** the fair-value skew and the take threshold are scaled by a causal confidence measure (e.g. number of recent inserts, agreement between the 100 ms and 500 ms insert centres, or the sign agreement of the insert and flow components), **then** remote walk-forward PnL improves over IFJ, because low-confidence forecasts cause fewer adverse fills and takes.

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
