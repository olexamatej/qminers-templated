# r3-20261108-012200z-vacated-level-guard — vacated-level guard on C003

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T012400900108Z-9fa33d1e01bb](../runs/20261108T012400900108Z-9fa33d1e01bb/outcome.json) | r3-20261108-012200z-vacated-level-guard-baseline | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T012400914157Z-57ed6da559be](../runs/20261108T012400914157Z-57ed6da559be/outcome.json) | r3-20261108-012200z-vacated-level-guard-off | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T012400982353Z-d1c266f753c1](../runs/20261108T012400982353Z-d1c266f753c1/outcome.json) | r3-20261108-012200z-vacated-level-guard-h250 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 211561 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42312.2 | 5641.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26565.0; F2: 41347.0; F3: 71823.0; F4: 29355.0; F5: 42471.0 |
| [20261108T012401000202Z-2ba20cdf4850](../runs/20261108T012401000202Z-2ba20cdf4850/outcome.json) | r3-20261108-012200z-vacated-level-guard-h50 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 216716 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43343.2 | 5779.1 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47099.0 |
| [20261108T012401110851Z-a078595b36de](../runs/20261108T012401110851Z-a078595b36de/outcome.json) | r3-20261108-012200z-vacated-level-guard-noimp | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 228769 | 4638 | 300 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 45753.8 | 6100.51 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 17555.0; F2: 39698.0; F3: 89711.0; F4: 28899.0; F5: 52906.0 |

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

Runs: 2026-11-08 ~01:24Z, native engine, all five in parallel, exit 0. They use the same plan `4027adf6…` as the
original C003 run.

| Candidate | Run | Net PnL | Δ vs baseline | Paired fold Δ | Penalty | Sampled DD | Screen |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- |
| `-baseline` | [`…9fa33d1e01bb`](../runs/20261108T012400900108Z-9fa33d1e01bb/outcome.json) | 217012 | — | — | 350 | 9624 | equals the original C003 run |
| `-off` | [`…57ed6da559be`](../runs/20261108T012400914157Z-57ed6da559be/outcome.json) | 217012 | 0 | 0 / 0 / 0 / 0 / 0 | 350 | 9624 | parity ✓ |
| `-h50` | [`…2ba20cdf4850`](../runs/20261108T012401000202Z-2ba20cdf4850/outcome.json) | 216716 | −296 (−0.1%) | 0 / 0 / 0 / 0 / −296 | 350 | 9624 | **fail** |
| `-h250` | [`…d1c266f753c1`](../runs/20261108T012400982353Z-d1c266f753c1/outcome.json) | 211561 | −5451 (−2.5%) | −445 / 0 / −82 / 0 / −4924 | 350 | 9624 | **fail** |
| `-noimp` (control) | [`…a078595b36de`](../runs/20261108T012401110851Z-a078595b36de/outcome.json) | 228769 | +11757 (+5.4%) | −9455 / −1649 / +17806 / −456 / +5511 | 300 | 4638 | **fail** (2/5 wins) |

**Diagnostic continuous train replays** (`[0, 3600)` s, one account; not the benchmark). Fills are classified with
[`fills.py`](../../research/r3_bait_orders_20261108/scripts/fills.py); tables are in
[results/](../../research/r3_bait_orders_20261108/results/).

| Replay | PnL | Trap fills, PnL @1 s | Hidden-IOC fills, PnL @1 s | Displaced passive fills, PnL @1 s |
| --- | ---: | ---: | ---: | ---: |
| C003 | 330,085 | −18.4k (648 lots) | +20.0k (5,367 lots) | +45.6k |
| h50 | 329,840 | −18.4k (identical) | +20.0k (identical) | +45.6k |
| noimp | 332,272 | −6.0k | +1.4k | +35.7k |

### What the measurement shows

- **The vacated-level guard is practically inert on C003.**
  - At 50 ms it changed one fold by −296 and none of the trap fills.
  - At 250 ms it only removed profitable quotes.
  - C003's fair/edge rule already rarely re-quotes in front of the market on a level the market just left. With
    spread 2 that would need fair ≥ old level + 0.75.
- **Where C003's trap losses really come from** (`c003_trap_fills.txt`, `c003_trace_958.txt`):
  - fresh quotes one tick inside a wide spread, at prices the market never held;
  - overrun within the 5 ms cancel latency at jump onsets.
  - Example, 958.95 s: a 200-lot ask at 9965 was filled by market buy LIMITs within 3.6 ms; then +44 ticks. A
    memory of vacated levels cannot see either case.
- **Quoting in front of the touch cuts both ways.**
  - Banning it (`-noimp`) removes most trap losses (−18.4k → −6.0k) and almost all hidden-IOC profit (+20.0k → +1.4k).
  - The net effect is decided by single jump seconds (`pnl_diff_noimp_vs_c003.txt`): +18.7k at 2618 s (fold 3),
    −10.1k at 667 s, −10.0k at 1360 s (fold 1), +6.6k at 3408 s (fold 5).
  - The +5.4% aggregate is mostly one jump. Lower drawdown and penalty are observed but not a pre-declared pass.

### Decision

`archive`. Neither guard variant passed the pre-declared screen.

- The control did not pass it either (2/5 wins).
- The "concrete" condition for [FUTURE_STRATEGIES](../FUTURE_STRATEGIES.md) is therefore not met; no rule is added there.
- Reusable: the flag-guarded `_vlg` sliding window of the market-only touch, and the fill classification and trace
  scripts in `research/r3_bait_orders_20261108/scripts/`.
- A new experiment would need a different mechanism, for example sizing in-front quotes small (catch hidden IOCs,
  cap trap size) or a jump-onset predictor. Do not widen this H grid.

### Follow-up: why fold 3 won and the others did not (exploratory, post hoc)

The fold windows were replayed with full logs through
[`fold_replay.py`](../../research/r3_bait_orders_20261108/scripts/fold_replay.py); all ten fold PnLs match the runner
exactly. Tables are in [results/](../../research/r3_bait_orders_20261108/results/).

- **Each fold delta is one or two episodes.** C003 and `-noimp` have identical PnL in all but 4–14 of each fold's 451
  seconds (`fold_diff_noimp_vs_c003.txt`).

  | Fold | Δ | Decisive episode | Rest of fold |
  | --- | ---: | --- | ---: |
  | 1 | −9455 | 1360 s, +73 ticks: −10036 | −299 |
  | 2 | −1649 | 1983–1985 s, −11 ticks: −1691 | +42 |
  | 3 | +17806 | 2618 s, −96 ticks: +18675 | −7 |
  | 4 | −456 | 3043–3046 s, +6 ticks: −701 | −149 |
  | 5 | +5511 | 3408 s, +40 ticks: +6572 | −127 |

- **Every episode has the same anatomy** (`episode_fold*.txt`). Just before the move the market spread widens to 4+
  ticks. C003's quotes, mostly one tick inside, are then hit by hundreds of lots on both sides. Its inventory swings
  between −100 and +100 every few hundred ms. Where it sits when the move lands decides the episode. `-noimp`
  churns less, so it keeps an older position.
- **The winner of each episode is random.**
  - Over all 26 train jumps ≥ 15 ticks (continuous replays, `jumps_c003_vs_noimp.txt`, `jump_stats.txt`), the two
    variants hold different positions at 6.
  - noimp is better at 4 and C003 at 2 (sign test p = 0.69).
  - Without the single 2617 s jump, noimp would be about −10k behind instead of +9k ahead.
  - Fold 3's "success" is the largest jump of the hour landing on noimp's side.
- **What is systematic is the churn itself.**
  - When C003 had no passive fills in the 3 s before a jump, it was positioned with the jump in 15/15 cases.
  - With ≥ 300 passive lots in those 3 s, it was with the jump in only 4/10 (Fisher p = 0.001, post hoc split).
  - Yet 5 s before those 10 jumps, C003 was already with the jump in 8/10 (`prechurn.txt`). The pre-jump churn
    scrambles a position that was usually right.
  - noimp is also scrambled (5/10), because its quotes at the touch churn too.
- **The precursor is visible** (`wide_spread.txt`, market-only book).
  - Spread ≥ 5 occupies 0.29% of train time, in about 1.9 episodes/min. 19% of those episodes are followed by a
    ≥ 15-tick jump within 3 s, and they precede 22 of the 26 jumps.
  - Spread ≥ 4: 1.15% of time, 16% precision, 20/26 jumps.
- **Candidate next hypothesis (not run, needs its own registration):** while the market spread is ≥ 4–5 ticks, do not
  quote the passive side that would cut or flip the current inventory. That keeps the pre-jump position instead of
  letting churn randomize it. A matched placebo would fire the same lock at random times. The thresholds above were
  chosen after seeing this data, so they need a fresh walk-forward measurement.

### Progress

| UTC / run / commit | Member / model / effort | What was tried | Result / lesson |
| --- | --- | --- | --- |
| 2026-11-08T01:22Z | LufyCZ / claude-opus-5-5 / xhigh | registered, four variants fixed | not run |
| 2026-11-08T01:24Z / five runs above | LufyCZ / claude-opus-5-5 / xhigh | baseline, off, h50, h250, noimp on 5-fold expanding WF | parity exact; h50 −296, h250 −5451, noimp +11757 but 2/5 folds; archive |
| 2026-11-08T01:35Z | LufyCZ / claude-opus-5-5 / xhigh | diagnostic train replays + fill classification (C003, h50, noimp) | h50 leaves trap fills unchanged; noimp trades trap losses for lost hidden-IOC profit; net decided by single jumps |
| 2026-11-08T01:55Z | LufyCZ / claude-opus-5-5 / xhigh | per-fold anatomy: fold replays with full logs (exact runner parity), jump positioning over 26 train jumps | fold deltas = 1–2 jump episodes each; winner random (4 vs 2, p 0.69); pre-jump wide-spread churn scrambles C003's usually-correct position (15/15 calm vs 4/10 churned) |
