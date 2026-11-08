# r3-20261108-004800z-trade-history — Short-history bot trade predictor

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
| Member / model / effort | LufyCZ / gpt-6.1-sol / high (session detected) |
| Round / branch | 3 / `experiments/r3-20261108-004800z-trade-history` |
| Registered | 2026-11-08 UTC, before predictive measurements |
| Dataset | [locked R3 manifest](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json), train only |
| Sources | [prior diagnosis](../r3-20261108-001100z-top-three/CROSS_ROUND.md), [flow evidence](../r1-20261107-153500z-ceiling-probes/README.md), [evaluation](../WALK_FORWARD.cs.md), public Trade API |
| Baselines | Prefix-only unconditional frequencies and last-aggressor-sign Markov table |
| Implementation | strategy.py; source-owned fit adapter experiment_tools/trade_prediction.py |

## 1. Hypothesis

Short trade history predicts aggressive buy/sell activity 5 to 105 ms ahead better than unconditional and last-sign Markov baselines. Clustering and short-lived directional state could expose the bot's next actions. The user asks us to assume the bot exists; anonymous participant IDs do not permit reliable attribution, so **all aggressive market takers are the observable proxy**, not verified labels for one bot.

Target: four mutually exclusive classes in `(t+5000,t+105000]` microseconds: no trades, buy only, sell only, both sides. Predictions expose marginal buy/sell/any probabilities. Each distinct market taker is one trade event, even if it matches several resting orders. Features use only observed matched trades: no raw IOC flags, invisible unfilled orders, order-ID arithmetic, book features, absolute tape time or future data.

Features: buy/sell counts and log volumes over trailing 20/100/500/2000 ms, time since last trade, last eight signs/log sizes/interarrival times/price changes. At most two seconds of time-window history plus the last eight events. Sample the first callback in each absolute 10ms bucket after 2s warm-up. Last-eight history must also be contained in the fit interval; record actual feature information intervals. Information ends at target end. Purge targets at fit/fold boundaries, including the entire 5ms execution delay. No labels before activation are counted.

Fixed budget: exactly four models, each on five expanding train-only folds with initial fraction 0.375: unconditional, last-sign Markov (Laplace 1), standardized L2 multinomial logistic C=1, depth-6 classification tree with minimum leaf 200, seed 0. No threshold or hyperparameter sweep. Fit transforms and models on each eligible prefix only; no balanced class weights. Primary success: >=1% aggregate four-class log-loss reduction against both baselines and positive paired improvement in >=3/5 folds. Report buy/sell/any ROC AUC, Brier scores, reliability bins and sample counts. Compare all attempts; select lowest pooled log loss, explicitly a development selection. Freeze one full-train fitted predictor after evaluation; do not score its fit data as OOS.

Market/FIFO reconstruct from origin; each evaluation fold has a fresh account and cold trade history. Warm-up and labels crossing its end are excluded consistently for every model. No opening of validation/test. Train was previously inspected descriptively for size/timing counts and market statistics, with no prediction outcomes. Prior R1/R2 results are context, not reused training data.

## 2. Proposed mechanism and use

Deliver a bounded streaming predictor consuming the public trade callback and returning probabilities after the current observation. A fit adapter exports scalar/array coefficients or a small tree into the same standalone source. Native runner evaluation records prediction outcomes and exact feature/label intervals. Synthetic checks cover split matches, side semantics, causal windows, latency, fold purge, prefix fit and exported inference parity.

This is a predictor requested by the user, not a change to the incumbent trading policy. The probe sends no orders: PnL, fills, inventory and penalties must all remain zero. Forecast skill does not establish a profitable quoting/taking response; that requires a separate execution hypothesis, risk budget and paired trading experiment. No submission.

## 3. Results after running

Not run. Decision: pending. If richer history fails the criterion, retain the best measured baseline predictor and report the negative result rather than claiming bot-specific skill.

### Progress

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 00:48 | LufyCZ / gpt-6.1-sol / high | Register target, folds, fixed four-model budget and attribution limit | Not run |
