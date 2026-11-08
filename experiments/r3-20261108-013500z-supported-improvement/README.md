# r3-20261108-013500z-supported-improvement — justify inside-spread quotes

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member / model / effort: LufyCZ / gpt-6.1-sol / high. Branch:
`experiments/r3-20261108-013500z-supported-improvement`.

## 1. Hypothesis, registered before measurement

If passive quotes improve inside a wide spread only with sufficient directional
forecast support, C003 loses less to weak opening fills while preserving valuable
supported price improvement. This changes execution, not prediction or fitting.

Exact parent: [native baseline](../runs/20261108T012728272972Z-854800f2c86f/request.json),
217012 PnL; strategy SHA-256 `2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec`.
[Inventory-release diagnosis](../r3-20261108-012300z-inventory-release/README.md) shows
C003 flips from -100 to +100 through a 200-lot buy at bid+1 in a four-tick spread,
with combined forecast +.2846 ticks, 280 ms before the major adverse jump.
The age-release screen failed and is closed. The independently registered
[vacated-level guard](../r3-20261108-012200z-vacated-level-guard/README.md) also failed;
its unconditional no-improve control gained mostly in this jump and only 2/5 folds.
This mechanism therefore must be assessed across every fold, not just this known loss.

**Budget: three new five-fold policies**: augmented disabled, directional support
threshold .6 ticks (the parent's existing PULL_TH), unconditional MAX_IMPROVE=0.
Reuse and verify the just-measured exact baseline above; no grid, combinations or
extra thresholds. Same train-only Round 3 five expanding folds, .375 initial fraction,
fixed coefficients available at 1350000000 us, unchanged account resets, prefix book
reconstruction, zero embargo and EOF drain. FV's last label is 1349983773 us.
No new fit, validation/test analysis or competition submission.

Economic screen: >=2% net PnL gain, >=3/5 positive paired folds, penalty and sampled DD
no worse than baseline; mature maker/taker 1 s markouts each at least baseline minus
.03 ticks/lot. A separate risk contribution requires >=98% retained PnL, >=20% lower
worst sampled DD, penalty no worse, no fold worse than -10%, and the same markout floors.
Conditional support must improve on the unconditional control or offer a demonstrated
fold/risk advantage to justify its extra branch. Disabled economic metrics, curves and
ordered action/private digests must match exactly. No automatic promotion from a screen.

## 2. Proposed mechanism

Use the existing combined passive forecast, including C003's FV contribution. When
spread >1 and the buy-side forecast is below .6, cap a nonzero buy target at the
market bid; symmetrically cap a nonzero sell target at market ask when -forecast<.6.
Never restore a quote the parent already suppressed. Existing `_side` cancels orders
outside the new keep range, with normal 5 ms latency and inherited pending exposure.
Strong directional forecasts retain original improvement. IOC takes, order size,
limits, calibration and coefficients stay inherited. `IMPROVE_THRESHOLD=0` disables
this overlay; the unconditional control sets MAX_IMPROVE=0. Only these explicit
optional constructor parameters are accepted. No timestamps enter trading policy.

Tests cover weak/strong and buy/sell symmetry, disabled output, spread-one behavior,
no resurrection of pulled quotes and actual runner parameter loading.

## 3. Results

Not run. Decision pending. Code will remain in the experiment until the criteria
and disabled control are assessed; all measured attempts remain discoverable on main.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 01:35 | LufyCZ / gpt-6.1-sol / high | Register diagnostic-based quote-quality mechanism and fixed three-run budget | Not run |
