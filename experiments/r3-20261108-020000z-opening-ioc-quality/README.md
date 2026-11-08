# r3-20261108-020000z-opening-ioc-quality — learn opening IOC quality

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T020209787390Z-7539954c0d0b](../runs/20261108T020209787390Z-7539954c0d0b/outcome.json) | r3-20261108-020000z-opening-ioc-quality-baseline | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T020212195094Z-dd4a336b4f19](../runs/20261108T020212195094Z-dd4a336b4f19/outcome.json) | r3-opening-ioc-observe | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T020320893795Z-91b3e94dc665](../runs/20261108T020320893795Z-91b3e94dc665/outcome.json) | r3-opening-ioc-learn | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 214544 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42908.8 | 5721.18 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27374.0; F2: 41347.0; F3: 71262.0; F4: 27166.0; F5: 47395.0 |
| [20261108T020323920852Z-986cad5d4d6a](../runs/20261108T020323920852Z-986cad5d4d6a/outcome.json) | r3-opening-ioc-close | LufyCZ · gpt-6.1-sol · xhigh | 1021586b / train | Dokončeno | 36667 | 9148 | 50 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 7333.4 | 977.787 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14664.0; F2: 10876.0; F3: -4511.0; F4: 5745.0; F5: 9893.0 |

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

**Decision: archive this fixed recipe; no promotion or threshold expansion.** The online gate fails both its economic and predictive criteria.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 02:00 UTC | LufyCZ / gpt-6.1-sol / xhigh | Register fixed online recipe and four-policy budget | Not run |

### Actual outcomes

| Policy / run | PnL | Delta | Paired fold deltas | Penalty | Max sampled DD |
| --- | ---: | ---: | --- | ---: | ---: |
| Exact C003 / 7539954c0d0b | 217012 | 0 | — | 350 | 9624 |
| Observe only / dd4a336b4f19 | 217012 | 0 | exact parity | 350 | 9624 |
| Learned opening gate / 91b3e94dc665 | 214544 | -2468 (-1.14%) | +364 / 0 / -643 / -2189 / 0 | 350 | 9624 |
| Closing-only IOC / 986cad5d4d6a | 36667 | -180345 (-83.10%) | -12346 / -30471 / -76416 / -23610 / -37502 | 50 | 9148 |

The learned gate wins one fold, ties two and loses two. Time at |inventory|>=100
falls only from 74.44% to 73.58%; drawdown and penalty do not improve. The closing-only
control loses every fold, including negative F3 PnL. This refutes a blanket opening-IOC
restriction **for C003 on this train cohort**, not a universal rule to increase exposure.

The learned model's prequential clipped-target MSE is **7.3739**, versus the static
forecast-minus-half-spread prior's **7.1650** on the **same 1692** matured post-warmup
opening matches (+2.92% error). In observe mode, where execution remains identical to
C003, model MSE is 7.3630 versus prior 7.2325 on 1682 matches (+1.80%). Thus this recipe
adds no demonstrated predictive value even before using it to change decisions.

There are 5791 gated `_take` checks, not independent orders/opportunities; repeated
checks include waiting for capacity. The gate is not inert. The learned policy has
2028 matured opening matches/92614 lots, versus 2018/94315 for observe; both censor
seven matches/188 lots at EOF, with no missing midpoint labels. The close-only control
records zero actual opening IOC matches in this sample. Model reset, strict label
maturity and feature/endpoint bounds pass per fold.

### A generic metric warning supported by this example

Raw opening-fill markout actually **improves**: observe 80201.5 tick-lots / 94315 lots
= about .8504 ticks/lot; learned 80988.5 / 92614 = .8745. Yet total strategy PnL drops
2468. This is a changed, fill-selected cohort and a one-second valuation, not realized
counterfactual incremental profit. Do not promote a gate from that subset metric.
[Dedicated decision record](../decisions/fill-markout-is-not-policy-profit.md).

### Evidence, verification and limits

[summary.json](summary.json) has complete IDs, curve/execution digests, every model's
coefficients, label bounds, opening volumes and original screen booleans; reproduce
with [summarize.py](summarize.py) and the four full run IDs. [comparison.json](comparison.json)
checks compatible execution source, data, plan and environment. Observe-only matches
all economic metrics, all five curve hashes and ordered action/private-event digests;
the exact baseline also reproduces the prior C003 audit. Eight focused model tests
pass. No active strategy or registry is edited by this experiment.

Each request's base fit is fixed; the standalone opening model learns incrementally
from earlier matched outcomes in its score interval. First submission-feature and
last matured-label times are retained per fold. All feature history is from that
fold's cold start; historical base coefficients were separately available at 1350 s.
No label crosses a reset/EOF boundary. Targets are clipped for learning/MSE, while
raw tick-lots above are unclipped. Matched labels from the same order can be correlated.
The recorded closing-only restriction is imposed at submission; actual private-fill
roles are scored separately and can in general change with other intervening fills.

Known limits: five features, finite on-policy samples, endogenous fill selection,
feedback from suppressing openings, no forgetting and clipped tail targets. These
results reject the specified recipe, not every possible opening-quality predictor.
Do not search another grid from this failed screen. No new validation/test data,
private evaluation or submission was used; this remains explored train evidence.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 02:06 UTC | LufyCZ / gpt-6.1-sol / xhigh | Four native expanding evaluations and strict parity/label audit | Learner -1.14%, MSE worse than prior; close-only -83.10%; archive |
