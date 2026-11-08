# Zx7 — bounded-preserving flow scale EWMA

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T212243031751Z-e158a07f6d16](../runs/20261107T212243031751Z-e158a07f6d16/outcome.json) | r2-20261107-211854z-zx7-flow-ewma-Zx7-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T212302217202Z-66706916bddd](../runs/20261107T212302217202Z-66706916bddd/outcome.json) | r2-20261107-211854z-zx7-flow-ewma-Zx7-raw | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | -2970.78 | 50459.1 | 1306.78 | expanding-walk-forward-v1 / fit=hb8-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -594.156 | -79.2208 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16946.0; F2: -38629.12; F3: -10573.62; F4: 6256.0; F5: 23029.96 |
| [20261107T212444703140Z-8460d7020d33](../runs/20261107T212444703140Z-8460d7020d33/outcome.json) | r2-20261107-211854z-zx7-flow-ewma-Zx7-normalized | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 334.71 | 51006 | 1047.29 | expanding-walk-forward-v1 / fit=hb8-flow-ewma-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 66.942 | 8.9256 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 18479.0; F2: -39380.0; F3: -8618.25; F4: 7224.0; F5: 22629.96 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-211854z-zx7-flow-ewma / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-211854z-zx7-flow-ewma |
| Parent | Original frozen HB8; rejected [Zx6](../../archive/round2/experiments/r2-20261107-211218z-zx6-hb8-refit/README.md) is an ablation control only |
| Baseline | HB8 e1cfb6f5…c257; new same-source fixed and raw-refit controls |

## 1. Hypothesis

Normalizing unbounded flow volume/count inputs on their own causal scale reduces regime-dependent units and improves the complete refit. Preserve all bounded features. Source audit shows signed flow is already tanh bounded, so the exact first intervention is six unbounded log-flow inputs, not an invented claim that all HB8 flow is unbounded. No old weights will be applied to new units. This is a new mechanism on original HB8; Zx6's rejected weights are not inherited/promoted.

Primary criterion against fixed original HB8: total PnL>=+1%, >=4/5 positive paired deltas, aggregate penalty no higher, worst fold no lower. Max sampled drawdown deterioration>5% is risk tradeoff, not promote. Isolated mechanism additionally needs delta>=.01*abs(raw-refit PnL), >=4/5 positive deltas, no penalty/worst-fold deterioration vs raw refit. Absolute scale handles a negative parent PnL without making a loss pass by multiplication. Budget exactly three remote five-fold batches, zero sweep; source changes require new controls.

Dataset R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 train[67,3600000000)us, expanding5/.375, embargo0 and complete interval containment. Score/reset contract unchanged. All public data explored; T1 not evaluated; no validation/test/submission.

## 2. What works and how

Proposed mechanism behind constructor flag flow_normalize (defaultFalse). Base index15 log1p(1s traded lots), and rich robust group indices6,13,20,27,34 log1p(trade counts over .1/.3/1/3/10s) each use an independent RMS. For current x and elapsed dt seconds, alpha=1-exp(-ln(2)*dt/120), m2 += alpha*(x*x-m2), output=x/max(1,sqrt(m2)). Initialize m2=1 at the first callback, no data-estimated prior; same-timestamp updates have alpha0. Reset each fold. This deterministic unit prior precedes the prefix, and all updates use only available prefix/online observations. All bounded features, price changes, depth inputs and EMA formulas remain unchanged. No centering, no alternative half-life or floor sweep.

New explicit recipe hb8-flow-ewma-v1 shares the verified complete fitting algorithm but validates the transformed feature source and archives its own recipe/params/source identity. Same raw-unit rcond1e-8, target, sampling50ms, U_MIX.5, R/gate/execution settings as Zx6. Whole-prefix information intervals include the new scale history. All six scales are rebuilt causally for training and reset to the same fixed unit prior at each score start; no last-score state crosses folds. Original strategy remains frozen.

Technical gates: disabled flag preserves all features and orders on a controlled tape; enabled flag preserves bounded feature components; half-life/time weighting, zero dt, no future effects, per-instance resets and offline/online parity tested. Existing runner fit tests remain valid. All economic evidence remote via existing experiment.py.

## 3. Actual results

**Archive: preregistered criteria failed.** If rejected, later independent work uses original HB8, not the rejected normalization settings. Zx8 robust target must then explicitly use the last supported feature contract rather than silently stack rejected changes.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:18:55.057124+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |

### Completed evidence

[All three remote attempts](remote-runs.json), [original HB8 comparison](compare-hb8.json), [raw-refit ablation](compare-raw.json), [remote provenance](remote-provenance.json). All complete, no retry or extra sweep. Native9 targeted fit/normalization checks, Python-reference4 normalization checks, evaluator21 and workflow7 tests pass; see tests-*.txt. Disabled native orders/trades match original byte-for-byte on a controlled tape.

| Fold | Fixed HB8 | Raw refit | Normalized refit | Delta fixed | Delta raw |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 11353.00 | 16946.00 | 18479.00 | +7126.00 | +1533.00 |
| 2 | -25763.00 | -38629.12 | -39380.00 | -13617.00 | -750.88 |
| 3 | -8962.77 | -10573.62 | -8618.25 | +344.52 | +1955.37 |
| 4 | 11867.00 | 6256.00 | 7224.00 | -4643.00 | +968.00 |
| 5 | 20830.00 | 23029.96 | 22629.96 | +1799.96 | -400.00 |

Aggregate PnL: fixed9324.23, raw-2970.78, normalized334.71. Normalization contributes+3305.49 versus raw but only3/5 fold deltas are positive. Against original fixed HB8 delta=-8989.52, also3/5 positive. Worst fold falls from raw-38629.12 to-39380, versus original-25763. Penalty falls versus raw1306.78 to1047.29, still exceeds fixed437.77. Max sampled fold drawdown is51006 versus raw50459.12 and original41813. Every acceptance gate is assessed on complete folds; no winning subset.

The bounded-feature preservation and causal scale mechanism are technically supported. This six-input normalization does not meet the trading criterion; it does not test other definitions of flow normalization. Preserve flag/fit recipe as a rejected mechanism. Next Zx8 changes label winsorization on original supported feature contract; it does not inherit the rejected normalized features or weights. No active promotion, validation/test access or submission. T1 not evaluated; public development evidence only.

Batch wall time including extraction/fit: hb8=17.56s, raw=101.08s, normalized=99.04s. Exact fit artifacts, scales' source definition, training intervals, prediction metrics and RSS remain in runner records.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:27:50.100015+00:00 | LufyCZ / gpt-6-astra / xhigh | Three remote five-fold batches | Archive normalization; preserve original HB8 parent |
