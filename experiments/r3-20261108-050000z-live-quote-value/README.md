# r3-20261108-050000z-live-quote-value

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

Fresh quotes that remain visible after 20 ms carry incremental executable direction beyond the parent historical-insert forecast; live fresh-quote value can improve selection without flattening profitable inventory.

Mechanism: Track publicly visible order births using a prior-callback ID high-water mark; exclude own orders, old depth reveals and large walls. Measure the symmetric price center and count imbalance of still-visible 20-500 ms quotes, with the center of all still-visible new quotes under 500 ms as an age-free control. Screen latency-adjusted direction and residual information against parent HB25, FV and R3 signals before an economic test.

Baseline: [request](../runs/20261108T043535009620Z-774ef3edce7c/request.json), [outcome](../runs/20261108T043535009620Z-774ef3edce7c/outcome.json). Frozen strategy SHA-256: `e9b6f4a95dc344b1959e252c21cf9e0e2216d506a202a84445338873b14e3c22`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

See [the predeclared protocol](PROTOCOL.md). No trading logic changed. A public-only
observer excludes own orders, old depth reveals and large walls; disappearing
orders leave its value estimate immediately. The age-free center is the fixed control.
Three snapshot tests passed. Independent first-200-second replay matched all 2000
samples and all columns exactly; signal_lab's truncated-prefix check also passed.

## Results

**Decision: archive; no trading variant or promotion.** The primary one-second
feature failed the predeclared executable-edge and residual-information gates.
Full five-fold evidence: [signal screen](signal-screen.md), [JSON](signal-screen.json).

| Feature, 1 s | Edge ticks/lot | Edge t | Residual IC | Incremental R² |
| --- | ---: | ---: | ---: | ---: |
| Live 20–500 ms quote center (primary) | -0.202 | -0.95 | -0.082 | -0.00135 |
| Age-free live quote center | +0.053 | +0.24 | -0.083 | -0.00139 |
| Live survivor count imbalance | +0.268 | +1.31 | -0.050 | -0.00100 |
| Survivor minus age-free center | +0.241 | +0.91 | -0.004 | +0.00045 |

The primary raw IC was positive in all five folds (+0.100 mean), but this did not
survive spread, latency and the parent's existing forecast controls. The five-second
primary edge was +0.445 ticks/lot with t=0.67, also unresolved. Positive raw directional
association is not incremental strategy profit. No window or threshold grid followed.

Parent strategy PnL remains **226292.56** on five Round 3 train folds. The zero-order
observer has zero PnL by construction; its signal edge is not a trading PnL. Parent
forecast coefficients become available at 1350 s: initial-prefix residual diagnostics
condition on these fitted parent features and are not independent parent OOS scores.
Scored folds begin at 1350 s. No validation/test or submission was performed.

## Screening correctness

These results were rerun after fixing tied ranks in `tools/signal_lab.py`
(commit `3c73b4396`, merged in `65ea3594d`). Equal feature values previously got
chronological ranks: a sparse binary feature could score 1.0 instead of 0.054745.
The corrected implementation uses average ranks. The regression test fails on the
old implementation and all three signal-lab tests pass with the fix.
Original outputs remain in `signal-screen-before-tie-fix.*`; current
`signal-screen.*` files are authoritative. The primary economic screen and archive
decision did not change. Older signal-lab IC evidence elsewhere was not recomputed;
existing strategy PnLs do not use this correlation function and are unchanged.
