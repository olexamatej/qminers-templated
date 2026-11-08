# r3-20261108-004800z-trade-history — Short-history bot trade predictor

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T005431089089Z-724a8f46b330](../runs/20261108T005431089089Z-724a8f46b330/outcome.json) | r3-trade-history-constant | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 0 | 0 | 0 | expanding-walk-forward-v1 / fit=trade-history-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 0 | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 0.0; F2: 0.0; F3: 0.0; F4: 0.0; F5: 0.0 |
| [20261108T005503047308Z-8b66c8be7116](../runs/20261108T005503047308Z-8b66c8be7116/outcome.json) | r3-trade-history-markov | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 0 | 0 | 0 | expanding-walk-forward-v1 / fit=trade-history-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 0 | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 0.0; F2: 0.0; F3: 0.0; F4: 0.0; F5: 0.0 |
| [20261108T005503420649Z-cafe1bb39525](../runs/20261108T005503420649Z-cafe1bb39525/outcome.json) | r3-trade-history-logistic | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 0 | 0 | 0 | expanding-walk-forward-v1 / fit=trade-history-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 0 | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 0.0; F2: 0.0; F3: 0.0; F4: 0.0; F5: 0.0 |
| [20261108T005503837651Z-f24373383a27](../runs/20261108T005503837651Z-f24373383a27/outcome.json) | r3-trade-history-tree | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 0 | 0 | 0 | expanding-walk-forward-v1 / fit=trade-history-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 0 | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 0.0; F2: 0.0; F3: 0.0; F4: 0.0; F5: 0.0 |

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

The measured best model is **logistic regression**. It improves log loss in all five paired folds but misses the preregistered 1% minimum: 0.697% against unconditional frequencies and 0.620% against last-sign Markov. It is a usable, weak predictor of anonymous market-taker activity; this does not establish the identity or predictability of one particular bot.

All four runs completed on the native engine with the exact same fold plan, target hashes and **216,162** scored predictions over the five evaluation windows (approximately 1350–3600 seconds). The first 2s of each fold are warm-up; labels must end before its boundary and observed EOF. Samples overlap over their 100ms targets, so the row count is not an independent sample count. No confidence or statistical-significance claim.

| Model | Pooled four-class log loss (lower is better) | Mean fold buy AUC | Mean fold sell AUC | Mean fold any-trade AUC | Runner record |
| --- | ---: | ---: | ---: | ---: | --- |
| Unconditional | 1.290481 | 0.5000 | 0.5000 | 0.5000 | [constant](../runs/20261108T005431089089Z-724a8f46b330/request.json) |
| Last-sign Markov | 1.289481 | 0.5172 | 0.5160 | 0.5014 | [Markov](../runs/20261108T005503047308Z-8b66c8be7116/request.json) |
| Logistic | **1.281492** | **0.5442** | **0.5477** | **0.5386** | [logistic](../runs/20261108T005503420649Z-cafe1bb39525/request.json) |
| Depth-6 tree | 1.290490 | 0.5375 | 0.5319 | 0.5294 | [tree](../runs/20261108T005503837651Z-f24373383a27/request.json) |

AUCs are arithmetic means of the five fold AUCs, not pooled AUC. Every fold retains its calibration bins, Brier scores, sample/target hashes and exact prefix-fit intervals in `prediction.json` and `fit.json`. For logistic the mean predicted vs. observed probabilities are buy 34.25% vs 34.21%, sell 34.55% vs 35.03%, any 57.07% vs 57.29%; aggregate calibration alone does not prove good ranking or high-confidence accuracy. The tree's modest ranking improvement does not improve pooled log loss.

Logistic fold losses: 1.263016 / 1.276072 / 1.311290 / 1.261856 / 1.294996. Last-sign baseline: 1.269727 / 1.281472 / 1.327446 / 1.266754 / 1.301748. All account PnL, fills, traded lots, inventory, sampled drawdown and penalties remain zero by design. Full run times were 19.46 / 12.47 / 21.38 / 18.12 seconds for constant / Markov / logistic / tree, including fit/cache/runner work. These are not per-callback benchmarks.

**Decision: archive for promotion**, because the 1% criterion failed. Retain the selected logistic predictor as the requested research deliverable; no incumbent policy or active trading strategy was changed. Stop this grid as registered. Bot-specific identity, unfilled IOC requests, economic value and private-data behavior remain unverified.

### Frozen deliverable and integration

Use [frozen/predictor.py](frozen/predictor.py), an 11,095-byte standalone source containing the full-train fitted logistic coefficients. It uses public Trade fields and sends no orders. No pickle, external model file, file access, network or scientific runtime dependency is needed.

```python
# Local loading; embed the predictor class when integrating a single-file strategy.
from simulator.main import load_strategy_from_file

predictor = load_strategy_from_file(
    'experiments/r3-20261108-004800z-trade-history/frozen/predictor.py'
)
# Call this on every public callback, including callbacks without trades.
forecast = predictor.update(now_us, trades)
if forecast is not None:
    p_buy = forecast['p_buy']
    p_sell = forecast['p_sell']
    p_any = forecast['p_any']
```

The output is unavailable during the first two seconds. It refreshes on the first callback of each 10ms bucket; check `timestamp_us` for age. Buy and sell are marginal probabilities and can both occur; `classes` is [neither, buy only, sell only, both]. The target excludes the first 5ms, allowing for the stated exchange latency, and then spans 100ms. The last eight trades can reach beyond the two-second time windows. Source grouping merges fills of the same taker order within one callback; self-initiated user takes are excluded. No stable participant ID is used.

Prediction logging is disabled in the frozen source: it retains only two seconds of event-window history, the last nine events (eight lags plus their predecessor), and the latest forecast. Diagnostic array fields remain empty. The probe source enables recording only for evaluation.

[frozen/fit.json](frozen/fit.json) records 347,286 eligible full-train fit rows and actual information range [2219,3599987027] microseconds. [frozen/summary.json](frozen/summary.json) records attribution, all model results, criterion failure, source hashes and exact exported-stream parity over **347,297** forecasts from a native replay of train only. That parity replay verifies packaging, not independent predictive performance; the final model was fitted on these data. Validation/test were never opened.

### Reproduction and verification

The registered configs are `experiments/configs/r3-trade-history-{constant,markov,logistic,tree}.json`. Each was run with:

```bash
QMINERS_FOLD_JOBS=2 python experiment.py run \
  --config experiments/configs/r3-trade-history-logistic.json \
  --fit trade-history-v1
PYTHONPATH=tests:. python -m unittest tests.test_trade_prediction \
  tests.test_time_splits tests.test_evaluation tests.test_experiment_workflow -q
```

The native build was restored through `uv run --extra native python build_native.py` using the shared environment. Eight initial predictor checks and 37 split/runner/workflow regressions passed; a frozen-default test was added after packaging. [freeze.py](freeze.py) reproduces the audit and full-train fit in an output directory that does not yet contain `frozen/`; it refuses to overwrite immutable artifacts. Exact commands and sources for the measured runs are in their original runner records. Training arrays are disposable cache; compact extraction receipts, fits, sources and results are retained.


### Progress

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 00:48 | LufyCZ / gpt-6.1-sol / high | Register target, folds, fixed four-model budget and attribution limit | Not run |

| 2026-11-08 00:58 | LufyCZ / gpt-6.1-sol / high | Four native WF runs, frozen full-train fit and export parity | Logistic best; 0.697% vs constant, 0.620% vs Markov, 5/5 positive; 1% criterion failed |


### Celá páska Round 3 (výslovně povolená uživatelem, 2026-11-08)

Na pokyn uživatele („run cela paska for all of these“) byly kandidáty tohoto experimentu (tree, logistic, markov, constant) souvisle přehrány přes celou pásku Round 3 (jeden účet, 2 412 805 eventů, nativní simulátor, `exchange-simulator` execution config) pomocí [tools/replay_full_tape.py](../../tools/replay_full_tape.py) nad zachyceným zdrojem každého běhu (hash ověřen). Validation i test jsou tím prozkoumané, nejsou už nedotčeným holdoutem a výsledek nelze použít jako výběr na nedotčených datech. Padias / claude-sonnet-5-5 / high. Důkazy: [full-tape/](full-tape/), [whole-dataset-results.json](whole-dataset-results.json). Součet foldů a souvislý replay jsou různé účty.

| Kandidát | Celá páska PnL |
| --- | ---: |
| r3-trade-history-tree | 0.0 |
| r3-trade-history-logistic | 0.0 |
| r3-trade-history-markov | 0.0 |
| r3-trade-history-constant | 0.0 |
