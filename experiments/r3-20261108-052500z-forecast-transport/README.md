# r3-20261108-052500z-forecast-transport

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

Separating corrected forecast ranking from its take-policy scale preserves information gains without the extra turnover that defeated the prior residual forecast.

Mechanism: Reuse the frozen seven-feature R3 residual correction, including visible-depth imbalance. Fit monotone absolute-score quantile transport on the initial prefix, separately for calm and volatile spread-one public books, mapping corrected take forecasts to the parent scale. Keep quote forecasts, calibration, thresholds, account and execution machinery unchanged.

Baseline: [request](../runs/20261108T043535009620Z-774ef3edce7c/request.json), [outcome](../runs/20261108T043535009620Z-774ef3edce7c/outcome.json). Frozen strategy SHA-256: `e9b6f4a95dc344b1959e252c21cf9e0e2216d506a202a84445338873b14e3c22`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

See [the fixed protocol](PROTOCOL.md). Separate residual forecast ranking from its
policy scale using a monotone prefix-only map; preserve parent quote/pull and
accounting code. [Implementation](strategy.py), [calibration recipe](fit.py),
[four tests](test_transport.py). Tests cover monotonicity, symmetry, identity,
bounds, duplicate knots, signed residual arithmetic, unchanged parent forecast
and excluding future observations from fitting.

## Results

**Decision: archive at the information gate; no calibration fit or trading run.**
[Information gate](information-gate.json), [signal screen](signal-screen.md).

The reused residual does not improve the current C006 parent at the primary
one-second horizon. Raw rank IC changes by **-0.000157** on average; fold changes
are **-0.004199 / +0.003292 / +0.007725 / -0.005485 / -0.002118**, only 2/5 positive.
This fails the predeclared positive mean and >=3 improved-fold requirements.
One-second raw edge is +1.803 ticks/lot (t=7.26), but much of that is inherited
parent direction: incremental IC is -0.111 and incremental R² -0.00070.
At five seconds raw edge is +3.371 (t=3.36), residual IC -0.006 and ΔR² +0.00144;
this secondary result does not authorize changing the primary horizon.

The previous C003 residual study's improvement does not transfer to the current
C006 score under this public-only screen. This leaves the transport architecture
unproven; it does not establish that every calibrated policy is ineffective.
The protocol stops before fitting maps or native variants when information fails.
`fit.py` enforces that gate; enabling RT_MODE=2 without fitted maps raises an error.
Default RT_MODE=0 remains the parent behavior, not a promoted successor.

Native market-only observation: 36000 samples, zero orders/fills/PnL, 90.85 seconds.
The independently repeated 200-second prefix matches all 2000 samples and columns
exactly. Signal prefix checks pass. Initial observer invocation used a positional
argument for a keyword-only API and exited before replay; the corrected invocation
and original error are preserved. Attribution: LufyCZ / gpt-6-astra / xhigh.

No new strategy PnL. Parent remains **226292.56** across five Round 3 train folds.
No validation/test, full-tape replay or submission. The four policy variants were
predeclared but correctly not run after the information gate failed.
