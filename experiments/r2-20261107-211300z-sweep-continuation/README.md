# Sweep-continuation quote withdrawal above the volatility gate

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-211300z-sweep-continuation / 2 |
| Team member / model / reasoning effort | Padi142 / claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-211300z-sweep-continuation` |
| Created | 2026-11-07 21:13 UTC |
| Parent | [Volatility-aware HB5](../r2-20261107-202500z-hb5-vol-extension/README.md) (pull-all 10 s realized-vol gate) |
| Related, not duplicated | [shock recovery](../r2-20261107-210000z-shock-recovery/README.md), [spread gate](../r2-20261107-211000z-spread-vol-gate/README.md), [fill feedback](../r2-20261107-205000z-fill-feedback/README.md) (all symmetric or own-fill based); [channel break](../r2-20261107-205000z-channel-break-short/README.md) and [directional efficiency](../r2-20261107-204000z-directional-efficiency/README.md) (price-path triggers, not trade-size tails) |
| Baseline | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) SHA-256 `1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c`, remeasured on the same runner |

## 1. Hypothesis (written before any PnL measurement)

**If** the volatility-gated maker withdraws (or shifts away) the passive quote on the side a large one-directional aggressive sweep is heading into, for a short hold after the sweep, **then** walk-forward PnL improves over HB5-R2-VOL, **because** large sweeps are informed and continue by more than the half-spread, while the realized-volatility gate rarely fires on them.

Pre-measurement calibration ([calib.py](calibration/calib.py), [calib2.py](calibration/calib2.py)) used only the first fold's fit prefix `[67, 1350) s` with a no-trade observer. This is descriptive and involves no PnL or strategy run. Measurements were taken at callbacks where the 10 s realized volatility was ≤ 1.5, i.e. the gate was off. Signed forward midpoint move in the sweep direction, after a callback with aggressive market quantity Q:

| Q (lots, one callback) | n | E[sign·Δmid] 0.5 s | 2 s | 5 s | P(gate fires within 0.5 s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| ≥300 | 1050 | +0.65 | +0.75 | +0.69 | 0.7 % |
| ≥600 | 414 | +0.87 | +0.95 | +0.90 | 0.2 % |
| ≥1000 | 148 | +1.06 | +1.23 | +1.07 | 0.0 % |

Unconditional ungated E|Δmid| at 0.5 s is 0.47. Median aggressive quantity per trade-carrying callback is 59 lots and p99 is 1140. The continuation is quick, completes mostly within 0.5 s, and does not revert by 5 s. The forward move is measured from the post-trade snapshot, so the trade's own impact is excluded. Whether the HB25 linear forecast (which includes signed flow terms) already prices this tail is **unknown**. The PnL measurement decides it.

- Prediction target: none fitted. This is a fixed, causal, nonlinear tail rule on the current callback's `trades`. The HB25 forecast, `_features` AST and FEATS contract are untouched, and the runner's per-fold OLS refit is unchanged.
- What changes: one overlay, disabled by `SW_Q = 0`. The disabled copy must equal the baseline on every fold.
- Success criterion (same hurdle as the sibling campaigns): aggregate PnL ≥ max(1.05 × baseline, baseline + 1000), ≥3/5 paired fold wins, ≥4/5 positive folds, total penalty ≤ baseline + 500, max fold sampled drawdown ≤ 1.10 × baseline. Select the maximum PnL among passing configurations; within 2 %, prefer pull over shift, then larger Q. The selected file is re-uploaded once to confirm reproducibility. Failure of every configuration refutes the hypothesis for this execution use.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67, 3600000000)` µs only. The whole public tape was already economically explored by earlier experiments. No validation/test/full replay here.
- Protocol: remote HTTP runner ([runner/README.md](../../runner/README.md)), unchanged `expanding-walk-forward-v1`, 5 folds, initial fraction 0.375, extra embargo 0, scored `[1350000041, 3600000000)` in five ~450 s reset accounts, book/FIFO rebuilt from the market prefix, HB25 OLS refit per prefix via `--fit auto`.

## 2. Mechanism (proposed, unverified)

At each public callback, sum the quantities of `trades` with `taker_owner == 'market'`: aggressive buys (`book_side == 'ask'`) minus aggressive sells. With `SW_WIN_US > 0` the net is summed over a trailing window instead of the single callback. If |net| ≥ `SW_Q`, set `sw_dir = sign(net)` and `sw_until = now + SW_HOLD_US`. A newer trigger replaces the direction and extends the hold. While `now < sw_until`:

- `SW_PULL`: no passive quote on the side the sweep heads into (asks after a buy sweep, bids after a sell sweep). Existing quotes there are cancelled through the normal `_side(…, 0, …)` path. The other side is unchanged.
- `SW_SHIFT` (ticks): `fair += SW_SHIFT · sw_dir`, which moves both quotes with the sweep.

The volatility gate, takes, unwind, reservations and limits are unchanged. Our own IOC takes (`taker_owner == 'user'`) are excluded.

Frozen stage-1 grid (54): `SW_Q` {300, 600, 1000} × `SW_WIN_US` {0, 200 ms} × `SW_HOLD_US` {0.25, 1, 3 s} × mode {pull, shift 0.5, shift 1.0}. Controls: the baseline file and the disabled copy. Stage 2 is at most 18 configurations around the stage-1 leader: neighbouring Q/hold, and pull+shift combined. Total ≤ 74, all recorded.

Failure modes: the forecast may already absorb the sweep, which would make the overlay redundant. Pulling the with-flow side can forgo fills that would have reduced inventory. Continuation measured at the midpoint need not equal executable fill markout. One exposed public tape and five folds establish neither significance nor private performance.

## 3. Results

Not run.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:13 / registration | Padi142 / claude-opus-5-5 / high | Prefix-only flow calibration; register hypothesis, grid, criterion | not run |
| 2026-11-07 21:25 / implementation + smoke | Padi142 / claude-opus-5-5 / high | [strategy.py](strategy.py) overlay; local Python-engine parity/smoke on prefix [600, 900) s with fixed R2-fit weights ([parity_smoke.py](calibration/parity_smoke.py)); 56 candidates published by [prepare.py](prepare.py) | Disabled copy equals baseline result exactly. Smoke (not the benchmark): baseline 15070; q600 pull h1s 12808, q600 shift 1 9996, q600 w200ms pull 11847, an early negative sign |
