# r3-20261108-014000z-reducing-improvement — price closing fills, budget opening fills

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

LufyCZ / gpt-6.1-sol / high. Branch `experiments/r3-20261108-014000z-reducing-improvement`.

## 1. Hypothesis, before measurement

C003's weakly supported inside-spread order should keep its closing opportunity but
must not fill enough quantity to reverse the position. Permit weak improved quotes
only up to zero inventory; once an order would open exposure, quote behind existing
market liquidity at the touch. Strong forecast support retains the original policy.
This tests quantity/position role, separately from the failed age-release and full
price-suppression mechanisms. Parent source hash is
`2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec`.

[Loss diagnosis](../r3-20261108-012300z-inventory-release/README.md): a 200-lot improved
buy with only +.285-tick forecast support flips -100 to +100, then a ~90-tick decline
arrives 280 ms later. [Price-only screen](../r3-20261108-013500z-supported-improvement/README.md)
reduces drawdown but hurts maker fill quality and fold consistency. This new mechanism
keeps the reducing part instead of removing the whole improving quote.

**Final fixed budget: two new five-fold native policies**, disabled and one enabled
`CLOSE_ONLY_IMPROVE=True`. No additional thresholds/configurations after this screen.
Reuse source/plan/environment-compatible C003 run `20261108T012728272972Z-854800f2c86f`
and unconditional control `20261108T013623922287Z-47d3d0391175`; do not rerun them.
Round 3 train only; five expanding folds, initial fraction .375, fixed coefficients
available at 1350000000 us, no new fit/embargo, same book-prefix reconstruction,
cold flat accounts and EOF drain. Repeated train selection remains development evidence.
No new validation/test/private evaluation or submission.

Acceptance unchanged from the previous screen: either >=2% PnL, >=3/5 positive paired
folds, DD/penalty <=baseline; or >=98% PnL, >=20% smaller worst sampled DD, penalty
<=baseline, no fold worse than -10%. Both require maker/taker 1 s markouts no worse
than baseline minus .03 ticks/lot. Disabled must reproduce metrics, curve hashes and
ordered action/private digests. Compare with the unconditional control to assess
complexity. Do not relax these rules after outcomes.

## 2. Proposed mechanism

In spreads wider than one tick, if the direction-specific combined passive forecast
is below the existing PULL_TH=.6, opening price targets are capped at market touch.
An improving quote on the side that closes inventory retains its price, but its local
inventory limit is zero, so total requested remaining quantity cannot intentionally
flip the position. Cancel oversized resting quotes and count cancel-sent quantities
until confirmation before replacing. Strongly supported quotes and existing takes,
forecasts, maximum position and unrelated lifecycle paths stay unchanged. Quantity
is computed from remaining orders and actual private-fill inventory, never tape time.

Tests: long/short closing-size symmetry, pending cancel reservation, replacing an
oversized live quote, keeping a valid partially filled closing order, strong-signal
opening parity and constructor loading. The disabled flag defaults to false.

## 3. Results

Not run. Decision pending. This is the final planned mechanism in this targeted session.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:40 | LufyCZ / gpt-6.1-sol / high | Register one closing-quantity mechanism and two-run budget | Not run |
