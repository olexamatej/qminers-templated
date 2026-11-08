# r3-20261108-053300z-book-state-trees

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / gpt-6-astra / xhigh.

## Hypothesis

Nonlinear interactions between multilevel public book state and the parent forecast supply incremental one-second direction that survives costs and native policy evaluation.

Mechanism: Fit one fixed small histogram gradient-boosted residual model on the initial prefix, using current depth/count imbalances at 0/1/3/7/19 ticks plus gap and concentration features. Compare a same-recipe model restricted to existing forecast/flow/volatility inputs. Add a bounded residual only to the take score; preserve quote and account machinery.

Baseline: [request](../runs/20261108T043535009620Z-774ef3edce7c/request.json), [outcome](../runs/20261108T043535009620Z-774ef3edce7c/outcome.json). Frozen strategy SHA-256: `e9b6f4a95dc344b1959e252c21cf9e0e2216d506a202a84445338873b14e3c22`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

[Protocol](PROTOCOL.md) fixed two histogram gradient-boosted residual fits: 28
public inputs including multi-level book shape, versus the first 10 existing
forecast/flow/volatility inputs. Each has 100 trees, max depth 3 / 7 leaves,
minimum leaf 200, learning rate .05, L2 10 and no early stopping or grid.
Only the take score would receive a bounded 0.5*tanh(residual/0.5) correction.
Parent quotes, forecast calibration, thresholds, inventory and orders stay intact.

Native observation produced 36000 market-only samples in 102.62 seconds, zero
orders/fills/PnL. The independent 200-second prefix matches all 2000 samples and
all columns exactly. Cached input timestamps precede observation time by less
than 10 ms. Two [book/inference tests](test_book_model.py) pass. Numeric tree export
matches sklearn predictions exactly for both models, including missing-value
branches; no sklearn import would be needed in the live single-file strategy.

## Results

**Decision: archive at the information gate; no native policy variant or promotion.**
[Fit and gate evidence](fit.json), [signal screen](signal-screen.md),
[numeric models](models.json), [predictions](predictions.npz).

Both models fit **12873** samples only, from 60 s onward. Last label time
**1349905000 us < 1350000000 us** availability; all five scored folds start later.
An initial-prefix OLS on parent score, FV, R3 and parent score × volatility defines
the residual target. Trees and OLS remain frozen across all scored windows.

| Score | 1 s mean IC | 1 s edge ticks/lot | Edge t | 5 s mean IC |
| --- | ---: | ---: | ---: | ---: |
| Parent | +0.252 | +1.964 | +6.49 | +0.104 |
| Full book model correction | +0.244 | +2.036 | +7.15 | +0.096 |
| Existing-state-only correction | +0.232 | +1.964 | +7.00 | +0.078 |

The book model's residual IC against the parent OLS residual is **+0.04167**.
Full-book score beats the same model without extra book features in **5/5**
windows, with mean IC gain **+0.01191**. This supports incremental nonlinear book
information under this diagnostic; it is not a measured policy gain.

However, the combined full score is below the parent by **-0.00864 mean IC**,
with fold changes **-0.01347 / -0.01970 / -0.00754 / -0.01127 / +0.00876**.
Only 1/5 folds improve, so it fails the predeclared >=.005 and >=4/5 gates.
Positive residual correlation and selected-tail edge do not cancel that failed
criterion. No correction bound, tree recipe, feature subset or horizon was tuned
in response. The observed +0.072 ticks/lot edge difference is not a paired native
PnL estimate and is not a reason to promote.

The orderbook helps this learned residual model, but adding the bounded residual
to the incumbent is not a better overall ranking. A different policy objective
would be a separate hypothesis; this model recipe and integration are closed.

No new strategy PnL. Current parent remains **226292.56** on five Round 3 train
folds. Fitted models are preserved as research artifacts, but enabling BOOK_MODE
in the source requires a passed information gate; they were not embedded after
this failure. No validation/test, full-tape replay or submission.
