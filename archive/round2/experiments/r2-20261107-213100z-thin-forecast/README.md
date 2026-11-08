# r2-20261107-213100z-thin-forecast — Forecast-conditioned thin-book withdrawal

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-213100z-thin-forecast / 2 |
| Member / model / reasoning effort | Dominik Huml / gpt-6.1-sol / high |
| Parent | [Economic thin-book ablation](../r2-20261107-212100z-thin-book-pnl/README.md) |
| Branch | `experiments/r2-20261107-213100z-thin-forecast` |
| Decision | pending |

## 1. Hypothesis

Withdraw a passive quote only when its market side has thin depth and the current HB25 forecast is unfavorable to that quote. This should retain useful liquidity provision during a thin book when the forecast favors the quote, while avoiding adverse fills. The parent unconditional D5≤50 withdrawal improved total PnL by 7294 but lost 116 and 774 in F2/F3. These observed losses motivate the coupling; they are explored development evidence.

Use three depth thresholds {50,100,250} lots and three signed forecast cutoffs {-0.25,0,0.25} ticks, all fixed before these trading results. Bid withdrawal requires `depth5_bid ≤ D` and `pred ≤ cutoff`; ask withdrawal requires `depth5_ask ≤ D` and `-pred ≤ cutoff`. Preserve baseline IOC/unwind logic, risk settings, online calibration and fold-specific HB25 fitting. No new fitted model or label is introduced.

Round 2 train only, dataset `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, `[67,3600000000)` µs. All new backtests go through the authorized HTTP runner, whose documented endpoints were read and verified. It executes `experiment.py run --config`, five expanding folds, initial fraction 0.375. No validation/test/full-tape run or organizer submission.

Budget: nine coupled variants, one uncoupled parity control, and at most two random-action controls for a qualified provisional winner. Reuse the parent's freshly measured literal incumbent baseline, total 97133, source SHA-256 `1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c`. Reuse is conditional on the uncoupled new extension exactly reproducing the parent's D5≤50 result of 104427, on all fold metrics and identical engine configuration. Otherwise rerun the baseline before comparing. No accepted or uncertain job is resubmitted.

Success: ≥3% and ≥2000 total PnL above the literal incumbent, ≥3/5 paired fold wins, penalty ≤baseline+2000. At least one adjacent depth threshold with the same cutoff must retain ≥50% of the gain. The selected setting must beat two random-action controls using the selected forecast cutoff and the parent's per-side depth duty rates. Those controls approximate participation and do not match exact state-dependent duration. Highest aggregate PnL among qualified settings wins; within 1%, prefer the stricter forecast cutoff and lower depth threshold. All tested settings remain discoverable.

## 2. Mechanism and verification

Extend the parent's standalone source with a default-disabled forecast condition in `_thin_book`. Use `self.pred`, populated from the current causal public callback before passive execution. A `None` cutoff must reproduce the parent. Local checks cover quote emission on both signs, forecast cutoff equality, default-disabled parity, and the existing durable upload-reservation behavior. Real economic comparison requires all five native folds and exact uncoupled parity. The existing `feature-verification` and `verify-resilience` methods continue to apply.

## 3. Results

Not run at registration. This experiment is a new hypothesis after the parent's failed consistency criterion; it does not change the earlier outcomes.

| Attempt | Member / model / effort | Result |
| --- | --- | --- |
| Registration | Dominik Huml / gpt-6.1-sol / high | Nine coupled variants and control requirements fixed before their measurements. |

### Subsequent explicit full-tape directive before measurement

The user explicitly authorizes reporting and measurement of one continuous replay over the entire current public R2 CSV for every candidate. This is an access exception; it does not alter train-only expanding-WF selection or authorize submission. Full tape is explored development data, not an independent holdout. Reports must include both the continuous full-tape PnL and individual reset-fold PnLs plus their aggregate, with source/data hashes and boundaries. Missing continuous results are pending with a reason.

Current blocker: the verified remote service source and live /health support only expanding-walk-forward-v1, with no documented continuous replay mode. All new computation remains remote. Full-tape fields will be pending until a supported mode is available. The parent's historical literal-source baseline full PnL 232308.75 is labeled historical, not a new matched remote result. Full CSV span is first event 67 µs through last event 5999996014 µs inclusive; do not drop the last CSV row using the manifest's truncated last_us.
