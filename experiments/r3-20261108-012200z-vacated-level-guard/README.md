# r3-20261108-012200z-vacated-level-guard — vacated-level guard on C003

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
| ID / round | r3-20261108-012200z-vacated-level-guard / 3 |
| Team member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / `xhigh` (runner attribution line) |
| Branch | none: developed in the main checkout, like [id-gap-jump](../r3-20261108-001500z-id-gap-jump/README.md). Other sessions have uncommitted work there, so it was not switched; only this experiment's paths are committed. |
| Created | 2026-11-08T01:22Z, before any measurement of this code |
| Parent | C003 [`strategies/hybrid_mm_r3_regime_fv.py`](../../strategies/hybrid_mm_r3_regime_fv.py), SHA-256 `2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec` ([r2regime-transfer](../r3-20261108-005800z-r2regime-transfer/README.md)) |
| Baseline | C003 R3 train expanding WF run [`20261108T010012657393Z-b7a8413552ad`](../runs/20261108T010012657393Z-b7a8413552ad/outcome.json): 217012, penalty 350, sampled drawdown 9624. Rerun here as `-baseline` (unchanged `baseline.py`). |
| Code | [strategy.py](strategy.py): C003 plus `VLG_ON` / `VLG_H_US` / `VLG_NOIMP` constructor arguments; `VLG_ON=0` is C003. |

## Prior observation (why)

From [research/r3_bait_orders_20261108](../../research/r3_bait_orders_20261108/README.md) (R3 train only, diagnostic):

- 17,430 market LIMIT inserts per hour (290/min) arrive at a price the opposite market touch held ≤ 50 ms earlier.
- In the tape they simply rest. Any quote of ours still in front at that price is filled by them, at −0.95 / −2.44 /
  −1.65 ticks/lot after 5 ms / 1 s / 5 s.
- 90% arrive ≥ 5 ms after the level empties, so a cancel can land in time.
- C003 continuous train replay (diagnostic, not the benchmark):
  - 21 such trap fills, 648 lots, −18.4k at 1 s. Two jump onsets (958.95 s and 3407.45 s) make up most of it.
  - Its quotes one tick in front of the touch also catch hidden non-crossing IOCs: +20.0k at 1 s.
- C003 allows `MAX_IMPROVE = 1`. After the market leaves our level, C003 can keep or re-place a quote one tick in front
  of the new market touch. That price is exactly the level the market just abandoned.
- joint6 (`MAX_IMPROVE = 0`) never quotes in front of the market touch, so this guard would be a no-op there. It is not
  run.

## 1. Hypothesis

**If C003 never holds or places a passive quote strictly in front of the market-only touch at a price that touch held
within the last H ms, then net PnL on R3 train expanding walk-forward rises versus C003. The trap fills it avoids cost
more than the hidden-IOC catches and queue position it gives up.**

- No new predictive model; an execution/risk rule only.
- Success criterion and the four variants are fixed in [hypothesis.json](hypothesis.json):

| Candidate | Params | Role |
| --- | --- | --- |
| `-baseline` | `baseline.py` (C003 bytes) | matched baseline in the same cohort |
| `-off` | `{}` | parity: must equal C003 exactly |
| `-h50` | `VLG_ON=1, VLG_H_US=50000` | guard, 50 ms memory (the window used in the tape analysis) |
| `-h250` | `VLG_ON=1, VLG_H_US=250000` | guard, longer memory |
| `-noimp` | `VLG_ON=1, VLG_NOIMP=1` | control: never quote in front of the market touch at all. Separates "vacated recently" from "do not improve". |

- Pass: ≥ +2% aggregate (≥ 221352), ≥ 3/5 paired fold wins, penalty ≤ 350, sampled drawdown ≤ 9624.
- Concrete enough for [FUTURE_STRATEGIES](../FUTURE_STRATEGIES.md): additionally beat `-noimp` in aggregate, and show a
  lower trap-fill loss than C003 in a continuous train-only diagnostic replay (same classification script).
- Data: R3 `1021586b…`, train `[1095, 3600000000)` µs only. Plan: 5 expanding folds, initial fraction 0.375, fixed fit
  (no fitting). The validation and test segments stay closed. No parameter search beyond these four.

## 2. Mechanism — proposed, not yet verified

- Every callback with a valid two-sided market-only book records, per side, the best market price that stood since the
  previous callback. Bids keep the maximum and asks the minimum, in a monotonic sliding window of `VLG_H_US`.
- After C003 computes its passive targets:
  - a bid target `buy > b1` is capped to `b1` when the window's highest market bid is ≥ `buy`;
  - an ask target `sell < a1` is capped to `a1` when the window's lowest market ask is ≤ `sell`.
- `VLG_NOIMP` caps every in-front target.
- C003's unchanged `_side` keep-range then cancels any resting order at the old in-front price (5 ms latency) and
  quotes at the touch instead.
- Not covered:
  - volatile-state momentum, take and unwind orders;
  - fills inside the 5 ms cancel latency (the 958.95 s case: 200 lots overrun within 3.6 ms);
  - in-front quotes at prices the market never held (fresh improvement into a wide spread).

## 3. Results after running

Not run.

### Progress

| UTC / run / commit | Member / model / effort | What was tried | Result / lesson |
| --- | --- | --- | --- |
| 2026-11-08T01:22Z | LufyCZ / claude-opus-5-5 / xhigh | registered, four variants fixed | not run |
