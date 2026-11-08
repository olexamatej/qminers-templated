# r3-20261108-014200z-spread-position-lock — freeze C003's position while the spread is blown out

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T014332125015Z-32466b653c0e](../runs/20261108T014332125015Z-32466b653c0e/outcome.json) | r3-20261108-014200z-spread-position-lock-w5 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 191439 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38287.8 | 5105.04 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 13642.0; F2: 41780.0; F3: 71505.0; F4: 28655.0; F5: 35857.0 |
| [20261108T014332125234Z-bebd77ffce1e](../runs/20261108T014332125234Z-bebd77ffce1e/outcome.json) | r3-20261108-014200z-spread-position-lock-off | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T014332127973Z-5f90298b7c1b](../runs/20261108T014332127973Z-5f90298b7c1b/outcome.json) | r3-20261108-014200z-spread-position-lock-baseline | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T014332140983Z-b6ddad6ac550](../runs/20261108T014332140983Z-b6ddad6ac550/outcome.json) | r3-20261108-014200z-spread-position-lock-w5late | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 214095 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42819 | 5709.2 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26677.0; F2: 40477.0; F3: 71715.0; F4: 28506.0; F5: 46720.0 |
| [20261108T014332141483Z-6e50d1fcb063](../runs/20261108T014332141483Z-6e50d1fcb063/outcome.json) | r3-20261108-014200z-spread-position-lock-w4 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 193411 | 9665 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 38682.2 | 5157.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16198.0; F2: 41822.0; F3: 71387.0; F4: 28655.0; F5: 35349.0 |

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

Runs: 2026-11-08 ~01:43Z, native engine, five in parallel, exit 0, same plan `4027adf6…`.

| Candidate | Run | Net PnL | Δ vs baseline | Paired fold Δ | Penalty | Sampled DD | Screen |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- |
| `-baseline` | [`…5f90298b7c1b`](../runs/20261108T014332127973Z-5f90298b7c1b/outcome.json) | 217012 | — | — | 350 | 9624 | equals the original C003 run |
| `-off` | [`…bebd77ffce1e`](../runs/20261108T014332125234Z-bebd77ffce1e/outcome.json) | 217012 | 0 | 0 / 0 / 0 / 0 / 0 | 350 | 9624 | parity ✓ |
| `-w5` | [`…32466b653c0e`](../runs/20261108T014332125015Z-32466b653c0e/outcome.json) | 191439 | −25573 (−11.8%) | −13368 / +433 / −400 / −700 / −11538 | 350 | 9624 | **fail** |
| `-w4` | [`…6e50d1fcb063`](../runs/20261108T014332141483Z-6e50d1fcb063/outcome.json) | 193411 | −23601 (−10.9%) | −10812 / +475 / −518 / −700 / −12046 | 350 | 9665 | **fail** |
| `-w5late` (placebo) | [`…b6ddad6ac550`](../runs/20261108T014332140983Z-b6ddad6ac550/outcome.json) | 214095 | −2917 (−1.3%) | −333 / −870 / −190 / −849 / −675 | 350 | 9624 | — |

### What the measurement shows

- **The lock only acts in a handful of seconds, and there it loses.**
  - In `-w5`, fold 1 lost 12.8k at 1360 s (+73 ticks), and fold 5 lost 10.2k at 3191 s (+52 ticks).
  - It did not rescue the 2617 s crash (fold 3, −400).
  - Fold windows were replayed with full logs (exact runner parity); evidence in
    [`lock_positions.txt`](../../research/r3_bait_orders_20261108/results/lock_positions.txt).
- **Why: the position is already scrambled before the spread blows out.**
  - In all three jumps, C003 was on the right side at −5 s but had flipped to the wrong side by −3 to −2 s.
  - The spread reached ≥ 4 only at −2.7 to −2.2 s and ≥ 5 at −2.0 to −1.4 s.
  - Part of the early flip comes from C003's own forecast IOC takes, which the lock does not touch (1356.2 s: a 200-lot
    sell take).
  - The lock therefore froze the wrong position. It also blocked the last-moment passive re-flips that, by chance, put
    C003 back on the right side at 1360 s and 3190 s.
- The "8/10 right at −5 s" observation was real, but the spread blow-out is not an early enough trigger to preserve
  that position. The placebo loses only 1.3%, so the damage comes from the lock's timing, not from trading less.

### Decision

`archive`. Both lock variants fail the screen and lose to the placebo, so the "concrete" condition is not met.

- Nothing goes into [FUTURE_STRATEGIES](../FUTURE_STRATEGIES.md).
- Reusable: the flag-guarded `_lock` interval logic with its delay placebo.
- Do not retry with other spread thresholds or hold times; the trigger arrives after the damage.
- A useful follow-up would need a precursor that fires ≥ 3 s before the jump. It should also cover the forecast takes
  that start the flip.

### Progress

| UTC / run / commit | Member / model / effort | What was tried | Result / lesson |
| --- | --- | --- | --- |
| 2026-11-08T01:43Z / 216ae1c6 | LufyCZ / claude-opus-5-5 / xhigh | registered (commit 01:43:24Z), four variants fixed | not run |
| 2026-11-08T01:43:32Z / five runs above | LufyCZ / claude-opus-5-5 / xhigh | baseline, off, w5, w4, w5late on 5-fold expanding WF | parity exact; w5 −25.6k, w4 −23.6k, placebo −2.9k; archive |
| 2026-11-08T02:00Z | LufyCZ / claude-opus-5-5 / xhigh | fold replays with full logs around 1360/2617/3190 s | position flipped wrong 2–3 s before the jump, before spread ≥ 4/5; lock froze it and blocked lucky re-flips |
