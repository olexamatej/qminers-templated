# r3-20261108-020000z-opening-ioc-quality — learn opening IOC quality

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member / model / effort: LufyCZ / gpt-6.1-sol / xhigh (session detected).
Branch: `experiments/r3-20261108-020000z-opening-ioc-quality`.

## 1. Hypothesis, before measurement

Actual opening IOC fills provide causal feedback about whether a new IOC is worth
its entry price and inventory exposure. An online predictor of their one-second net
markout can reject negative-value opening quantity while preserving closing capacity.
This is an execution-quality estimator, not another spread/age/jump guard.

Exact parent: active C003 with optional closing-quote mode off, source SHA-256
`f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`,
[audited run](../runs/20261108T014214795881Z-2280d24274f4/request.json).
Read [opening/closing identity](../decisions/opening-and-closing-quantity.md),
[failed quote guards](../r3-20261108-014000z-reducing-improvement/README.md),
[historical fill-model failure](../r1-20261107-161000z-hb-decision/README.md),
and [late position lock](../r3-20261108-014200z-spread-position-lock/README.md).
Use actual own fills rather than hypothetical fresh marginal queues. This does not
remove selection bias or make one-second markout equal to total policy profit.

**Fixed budget: four native five-fold runs**: exact parent, observe-only augmented
parity control, learned opening gate, unconditional closing-only IOC control. No
other features, thresholds, horizons, priors or combinations after results. Stop
this hypothesis after the four policies, even if the model is inert.

Protocol: Round 3 locked train, five expanding folds, .375 initial train fraction;
fixed historical base coefficients/FV artifact available at 1350000000 us, FV last
label at 1349983773 us. No refit of those coefficients. Each fold resets account,
strategy and online model, reconstructs the prefix market book, then learns only
from earlier fills in that fold. Zero embargo; feature/label times and first/last
matured endpoints are recorded. Online update is part of the policy, even though
the runner's base-model fit mode is `fixed`. No new validation/test access or submission.

Success: >=2% total PnL gain, >=3/5 positive paired fold deltas, penalty and maximum
sampled fold DD <=parent. Also require the learned model's prequential MSE to beat
its static forecast-minus-half-spread prior on the same matured, post-warmup opening
matches, and justify selection against the unconditional closing-only control.
Disabled must match all economic metrics, curve hashes and ordered action/private
digests. No automatic promotion from the screen. All attempts remain on main.

## 2. Proposed mechanism

Only existing `_TAKE` IOC orders are affected. Decision features are fixed:
[1, clipped signed take forecast (0..4 ticks), signed inventory/MAX_POS,
volatile-regime indicator, log1p(min(realized volatility,50))]. Capture them before
submission. No fill-time feature is backfilled into a submission decision.

At each actual private match, compute opening quantity from inventory just before
that match; label only the opening portion. Label = direction*(market-only midpoint
at fill_time+1 s - actual fill_price), matured strictly after the endpoint using the
last public midpoint at/before it. Missing endpoint quotes and incomplete EOF labels
are excluded and counted. This already includes entry spread cost; never deduct it
again. The ridge target clips markout to [-5,5] ticks, with **one update per opening
match**, not per lot. Raw net tick-lots remain diagnostic; no independence claim.

Five-dimensional ridge starts A=32*I and b=A*[-.5,1,0,0,0]. No forgetting, no feature
scaling fit, update coefficients every 16 matured matches. Until 64 matched labels
mature, trade exactly like C003. After warmup, if expected net markout <=0, permit
only quantity that closes inventory; otherwise preserve the parent's order.
Count same-side remaining orders, including cancel-sent ones, against closing room.
A gate allowing zero quantity must not cancel existing queues as a side effect.
The unconditional control applies the same closing-capacity logic without learning.

Prequential model and prior predictions are stored at order decision time; errors
are scored only when the actual opening label matures. This is an on-policy,
fill-selected target; rejected openings have no counterfactual labels. Suppression
can freeze learning in rejected regions, a known limitation, not proof of no edge.
No policy uses tape timestamps, jump labels, future callbacks or held-out fitting.

Tests must cover sign symmetry, mixed closing/opening matches, submission-feature
capture, strict label endpoint maturity, missing/EOF labels, warmup, pending cancel
capacity, no queue disruption when opening is blocked, and ridge update/export.

## 3. Results

Not run. Decision pending.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 02:00 UTC | LufyCZ / gpt-6.1-sol / xhigh | Register fixed online recipe and four-policy budget | Not run |
