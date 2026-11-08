# r3-20261108-042830z-book-collapse

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T042902498562Z-45910d25c4bc](../runs/20261108T042902498562Z-45910d25c4bc/outcome.json) | r3-20261108-042830z-book-collapse-baseline | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 195389 | 9421 | 460.47 | expanding-walk-forward-v1 / fit=hb25-all-trades-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 39077.7 | 5210.36 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27752.53; F2: 34960.0; F3: 65063.0; F4: 26677.0; F5: 40936.0 |
| [20261108T043101007717Z-b8a0a35aeca3](../runs/20261108T043101007717Z-b8a0a35aeca3/outcome.json) | r3-20261108-042830z-book-collapse-off-v2 | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 195389 | 9421 | 460.47 | expanding-walk-forward-v1 / fit=hb25-all-trades-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 39077.7 | 5210.36 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27752.53; F2: 34960.0; F3: 65063.0; F4: 26677.0; F5: 40936.0 |
| [20261108T043101016600Z-3de6ed14c9a6](../runs/20261108T043101016600Z-3de6ed14c9a6/outcome.json) | r3-20261108-042830z-book-collapse-flat-v2 | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 189770 | 1993 | 460.47 | expanding-walk-forward-v1 / fit=hb25-all-trades-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 37953.9 | 5060.52 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 18938.53; F2: 34679.0; F3: 73970.0; F4: 25483.0; F5: 36699.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / gpt-6-astra / xhigh.

## Hypothesis

Flatten when both visible book sides collapse below 1000 lots and spread is at least 3 ticks to reduce jump inventory losses without removing normal volatile-trend profits.

Mechanism: At 2615-2617 s before the 93-tick fall both visible sides shrink below 1000 lots; winning trend blocks retain several thousand visible lots per side. Cancel quotes and use the existing flat IOC/cooldown while this symmetric liquidity vacuum persists.

Baseline: [request](../runs/20261108T032151840118Z-b932d9b73848/request.json), [outcome](../runs/20261108T032151840118Z-b932d9b73848/outcome.json). Frozen strategy SHA-256: `8ae044a248c234fe0a7e2387b808294792155e4666adfe61f3d1cfd0b5584d8a`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `hb25-all-trades-ols-v1`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: THIN_GUARD=0 reproduces C003; test only THIN_GUARD=1000, with the existing flat sizing, latency and inventory accounting.

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Decision: **archive; no promotion**. Five-fold expanding train replay, matched
refitted baseline `20261108T042902498562Z-45910d25c4bc`, control
`20261108T043101007717Z-b8a0a35aeca3`, candidate
`20261108T043101016600Z-3de6ed14c9a6`. OFF reproduces every baseline fold exactly.

PnL **195388.53 → 189769.53**, delta **-5619 (-2.88%)**, paired **t=-0.41**,
95% interval **[-32363, +21125]**. Sampled maximum drawdown falls
**9421 → 1993 (-78.8%)**; penalty stays **460.47**. This does not demonstrate
a profit improvement. No grid expansion: |t|<2.

[Final screen](screens/20261108T043147259866Z-f60a92a78599.md).
The mechanism reduces observed tail loss but also exits profitable jumps.
This is train-selected risk evidence, not proof of a better live strategy.
The incumbent remains unchanged; validation/test and submissions were not opened.

Expose the mechanism in `strategy.py` as a constructor keyword whose default keeps the parent behavior, then measure everything in one step (publishes the hypothesis, registers variants, reuses the comparable baseline or measures `baseline.py`, writes `screens/<id>.md`):

```bash
python experiment.py try r3-20261108-042830z-book-collapse --variant off --variant on:FLAG=1
python experiment.py explain <variant-run> --baseline 20261108T032151840118Z-b932d9b73848
```

Keep baseline.py unchanged; never relax comparison checks to reuse an incompatible score. Record the decision here with links to the screen file. Manual equivalent:

```bash
python experiment.py run --config experiments/configs/r3-20261108-042830z-book-collapse-baseline.json --fit hb25-all-trades-ols-v1 --folds 5 --initial-train-fraction 0.375 --training-method expanding --model-available-us 0
python experiment.py run --config experiments/configs/r3-20261108-042830z-book-collapse-C001.json --fit hb25-all-trades-ols-v1 --folds 5 --initial-train-fraction 0.375 --training-method expanding --model-available-us 0
python experiment.py focus --baseline 20261108T032151840118Z-b932d9b73848 --min-gain-pct 2.0 --min-gain 0.0 --min-t 2.0
```

## Order-book evidence and implementation

`analyze.py` selects the three worst and three best 30-second blocks from the
parent's five train fold PnL curves, then joins the market-only causal book pack.
`blocks.json` records selection and `book_seconds.csv` records one-second book
aggregates. Selection by realized PnL is retrospective diagnosis, not a live signal.

Observed: the worst block, 2610–2640 s, loses 9064. At 2615 s visible bid/ask depth
averages 179/750 lots; at 2616 s it is 318/186. The best bid then falls from 9861
to 9768 during second 2617. The other losing jump block, 3390–3420 s (-1417),
also has shallow two-sided depth before a reversal upward. Winning blocks
2010–2040 (+10448), 2310–2340 (+11390), and 2430–2460 (+11751) generally retain
several thousand visible lots on each side while price trends and reverses.
These examples motivate a risk response but do not prove its general benefit.

One predeclared setting: at least a three-tick spread and no more than 1000
visible market lots on either side. Cancel passive orders, suppress new forecast
takes, and use the parent's `_flat` IOC with its existing pending-order check,
minimum size and 200 ms cooldown. No direction prediction or position expansion.
Normal behavior resumes once the condition clears. Public own orders are excluded.

Scope: experiment strategy, two registered variants, boundary self-check, book
analysis and generated runner/catalog records; active strategies are unchanged.
The initial implementation changed the public callback and was rejected by the
runner's exact feature-contract check before either variant ran. The final version
observes depth in the existing FV snapshot hook and acts in `_side`/`_take`;
`_features`, `_ingest_flow` and the public callback remain AST-identical to the
parent. The first failed screen is retained. No fit safeguards were relaxed.

Checks: self-check covers long/short flattening, disabled control, depth and spread
boundaries, own-order exclusion, zero inventory, and avoiding duplicate pending
flatten orders. The paired replay checks full control parity.

The 2610–2640 crash block improves by **8891**, from -9064 to -173;
3390–3420 improves by 2076. But 1350–1380 loses 6930 relative to the parent
and 3180–3210 loses 6730. See `block_deltas.json`. A symmetric liquidity
vacuum is therefore useful as a risk warning, but indiscriminate flattening
also gives up favorable inventory before jumps. No new thresholds were tried.
