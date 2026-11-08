# r3-20261108-014000z-reducing-improvement — price closing fills, budget opening fills

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T014214795881Z-2280d24274f4](../runs/20261108T014214795881Z-2280d24274f4/outcome.json) | r3-reducing-improve-disabled | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T014218022784Z-9c0d5dd25686](../runs/20261108T014218022784Z-9c0d5dd25686/outcome.json) | r3-reducing-improve-enabled | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 215608 | 3494 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43121.6 | 5749.55 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 24194.0; F2: 40570.0; F3: 80717.0; F4: 29005.0; F5: 41122.0 |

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

**Decision: no policy promotion; preserve the mechanism as an explicit opt-in alternative.** The final fixed-budget screen is complete; no more thresholds were measured.

| UTC | Member / model / effort | Attempt | Outcome |
| --- | --- | --- | --- |
| 2026-11-08 01:40 | LufyCZ / gpt-6.1-sol / high | Register one closing-quantity mechanism and two-run budget | Not run |

### Measured results

| Policy / run | PnL | Delta | Max sampled DD | Penalty | Time at >=100 lots | Maker / taker 1s markout |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C003 / 854800f2c86f | 217012 | 0 | 9624 | 350 | 74.44% | .242 / .875 |
| Disabled / 2280d24274f4 | 217012 | 0 | 9624 | 350 | 74.44% | .242 / .875 |
| Closing-only / 9c0d5dd25686 | 215608 | -1404 (-.65%) | 3494 | 350 | 74.23% | .157 / .871 |
| Never improve / 47d3d0391175 (reused) | 228769 | +11757 (+5.42%) | 4638 | 300 | 74.63% | .164 / .871 |

Closing-only reduces sampled DD **63.69%**, retains **99.35%** aggregate PnL and
changes the targeted minute from **-6229 to +2583**. This is an observed train risk/PnL
tradeoff, not a general improvement. Fold deltas are **-2816 / -777 / +8812 / -350 /
-6273**: only F3 improves, F1 loses 10.43%, F5 loses 13.24%. Maker markout falls .085
ticks/lot, outside the -.03 floor. Both predeclared acceptance booleans are **false**;
no floor was relaxed. Inventory saturation and penalty barely change. The full
price-only control has higher aggregate profit, but worse F1 and higher DD than this
quantity-aware alternative. Do not infer diversification or a new predictive signal.

[summary.json](summary.json) preserves complete run IDs, per-fold figures, mature
markout volumes, hashes and acceptance checks. [comparison.json](comparison.json)
passes the runner's source/plan/environment compatibility checks. Disabled reproduces
C003's complete metrics, every fold PnL hash and both ordered action/private-event
digests. All 20 focused tests across this session pass, including six specific
closing-budget, pending-cancel, partial-fill, strong-signal and loader checks here.

### Integration without changing the incumbent policy

The exact disabled-control source is copied into
`strategies/hybrid_mm_r3_regime_fv.py`; its active registry hash is updated to that
measured artifact. The constructor defaults `CLOSE_ONLY_IMPROVE=False`, so its
no-argument policy is the five-fold parity-tested C003. The opt-in flag retains this
risk alternative for local comparisons; it is **not** selected as the new incumbent.
The original byte-preserved C003 remains in baseline.py and all original runner bundles.
No submission-shaped default-enabled variant was created and no submission occurred.

Example local evaluation of the frozen enabled policy:

```bash
python experiment.py run --config experiments/configs/r3-reducing-improve-enabled.json \
  --fit fixed --folds 5 --initial-train-fraction .375 \
  --model-available-us 1350000000 --observe-execution
```

The default policy's source hash changes because an optional mechanism was added;
its actions and economic outcomes remain exactly as measured. New strategy options
are explicit constructor keywords, not automatic arbitrary class-attribute mutation.
Only train folds were evaluated; repeated development selection, one-second DD sampling,
EOF drain and overlapping markout limits remain. Prior Round 3 exposure is documented
in the briefing; this session did not inspect new validation/test data.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 01:45 | LufyCZ / gpt-6.1-sol / high | Two native five-fold runs, parity and exact artifact integration | DD -63.69%, PnL -.65%, fails breadth/markout criteria; retain optional flag, C003 default |

Final validation: all **39** focused plus native-strategy checks pass with `PYTHONPATH=tests:.`; catalog consistency and authored-file whitespace checks pass. The integrated active source is byte-identical to the frozen disabled-control artifact, with both default-off and explicit opt-in constructor loading verified.
