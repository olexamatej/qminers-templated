# r3-20261108-051500z-book-aware-sweep

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T051504928066Z-edb5b0411225](../runs/20261108T051504928066Z-edb5b0411225/outcome.json) | r3-20261108-051500z-book-aware-sweep-one | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 206002 | 9393 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41200.3 | 5493.38 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 21899.53; F2: 42690.0; F3: 69533.0; F4: 26028.03; F5: 45851.0 |
| [20261108T051504929290Z-6f429737e378](../runs/20261108T051504929290Z-6f429737e378/outcome.json) | r3-20261108-051500z-book-aware-sweep-book | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 226388 | 9104 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45277.5 | 6037 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27683.53; F2: 45247.0; F3: 74831.0; F4: 28562.03; F5: 50064.0 |
| [20261108T051504937669Z-1752c9ae4352](../runs/20261108T051504937669Z-1752c9ae4352/outcome.json) | r3-20261108-051500z-book-aware-sweep-off | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 226293 | 9212 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45258.5 | 6034.47 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27623.53; F2: 45471.0; F3: 75372.0; F4: 28562.03; F5: 49264.0 |
| [20261108T051504961625Z-6c10a36e9e31](../runs/20261108T051504961625Z-6c10a36e9e31/outcome.json) | r3-20261108-051500z-book-aware-sweep-budget | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 226388 | 9104 | 515.44 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45277.5 | 6037 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27683.53; F2: 45247.0; F3: 74831.0; F4: 28562.03; F5: 50064.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / gpt-6-astra / xhigh.

## Hypothesis

Book-aware IOC price planning improves completion of already-approved parent takes and earns at least 2 percent paired PnL without increasing risk.

Mechanism: At an existing parent take, derive extra price budget from signed forecast minus its existing threshold, then traverse only visible opposite-side market orders up to the requested quantity and within that budget. Keep touch pricing when visible touch quantity suffices. Compare forecast-budget-only and constant-one-tick controls to separate forecast pricing from current-book geometry.

Baseline: [request](../runs/20261108T043535009620Z-774ef3edce7c/request.json), [outcome](../runs/20261108T043535009620Z-774ef3edce7c/outcome.json). Frozen strategy SHA-256: `e9b6f4a95dc344b1959e252c21cf9e0e2216d506a202a84445338873b14e3c22`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

[Protocol](PROTOCOL.md) fixed OFF, book-aware, forecast-budget-only and constant
one-tick variants before measurement. The 27-line strategy addition changes only
IOC limit pricing after the parent's take decision and size calculation. It uses
current public market orders, excludes own liquidity, preserves pending-take
protection and leaves all risk/execution gates intact.

Three [focused tests](test_sweep.py) passed. OFF reproduces the parent aggregate
metrics and all five PnL CSVs byte-for-byte. Book-aware and budget-only also have
identical five PnL curves; this is economic equivalence on this tape, not proof
that their requested order streams are identical. [Verifier and summary](summary.json).

## Results

**Decision: archive; no promotion and no further slippage/depth/budget grid.**
[Paired screen](screens/20261108T051558935427Z-78799a64ecf4.md).

| Variant | Run | PnL | Δ parent | Paired t | Penalty | Sampled DD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| OFF | `20261108T051504937669Z-1752c9ae4352` | 226292.56 | 0 | control exact | 515.44 | 9212 |
| Book-aware, primary | `20261108T051504929290Z-6f429737e378` | 226387.56 | +95 | +0.09 | 515.44 | 9104 |
| Forecast budget only | `20261108T051504961625Z-6c10a36e9e31` | 226387.56 | +95 | +0.09 | 515.44 | 9104 |
| Fixed extra tick | `20261108T051504928066Z-edb5b0411225` | 206001.56 | -20291 | -4.74 | 515.44 | 9393 |

Primary fold deltas: **+60 / -224 / -541 / 0 / +800**, only 2/5 positive.
95% paired CI [-2019, +2209], detectable delta about 2158. It misses every PnL
improvement gate; reduced drawdown alone does not justify promotion. The fixed
one-tick control loses in all five folds, and its negative effect is statistically
resolved (the generated table's generic “inside train noise” text for t<2 is
misleading for a negative t=-4.74; the detailed paired verdict is correct).

## Why the economics fail

[Book-aware explain](explain-book.json): +95 = **+3011 inventory carry -2916 spread
capture**, with no penalty or terminal-mark change. It fills 1104 more taker lots
while submitting 28 fewer takes. Incremental one-second fill markout is -1435;
there is no supporting lower-variance gain. The extra carry almost exactly pays
for crossing deeper. Current-book clamping adds no economic benefit versus its
budget-only control on these five folds.

[Fixed-tick explain](explain-one.json): -20291 = **+24115 carry -44406 spread
capture**. It fills 21532 more taker lots but gives up 4283 passive lots, and its
one-second markout difference is -21189.5 (paired t=-4.04). Filling more quantity
is not inherently valuable: the marginal fills cost more than their carry earns.

## Important PnL periods

Retrospective 30-second blocks selected from the parent before this experiment;
see [reproducible calculation](summarize.py). They do not define strategy triggers.

| Train seconds | Parent | Book-aware | Fixed extra tick |
| --- | ---: | ---: | ---: |
| 2310–2340 | 12048 | 12048 | 11303 |
| 2370–2400 | 10554 | 10554 | 8590 |
| 2430–2460 | 12485 | 12059 | 11094 |
| 2610–2640 | -7312 | -7204 | -7515 |
| 2730–2760 | -205 | -205 | -303 |
| 3060–3090 | 192 | 192 | -250 |

The largest losing block recovers only 108 under the primary, while the largest
winning block loses 426. This is consistent with the overall null result, not a
robust crash defence. Parent stays C006 + TSL20 at 226292.56 train-WF PnL.
No validation/test, full-tape replay or submission was performed.
