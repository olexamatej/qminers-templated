# R2 market anatomy: train-only latency, liquidity and signal diagnostics

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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
