# r3-20261108-014200z-spread-position-lock — freeze C003's position while the spread is blown out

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
| ID / round | r3-20261108-014200z-spread-position-lock / 3 |
| Team member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / `xhigh` (runner attribution line) |
| Branch | none: main checkout, as in [vacated-level guard](../r3-20261108-012200z-vacated-level-guard/README.md). Other sessions are active there; only this experiment's paths are committed. |
| Created | 2026-11-08T01:42Z, before any measurement of this code |
| Parent | C003 [`strategies/hybrid_mm_r3_regime_fv.py`](../../strategies/hybrid_mm_r3_regime_fv.py), SHA-256 `2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec` |
| Baseline | C003 run [`20261108T010012657393Z-b7a8413552ad`](../runs/20261108T010012657393Z-b7a8413552ad/outcome.json): 217012, penalty 350, sampled drawdown 9624. Rerun here as `-baseline`. |
| Code | [strategy.py](strategy.py): C003 plus `LOCK_ON` / `LOCK_W` / `LOCK_HOLD_US` / `LOCK_DELAY_US` constructor arguments; `LOCK_ON=0` is C003. |

## Prior observation (why)

Exploratory and post hoc: the per-fold anatomy in
[vacated-level guard §3](../r3-20261108-012200z-vacated-level-guard/README.md#follow-up-why-fold-3-won-and-the-others-did-not-exploratory-post-hoc),
on R3 train only.

- Every ≥ 15-tick jump of the train hour (26) had a market-only spread ≥ 4 within the 3 s before.
- Spread ≥ 5 covers 0.29% of the time, in about 1.9 episodes per minute. 19% of those episodes are followed by such a
  jump within 3 s, and they precede 22/26 jumps.
- C003's position at the jump:
  - with no passive fills in the 3 s before: on the jump side at 15/15 jumps;
  - with ≥ 300 churned passive lots in those 3 s: on the jump side at only 4/10;
  - yet five seconds before those 10 jumps it was on the jump side at 8/10.
- Which variant wins a churned episode is random. The PnL differences between C003 variants come almost entirely
  from these episodes.

## 1. Hypothesis

**If C003 stops quoting the passive side that would cut or flip its inventory while the market spread is blown out
(≥ W ticks, plus 2 s), then it keeps its usually-correct pre-jump position. Net PnL on R3 train expanding walk-forward
rises versus C003, and the same lock fired 10 s late does not do the same.**

| Candidate | Params | Role |
| --- | --- | --- |
| `-baseline` | `baseline.py` (C003 bytes) | matched baseline |
| `-off` | `{}` | parity: must equal C003 exactly |
| `-w5` | `LOCK_ON=1, LOCK_W=5, LOCK_HOLD_US=2000000` | lock on spread ≥ 5 |
| `-w4` | `LOCK_ON=1, LOCK_W=4, LOCK_HOLD_US=2000000` | lock on spread ≥ 4 (more often) |
| `-w5late` | `-w5` + `LOCK_DELAY_US=10000000` | placebo: same lock frequency and duration, 10 s late |

- Pass: ≥ +2% aggregate (≥ 221352), ≥ 3/5 paired fold wins, penalty ≤ 350, sampled drawdown ≤ 9624, and more than
  `-w5late` in aggregate.
- Concrete enough for [FUTURE_STRATEGIES](../FUTURE_STRATEGIES.md): additionally, in a continuous train-only diagnostic
  replay the variant must be on the jump side at more of the 26 train jumps than C003 (23/26).
- **Caveat fixed now:** W and the windows were chosen after inspecting these same train hours. This walk-forward is
  in-sample development evidence only. Validation and test stay closed.
- Fixed fit, standard plan (5 expanding folds, initial fraction 0.375). Four variants, no further search.

## 2. Mechanism — proposed, not yet verified

- On every callback with a two-sided market-only book, a spread ≥ `LOCK_W` opens or extends a lock interval
  `[now + delay, now + delay + LOCK_HOLD_US]`.
- Inside an active interval, if inventory > 0 the passive ask target is dropped; if < 0 the bid target is dropped.
  The unchanged `_side` cancels any resting order on that side.
- The inventory-increasing side stays as C003 decides. At ±100 it is already blocked by C003's own limit.
- Unchanged: forecast IOC takes, unwind, volatile-state momentum orders and the regime gate.
- Expected failure modes:
  - jumps whose pre-churn position was already wrong (3407 s: on the wrong side at −5 s);
  - lost spread capture in wide spreads that do not lead to a jump (81% of spread-≥ 5 episodes);
  - held inventory through an adverse move with no jump.

## 3. Results after running

Not run.

### Progress

| UTC / run / commit | Member / model / effort | What was tried | Result / lesson |
| --- | --- | --- | --- |
| 2026-11-08T01:45Z | LufyCZ / claude-opus-5-5 / xhigh | registered, four variants fixed | not run |
