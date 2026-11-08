# r3-20261108-024100z-tooling-parity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T024125643797Z-8ce57eb2778f](../runs/20261108T024125643797Z-8ce57eb2778f/outcome.json) | r3-20261108-024100z-tooling-parity-off | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / xhigh.

## Hypothesis

Re-running the frozen C003 source with the new try/paired/explain CLI reproduces the recorded C003 walk-forward folds exactly.

Mechanism: experiment.py only dispatches the evaluation worker and is no longer part of the comparability key; evaluation.py, runner.py and the simulator are unchanged, so replay results cannot change.

Baseline: [request](../runs/20261108T014214795881Z-2280d24274f4/request.json), [outcome](../runs/20261108T014214795881Z-2280d24274f4/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: Variant off (no overrides) must equal baseline run 20261108T014214795881Z-2280d24274f4 fold for fold.

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

**Decision: supported; archive (tooling check, no strategy change).**

`python experiment.py try r3-20261108-024100z-tooling-parity --variant off` (02:41 UTC, 11 s wall) judged the
current evaluator comparable to baseline run `20261108T014214795881Z-2280d24274f4`, so it reused that run and
measured only the `off` variant: run [`20261108T024125643797Z-8ce57eb2778f`](../runs/20261108T024125643797Z-8ce57eb2778f/outcome.json)
reproduces all five fold metrics exactly (217 012; F1 27 010, F2 41 347, F3 71 905, F4 29 355, F5 47 395;
penalty 350). Screens: [first](screens/20261108T024136036478Z-6c10939ff3be.md), [repeat, run reused](screens/20261108T024151860027Z-b936624912be.md).

This confirms that the new `try`/`paired`/`explain` commands in `experiment.py` do not change replay results,
which is why `experiment.py` is no longer part of the evaluator comparability key
(`experiment_tools/workflow.py`). Earlier runs on the same evaluator stay comparable with new ones.
`python experiment.py explain 20261108T014214795881Z-2280d24274f4` also replays this baseline with the
recorded PnL on every fold.
