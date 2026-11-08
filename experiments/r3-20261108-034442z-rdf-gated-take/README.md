# r3-20261108-034442z-rdf-gated-take

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T035540707484Z-106dcdcd75ed](../runs/20261108T035540707484Z-106dcdcd75ed/outcome.json) | r3-20261108-034442z-rdf-gated-take-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T035540716021Z-15e422fb5258](../runs/20261108T035540716021Z-15e422fb5258/outcome.json) | r3-20261108-034442z-rdf-gated-take-w50 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 214127 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42825.4 | 5710.06 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26876.0; F2: 40836.0; F3: 71239.0; F4: 28143.0; F5: 47033.0 |
| [20261108T035540722417Z-bc0fc9fe4e63](../runs/20261108T035540722417Z-bc0fc9fe4e63/outcome.json) | r3-20261108-034442z-rdf-gated-take-on | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 215614 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43122.8 | 5749.71 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26798.0; F2: 41355.0; F3: 71329.0; F4: 28443.0; F5: 47689.0 |
| [20261108T035540732901Z-9008480ead16](../runs/20261108T035540732901Z-9008480ead16/outcome.json) | r3-20261108-034442z-rdf-gated-take-vol | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 215614 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43122.8 | 5749.71 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26798.0; F2: 41355.0; F3: 71329.0; F4: 28443.0; F5: 47689.0 |
| [20261108T035559409051Z-de5d0566e983](../runs/20261108T035559409051Z-de5d0566e983/outcome.json) | r3-20261108-034442z-rdf-gated-take-flip | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 216588 | 9224 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43317.6 | 5775.68 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27068.0; F2: 41907.0; F3: 71937.0; F4: 29167.0; F5: 46509.0 |
| [20261108T035603527576Z-9c5b38ec2d73](../runs/20261108T035603527576Z-9c5b38ec2d73/outcome.json) | r3-20261108-034442z-rdf-gated-take-late | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 216406 | 9624 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43281.2 | 5770.83 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27940.0; F2: 41437.0; F3: 70588.0; F4: 29059.0; F5: 47382.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If the gated take forecast adds a replenishment-deficit term (eaten minus refilled touch lots over 500 ms plus an unrefilled-depletion age flag), paired fold PnL improves >=2% with t>=2 vs C003 because missing refills signal cascade continuation that HB25 and FV do not observe

Mechanism: Gated branch only: t_pred += RDF_W_TAKE*rdf after the FV addition; rdf = tanh(((E_ask-R_ask)-(E_bid-R_bid))/500) + RDF_AGE_W*age flag (Fable 01 F1). Calm state, passive channel, sizing unchanged.

Baseline: [request](../runs/20261108T014214795881Z-2280d24274f4/request.json), [outcome](../runs/20261108T014214795881Z-2280d24274f4/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': 850.0, 'max_drawdown': 12030.0, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: RDF_W_TAKE=0 reproduces C003 exactly; sign-flip RDF_W_TAKE=-0.25 must lose; RDF_DELAY_US=2e6 placebo must not match

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

**Decision: refuted; archive. Family closed per the preregistered stop rule (RDF-1 and RDF-2 both |t| < 2, both negative). No window/scale sweep.**

Implementation: Fable design 01 §F1 / 03 §2 X1, coded by Codex `gpt-6-astra` (reasoning high) from a spec written and reviewed by `claude-opus-5-5` (high), which also ran every measurement. Its own ID high-water mark, market-maker-only eaten volume, refill = fresh market lots at or better than the vacated price, and acceptance and timeout handling are in `_rdf_update`. Kwargs: `RDF_W_TAKE` (0 = off), `RDF_AGE_W`, `RDF_W_US`, `RDF_SCALE`, `RDF_T0_US`, `RDF_T1_US`, `DEP_MIN_Q`, `RDF_CANCEL_DEP`, `RDF_OWN_FILLS`, `RDF_W_FAIR`, `RDF_DELAY_US` (placebo). Prefix smoke checks (first 400k train rows): [smoke-prefix.md](smoke-prefix.md). Disabled reproduces all 10 291 parent actions. There were 1.19 trade depletions/s, mean refill latency 66–72 ms, and most episodes end in acceptance.

Walk-forward screen [screens/20261108T035619120410Z-4b4be0ae5929.md](screens/20261108T035619120410Z-4b4be0ae5929.md), baseline C003 `20261108T014214795881Z-2280d24274f4` (217 012):

| Variant | Run | Overrides | PnL | Δ % | paired t |
| --- | --- | --- | ---: | ---: | ---: |
| off | `20261108T035540707484Z-106dcdcd75ed` | — | 217 012 | 0 | control ok |
| vol (RDF-1) | `20261108T035540732901Z-9008480ead16` | W .25, age 0 | 215 614 | −0.64 | −1.07 |
| on (RDF-2) | `20261108T035540722417Z-bc0fc9fe4e63` | W .25, age .25 | 215 614 | −0.64 | −1.07 |
| w50 (RDF-3) | `20261108T035540716021Z-15e422fb5258` | W .5, age .25 | 214 127 | −1.33 | −1.76 |
| flip (RDF-C1) | `20261108T035559409051Z-de5d0566e983` | W −.25 | 216 588 | −0.20 | −0.30 |
| late (RDF-C2) | `20261108T035603527576Z-9c5b38ec2d73` | W .25, 2 s delay | 216 406 | −0.28 | −0.38 |

Penalty 350 (late 300) and DD 9624 (flip 9224) are within budget everywhere.

Observations:
- RDF-1 and RDF-2 are identical in every fold. This is structural: gated takes require spread 1 (`TAKE_S1`), and when the spread returns to 1 after a depletion the opposite best has reached the vacated price. So every open episode has already been cleared as "accepted" whenever a take can fire, and the age flag can never act on a take. Fable's equivalence warning (01 §F1.E) applies in full.
- `explain on --baseline`: Δ −1398 = spread −732, carry −666; `_take` +1594 lots with 1 s markout −320 and 5 s −2704. The extra and removed takes are no better than the parent's.
- Sign-flip and delayed placebo are both within noise as well. The term moves marginal decisions without direction, so `rdf_vol` adds nothing measurable over HB25+FV at the gated take threshold.

Not run: the `signal_lab` gated-mask incremental screen (needs a per-callback order-level feature adapter). The trading test was cheaper (~9 s per walk-forward run) and decisive under the stop rule. RDF-F (prefix-fitted weight) is reserved for an RDF-2 pass, so it does not run.
