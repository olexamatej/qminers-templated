# Inventory-aware action-value policy

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T044333120901Z-2716b62c7a82](../runs/20261108T044333120901Z-2716b62c7a82/outcome.json) | r3-20261108-043900z-inventory-action-value-parent | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 195389 | 9421 | 460.47 | expanding-walk-forward-v1 / fit=hb25-all-trades-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 39077.7 | 5210.36 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27752.53; F2: 34960.0; F3: 65063.0; F4: 26677.0; F5: 40936.0 |
| [20261108T044333123620Z-c5feed6d8ab1](../runs/20261108T044333123620Z-c5feed6d8ab1/outcome.json) | r3-20261108-043900z-inventory-action-value-off | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 195389 | 9421 | 460.47 | expanding-walk-forward-v1 / fit=hb25-all-trades-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 39077.7 | 5210.36 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27752.53; F2: 34960.0; F3: 65063.0; F4: 26677.0; F5: 40936.0 |
| [20261108T044426692750Z-ede2528a53e1](../runs/20261108T044426692750Z-ede2528a53e1/outcome.json) | r3-20261108-043900z-inventory-action-value-learned | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | 184434 | 9871 | 410.47 | expanding-walk-forward-v1 / fit=hb25-all-trades-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36886.7 | 4918.23 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 23241.53; F2: 33629.0; F3: 63945.0; F4: 23879.0; F5: 39739.0 |
| [20261108T044429920660Z-e6498c440e82](../runs/20261108T044429920660Z-e6498c440e82/outcome.json) | r3-20261108-043900z-inventory-action-value-reversed | LufyCZ · gpt-6-astra · xhigh | 1021586b / train | Dokončeno | -45843.3 | 21208 | 228.3 | expanding-walk-forward-v1 / fit=hb25-all-trades-ols-v1 / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -9168.66 | -1222.49 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: -2514.3; F2: -12292.0; F3: -2342.0; F4: -14154.0; F5: -14541.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->


Who: LufyCZ / gpt-6-astra / xhigh (detected in runner records).

## Hypothesis and architecture

Learn the incremental economic value of cancelling quotes and flattening for one second versus continuing C003. A frozen eleven-feature ridge model predicts the five-second PnL difference per initial inventory lot. It intervenes only above a predeclared 0.5 tick/lot margin. The hypothesis is that inventory-conditioned decisions preserve profitable positions while removing harmful ones. [Protocol](PROTOCOL.md).

The new policy observes public book state in the existing FV hook and controls `_side` and `_take`. It reuses the existing cancel, flatten, latency, pending-order and private-fill machinery. The original public callback, `_features` and `_ingest_flow` remain unchanged. Active strategies and shared simulator/evaluator code were not modified.

## Results

**Decision: archive; no promotion.** The learned policy loses in all five folds, and its paired t=-3.45 rejects the profit-improvement hypothesis. Do not widen this model/threshold family.

| Policy | Run | PnL | Delta vs parent | Paired t | Penalty | Sampled drawdown |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| parent | `20261108T044333120901Z-2716b62c7a82` | 195388.53 | +0.00 | — | 460.47 | 9421 |
| off | `20261108T044333123620Z-c5feed6d8ab1` | 195388.53 | +0.00 | control | 460.47 | 9421 |
| learned | `20261108T044426692750Z-ede2528a53e1` | 184433.53 | -10955.00 | -3.45 | 410.47 | 9871 |
| reversed | `20261108T044429920660Z-e6498c440e82` | -45843.30 | -241231.83 | -5.79 | 228.30 | 21208 |

OFF reproduces every parent fold metric and every PnL CSV hash exactly. The learned policy loses **10955 (-5.61%)**. Its fold PnLs are **23241.53 / 33629 / 63945 / 23879 / 39739**; matched parent **27752.53 / 34960 / 65063 / 26677 / 40936**. [Screen](screen.md), [structured results](summary.json), [paired statistics](learned-paired.json).

## Where the money went

The [explanation replay](explain.json) reproduces both recorded totals. Learned minus parent = **-8647 spread capture -2358 inventory carry +50 penalty savings = -10955**. The loss appears in both calm (-6903) and volatile (-4052) blocks.

The policy sent **147 flatten IOCs**, filling **10857 lots**. Time flat rose from **4.31 to 153.92 seconds**. Flatten fills had positive five-second markout (+3795.5 tick-lots), yet the whole policy lost money. This illustrates why fill markout cannot establish the value of intervening: changed passive fills, re-entry and later inventory all matter. Roughly 79% of the loss is the spread-capture difference.

## Training data and causality

`dataset.py` forks the native replay at the first passive-side decision. Continue and flatten branches inherit the same account, complete FIFO book, own market impact, pending messages and strategy memory. Both continue through the same future tape for five seconds, then use the native pending-message drain and sweep valuation. Only the offline label builder can see branch outcomes.

There are **1277** paired decisions from **the initial training prefix only**, after 60 seconds of history. The last label endpoint is **1349405833 us**, strictly before the first scored fold at **1350000684 us**. **183/1277** samples have flatten advantage above 0.5 ticks per lot; the unconditional mean advantage is **-1.880 ticks per lot**. These overlapping outcomes must not be summed into strategy PnL.

The action fit is frozen at that prefix boundary; base HB25 is refitted on the expanding prefix for each scored fold. All four canonical runner requests declare the same learned-model availability time. No scheduled future-fold weights, future event fields or validation/test observations are embedded in the strategy.

The internal chronological selector diagnostic had correlation **0.089**, with 22 selected opportunities averaging **-4.434 ticks/lot**. It is not independent forecast OOS evidence: the underlying HB25/FV weights use the whole initial prefix. The final five-fold replay is the economic test; the weak internal diagnostic was retained and no grid was tuned around it.

## Checks and limits

- Native fork self-check: identical continue branches have identical results; adding branches preserves the parent replay exactly; active flatten branches reduce inventory.
- Four focused policy tests cover malformed model input, finite weights and positive scales, warmup, threshold boundary, reversed preference, pending aggressive orders, buy/sell flatten symmetry and duplicate prevention.
- Full OFF parity, label endpoints, frozen source hashes and recorded five-fold model availability are asserted by the diagnostic scripts.
- `label_strategy.py` preserves the exact source hash used to generate labels. The evaluated source adds model-input validation and a 60-second deployment warmup matching the sampling intent; the label builder overrides the model decision method.
- Training covers only 22.5 minutes. Overlapping labels and rare jumps limit information. Labels measure one intervention followed by C003, while the evaluated model can intervene repeatedly; full-policy replay is essential.
- Endpoints use native EOF draining rather than a fixed liquidation trade. The exact endpoint times are stored and purged at the prefix boundary.
- No validation/test run, full-tape evaluation, submission or promotion. This rejects the tested model and intervention policy, not every possible action-value architecture.

## Reproduction

```bash
.venv/bin/python experiments/r3-20261108-043900z-inventory-action-value/dataset.py --self-check
.venv/bin/python -m unittest discover -s experiments/r3-20261108-043900z-inventory-action-value -p test_policy.py -v
.venv/bin/python experiments/r3-20261108-043900z-inventory-action-value/run_suite.py
.venv/bin/python experiments/r3-20261108-043900z-inventory-action-value/analyze.py
```

The suite reuses completed immutable results. Dataset and fit builders refuse to overwrite saved evidence.
