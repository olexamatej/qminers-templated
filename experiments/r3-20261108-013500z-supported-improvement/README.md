# r3-20261108-013500z-supported-improvement — justify inside-spread quotes

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T013617576743Z-762fcc579fa6](../runs/20261108T013617576743Z-762fcc579fa6/outcome.json) | r3-supported-improve-disabled | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T013620776627Z-e5e038d9383f](../runs/20261108T013620776627Z-e5e038d9383f/outcome.json) | r3-supported-improve-supported | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 206814 | 6445 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41362.8 | 5515.04 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 17803.0; F2: 39698.0; F3: 74607.0; F4: 28704.0; F5: 46002.0 |
| [20261108T013623922287Z-47d3d0391175](../runs/20261108T013623922287Z-47d3d0391175/outcome.json) | r3-supported-improve-never | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 228769 | 4638 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45753.8 | 6100.51 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 17555.0; F2: 39698.0; F3: 89711.0; F4: 28899.0; F5: 52906.0 |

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

**Decision: archive for promotion.** Both changes improve the observed loss but fail the predeclared combined criteria; preserve them as experimental alternatives.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 01:35 | LufyCZ / gpt-6.1-sol / high | Register diagnostic-based quote-quality mechanism and fixed three-run budget | Not run |

### Actual results

| Policy / run | PnL | Delta | Folds won | Max sampled DD | Penalty | Time at >=100 lots | Maker / taker 1s markout |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C003 / 854800f2c86f | 217012 | 0 | — | 9624 | 350 | 74.44% | .242 / .875 |
| Disabled / 762fcc579fa6 | 217012 | 0 | parity | 9624 | 350 | 74.44% | .242 / .875 |
| Supported / e5e038d9383f | 206814 | -10198 (-4.70%) | 1/5 | 6445 | 350 | 74.49% | .123 / .876 |
| Never improve / 47d3d0391175 | 228769 | +11757 (+5.42%) | 2/5 | 4638 | 300 | 74.63% | .164 / .871 |

[summary.json](summary.json) links full run IDs and includes all per-fold outcomes.
Supported deltas: -9207 / -1649 / +2702 / -651 / -1393. Unconditional deltas:
-9455 / -1649 / +17806 / -456 / +5511. Never-improve has higher total PnL and lower
DD, but three folds lose and maker markout falls .078 ticks/lot; do not call this a
robust successor. Its gain remains dominated by F3. Time pinned at the limit barely
changes in either policy. The target minute improves from -6229 to -3527 for supported
and +11577 for never-improve, which is insufficient to justify choosing on that minute.

All disabled metrics, PnL hashes and ordered action/private digests match C003 exactly.
Five focused tests pass; the existing shared saved-run audit was reused, with its
previous output verified byte-for-byte unchanged. All economic/risk screen booleans
are false. No thresholds were widened or added. Current incumbent stays unchanged.
The reused baseline is source/plan/environment compatible with the three new runs.

Next distinct quantity hypothesis: allow weakly supported improved quotes to close
inventory only, with opening liquidity behind the market queue. This tests whether
removing an entire reducing quote in the price-only guard threw away useful fills.
No training/validation/test boundary changed and no submission occurred.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 01:38 | LufyCZ / gpt-6.1-sol / high | Three native five-fold comparisons | Disabled parity; supported loses 4.7%; unconditional +5.4% but fails breadth/markout floors; archive |
