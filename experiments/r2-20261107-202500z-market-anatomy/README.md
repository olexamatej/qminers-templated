# R2 market anatomy: train-only latency, liquidity and signal diagnostics

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · medium. Zpětně doplněno v [attribution.json](../attribution.json): Active T3/Codex runtime and git var GIT_AUTHOR_IDENT; registration 27d3cd23 and research/r2_market_anatomy_20261107/REPORT.cs.md.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Attribution: Dominik Huml / gpt-6.1-sol / medium. Registered 2026-11-07 UTC.

## Hypothesis and scope registered before measurement

R2's weak transfer of HB5/G/V may be explained by observable liquidity, short-horizon adverse selection or unstable signal calibration. This is an exploratory market diagnostic, not a new trading policy or a promotion experiment. The parent is [the R2 transfer benchmark](../r2-20261107-183000z-top-three/README.md), which has two losing folds for each policy. Existing sibling research in the read-only `research-r2-information-first` checkout will be reviewed as prior, already exposed evidence.

Only dataset `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, locked train `[67,3600000000)` microseconds is authorized. No validation/test economic rows or historical full-tape results will be consumed. A full-file hash is an integrity check, not economic exploration. Features use past observations; labels use last observed state at/before the horizon and exclude unavailable tails. Duplicate timestamps retain tape order. Time-weighted descriptions and regular-grid signal statistics will be distinguished.

## Planned methods and criterion

Reconstruct market-only public state with the native simulator. Describe spread, touch quantities/order counts, depth, activity, price variation and cancellations. Measure simple imbalance, flow and momentum against zero prediction using five expanding folds, initial fraction 0.375, with all labels contained in the corresponding prefix or scored interval. Use fixed horizons 5/20/100/1000/5000 ms; no threshold or parameter sweep. Any OLS fit uses prefix-only feature scaling/labels. Report per-fold stability, minute-cluster uncertainty, and spread/latency costs; predictive association is not executable PnL.

Cross-check source identity, train cutoff, as-of labels and sampled book/volume accounting against an independent FIFO reference on synthetic fixtures and a bounded train prefix. Reconcile existing trading receipts before using them for execution attribution. No new candidate is promoted without a separate matched native walk-forward trading comparison through `experiment.py run`.

## Results

Not run at registration. Analysis code, machine evidence and the Czech report will live in `research/r2_market_anatomy_20261107/`. Decision pending. No submission is authorized.

## Completed outcome

Decision: archive as completed, reusable market diagnosis; no strategy promotion. [Full Czech report](../../research/r2_market_anatomy_20261107/REPORT.cs.md), [reproduction](../../research/r2_market_anatomy_20261107/REPRODUCE.md), [saved artifacts](../../research/r2_market_anatomy_20261107/results/summary.json).

New native train-only extraction: 1,313,720 market events, independently reconstructed event-by-event with heap/OrderedDict FIFO. All touch prices, per-event matched quantities, 115,352 matches and volume conservation agree. Seven targeted tests pass, including 100 seeded numerical histories and reserve-cutoff economic-field guards. All 60 fitted diagnostic models have purged prefix training labels and same-fold scored labels. This is an analytical five-fold diagnostic, not a new trading-policy benchmark; all quoted PnL comes from verified pre-existing runner receipts.

The market has a 1.169 tick time-weighted spread; 87.76% of two-sided time is spread 1. Lasting queue liquidity is replaced quickly: cancelled live-order median lifetime 292.8ms. NI and short signed aggressive flow are more stable than volume QI alone. QI-following 1s movement is negative in all five windows when touch order-count and volume imbalance disagree. All 60 fixed model/horizon/fold touch-to-touch proxies remain negative; this does not refute selective incumbent takes. Only 27 at-least-10-tick midpoint jumps account for 67.4% of consecutive-valid-event squared variation.

Prior fixed-HB5 receipt/ledger audit confirms forecast-dependent behavior beats zero forecast and no passive skew in all five folds. Full supplied fixed F1-F3 accounts show both long/short closed-lot losses in the two losing folds and negative maker versus positive selective-taker 1s markouts. Do not mix this fixed cohort with the older refitted R2 baseline, or supplied refitted F4/F5 markout research.

No validation/test economic rows were consumed, no new trading strategy was measured and no submission was made. A proposed NI/QI disagreement passive-entry ablation requires a separate preregistered candidate and matched `experiment.py run` comparison.

## Actual attempts

| Attempt | Member / model / effort | Outcome |
| --- | --- | --- |
| registration / `27d3cd23` | Dominik Huml / gpt-6.1-sol / medium | Train-only scope and fixed diagnostics recorded before measurement. |
| extractor / `bfc0d848` | Dominik Huml / gpt-6.1-sol / medium | Native extraction succeeded; initial 60s no-missing-state selection rejected for unrepresentative coverage, retained in `rejected-attempt-01`. |
| corrected extraction / `c518661b` | Dominik Huml / gpt-6.1-sol / medium | 99.942% grid validity; full machine evidence and all fitted coefficients retained. |
| independent audit / `f65f49d8` | Dominik Huml / gpt-6.1-sol / medium | Full native/reference agreement, volume conservation, actual prior account reconciliation and source correspondence verified. |
