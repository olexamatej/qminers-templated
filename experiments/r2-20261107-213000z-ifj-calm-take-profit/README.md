# Calm-regime take-profit exits for the insert-fair maker-taker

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
| ID / round | r2-20261107-213000z-ifj-calm-take-profit / 2 |
| Team member / model / reasoning effort | Padi142 / claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-213000z-ifj-calm-take-profit` |
| Created | 2026-11-07 21:30 UTC |
| Parent | LufyCZ's [insert-fair jump MM](../r2-20261107-205200z-insert-fair-jump-mm/README.md), branch `origin/experiments/r2-20261107-205200z-insert-fair-jump-mm` at `12ac1e59`. Its `strategy.py` has SHA-256 `e5e5fe02…058b` and is byte-identical to the Round 2 submission. Runner WF 171682; with `TAKE_SLIP_TH 1.5` it reaches 173027, the best runner result to date |
| Baseline | parent `strategy.py` + `TAKE_SLIP_TH = 1.5` (`ifj-best`), remeasured on the same runner; plain parent as context; disabled-flag copy for parity |
| Related | [sweep continuation](../r2-20261107-211300z-sweep-continuation/README.md) (archived; lesson: measure fill economics before designing an overlay) |

## 1. Hypothesis (written before any PnL measurement of the new mechanism)

**If** each take filled outside the volatility gate is followed by a passive reducing limit order `TP_K` ticks beyond its fill price, alive for `TP_US`, **then** walk-forward PnL beats `ifj-best`, **because** calm-regime forecast edge peaks within seconds and then fades, while volatile-regime moves trend (so gated takes must keep running).

Diagnostics come from a local Python-engine replay of the parent (e5e5fe02) on the five walk-forward scored windows `[1350, 3600) s`, cold start each ([diagnostics/](diagnostics/)). That reproduces the runner's fold PnL exactly: 31793, 51006, 40462, 23242, 25179 = 171682. **These windows are the benchmark's scored windows, so this evidence is not independent of the benchmark.** It is development evidence on train, used to choose the mechanism; the parent coefficients are out-of-sample there (fit on [0, 1350) s).

- PnL decomposition per fold ([decomp.py](diagnostics/decomp.py)): takes pay the spread (instantaneous edge −72k) and earn it back as carry while gated (+95k). Calm-regime carry is negative in all five folds (−18k total). Passive quote edge is +152k.
- Forecast edge vs horizon ([horizon.py](diagnostics/horizon.py)), calm callbacks with |pred| 0.6–0.9: E[sign·Δmid] +0.70 / +1.12 / +1.35 / +0.85 / +0.18 at 0.5 / 5 / 15 / 30 / 60 s.
- Take-profit proxy ([tp.py](diagnostics/tp.py)): a TP is counted as filled once the mid exceeds `px + sign·(k + 0.5)`; otherwise the 30 s hold markout is used.
  - Ungated takes: k 2 / 1 s gives +1.35 per lot and k 3 / 3 s gives +1.35, against +1.05 for holding.
  - Gated takes: every k/W loses, −1.65 to −3.09 against +1.65 for holding. Hence the scope control.
- Caveats: the proxy ignores the parent's own exits and queue position, and it double-counts nothing it cannot see. The simulator decides.

Success criterion (same hurdle as recent campaigns): aggregate ≥ max(1.05 × baseline, baseline + 1000), ≥3/5 paired fold wins, ≥4/5 positive folds, penalty ≤ baseline + 500, max fold sampled drawdown ≤ 1.10 × baseline. Select the maximum PnL among passing configurations; within 2 % prefer larger `TP_K`, then shorter `TP_US`. Repeat the selected upload once.

Protocol: remote runner, unchanged `expanding-walk-forward-v1`, 5 folds, initial fraction 0.375, train `[67, 3600000000)` µs, dataset `88ff641e…f9f4`. The parent has no FEATS contract, so the runner resolves `fixed` with the literal [0, 1350) s coefficients. No validation/test/full-tape run and no submission.

## 2. Mechanism (proposed, unverified)

- After a fill of a `_TAKE` order while `gated` is false (`TP_SCOPE = 0`), or for any take (`TP_SCOPE = 1`, control), send a LIMIT on the opposite side at `fill_price + sign·TP_K` for the filled quantity, kind `_TP`.
- Normal quoting/cancel logic ignores `_TP` orders, but `_side`, `_take` and `_guard` count them as same-side exposure, unchanged from the parent's handling of non-quote kinds.
- A TP is cancelled when its age exceeds `TP_US`, or when it would no longer reduce |inventory|.
- `TP_K = 0` disables the mechanism exactly.

Frozen grid (24): `TP_K` {1, 2, 3} × `TP_US` {0.5, 1, 3, 10 s} × `TP_SCOPE` {0, 1}, plus `ifj-best`, plain parent and disabled parity = 27 uploads. Stage 2 is at most 12 configurations around a stage-1 leader, run only if a configuration beats the baseline.

## 3. Results

Not run.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:30 / registration | Padi142 / claude-opus-5-5 / high | Parent attribution diagnostics on WF windows; register TP hypothesis, grid, criterion | not run |
| 2026-11-07 21:40 / implementation + smoke | Padi142 / claude-opus-5-5 / high | [strategy.py](strategy.py) TP flags on the [parent copy](parent_strategy.py); prefix [600, 900) s smoke ([parity_smoke.py](diagnostics/parity_smoke.py)); 27 candidates by [prepare.py](prepare.py). The baseline upload is named `baseline-vol` for shared tooling and is `ifj-best` | Disabled copy equals parent exactly (15032). Smoke, not the benchmark: k2/1 s 13226, k3/3 s 10052, k2/1 s all-scope 13167, again an early negative sign; suspected re-take churn after TP exits |
