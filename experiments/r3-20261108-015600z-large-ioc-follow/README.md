# r3-20261108-015600z-large-ioc-follow — react to large executed IOCs on C003

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T015824214795Z-b472bc69dcb8](../runs/20261108T015824214795Z-b472bc69dcb8/outcome.json) | r3-20261108-015600z-large-ioc-follow-p600 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 211476 | 9624 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42295.2 | 5639.36 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25897.0; F2: 39165.0; F3: 71149.0; F4: 30565.0; F5: 44700.0 |
| [20261108T015824228839Z-7890a4a1d0aa](../runs/20261108T015824228839Z-7890a4a1d0aa/outcome.json) | r3-20261108-015600z-large-ioc-follow-f600late | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 145079 | 9876 | 460.47 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 29015.7 | 3868.76 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 1893.53; F2: 30306.0; F3: 58855.0; F4: 17638.0; F5: 36386.0 |
| [20261108T015824240450Z-2809b31fa98f](../runs/20261108T015824240450Z-2809b31fa98f/outcome.json) | r3-20261108-015600z-large-ioc-follow-off | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T015824249696Z-23a345a3d51a](../runs/20261108T015824249696Z-23a345a3d51a/outcome.json) | r3-20261108-015600z-large-ioc-follow-fsw | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 213711 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42742.2 | 5698.96 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26310.0; F2: 39317.0; F3: 71000.0; F4: 30510.0; F5: 46574.0 |
| [20261108T015824250767Z-7de0cc5572bd](../runs/20261108T015824250767Z-7de0cc5572bd/outcome.json) | r3-20261108-015600z-large-ioc-follow-p600late | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 230791 | 3277 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 46158.2 | 6154.43 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25510.0; F2: 39499.0; F3: 89851.0; F4: 28414.0; F5: 47517.0 |
| [20261108T015824252750Z-e50fbbf6cf3e](../runs/20261108T015824252750Z-e50fbbf6cf3e/outcome.json) | r3-20261108-015600z-large-ioc-follow-baseline | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T015824253829Z-e4317393bee7](../runs/20261108T015824253829Z-e4317393bee7/outcome.json) | r3-20261108-015600z-large-ioc-follow-f600p | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 201203 | 9624 | 148.31 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 40240.5 | 5365.41 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 19702.69; F2: 37639.0; F3: 72190.0; F4: 27653.0; F5: 44018.0 |
| [20261108T015824258508Z-22b7f03e2e60](../runs/20261108T015824258508Z-22b7f03e2e60/outcome.json) | r3-20261108-015600z-large-ioc-follow-f600 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 206286 | 9624 | 198.31 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 41257.1 | 5500.95 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 21242.69; F2: 38342.0; F3: 73069.0; F4: 27103.0; F5: 46529.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r3-20261108-015600z-large-ioc-follow / 3 |
| Team member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / `xhigh` (runner attribution line) |
| Branch | none: main checkout, as in the two preceding experiments. Other sessions are active there; only this experiment's paths are committed. |
| Created | 2026-11-08T01:56Z, before any walk-forward measurement of this code. A 2-minute smoke run checked integration only. |
| Parent | C003 [`strategies/hybrid_mm_r3_regime_fv.py`](../../strategies/hybrid_mm_r3_regime_fv.py), SHA-256 `2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec` |
| Baseline | C003 run [`20261108T010012657393Z-b7a8413552ad`](../runs/20261108T010012657393Z-b7a8413552ad/outcome.json): 217012, penalty 350, sampled drawdown 9624. Rerun here as `-baseline`. |
| Code | [strategy.py](strategy.py): C003 plus `FOL_*` (follow-take) and `PUL_*` (pull) constructor arguments; both off is C003. |

## Prior observation (why)

From [research/r3_bait_orders_20261108](../../research/r3_bait_orders_20261108/README.md): R3 train only, offline
plus standalone probes, all exploratory.

- **Large IOCs are the only taker class with a per-trade edge.** It is +0.94 ticks/lot at 1 s, gone by 60 s. The
  hour-end +3.2 is trend carry. Executed lots per `taker_order_id` are visible in `trades`.
- **Following 5 ms later at the opposite touch** (`results/ioc_anatomy_300.txt`):
  - executed ≥ 300: −0.5 at 50–100 ms, break-even at 250 ms, +0.96 at 2 s, +0.09 at 10 s;
  - stronger for sweeps of 3+ levels (+2.1 to +3.0 at 1 s), for ≥ 600 lots (+1.0 to +1.4), and after a ≥ 2-tick
    move the same way (+2.4);
  - the same shape in both train halves.
- **Standalone follow probes** (round trip with IOC exit; `results/probe_follow_windows.txt`):
  - ≥ 600 lots, 100-lot size, 2 s hold: +35.8k;
  - ≥ 300-lot sweeps of 3+ levels, 1 s hold: +29.1k, positive in all six windows; the top-5 seconds contribute 4.4k.
- **C003 at ≥ 600 events** (`results/c003_vs_trigger.txt`):
  - fully against the IOC (−100) in 31% of them; the mid then drifts +2.5 ticks its way over 2 s;
  - already with it in 56%;
  - for sweeps, already with it in 71%.
- **C003's passive fills against the flow** within 1 s after ≥ 600 IOCs: +0.01 / −0.67 / −1.60 ticks/lot at
  1 / 5 / 30 s (`results/c003_overlap.txt`).

## 1. Hypothesis

**If C003 reacts to large executed market IOCs — following them with an IOC that may flip its position up to the band,
and/or pulling for 1 s the passive side that trades against them — then net PnL on R3 train expanding walk-forward
rises versus C003, and the same reactions fired 5 s late do not.**

| Candidate | Params | Role |
| --- | --- | --- |
| `-baseline` | `baseline.py` (C003 bytes) | matched baseline |
| `-off` | `{}` | parity |
| `-f600` | `FOL_ON=1, FOL_X=600` | follow-take on ≥ 600 executed lots |
| `-fsw` | `FOL_ON=1, FOL_X=300, FOL_LV=2` | follow-take on ≥ 300-lot sweeps of 3+ levels |
| `-p600` | `PUL_ON=1, PUL_X=600, PUL_HOLD_US=1000000` | pull the against-flow passive side for 1 s |
| `-f600p` | `-f600` + `-p600` | both |
| `-f600late` | `-f600` + `FOL_DELAY_US=5000000` | follow placebo |
| `-p600late` | `-p600` + `PUL_DELAY_US=5000000` | pull placebo |

- Follow size: `_take` sized to band room, capped at 200 lots. It is skipped below 20 lots of room, has a 200 ms
  cooldown, and is sent as an IOC at the current market-only touch.
- Pass: ≥ +2% (≥ 221352), ≥ 3/5 paired fold wins, penalty ≤ 350, sampled drawdown ≤ 9624, and more than the matching
  placebo.
- Concrete enough for [FUTURE_STRATEGIES](../FUTURE_STRATEGIES.md): additionally, the three largest paired seconds
  explain < 50% of the gain.
- **Caveat fixed now:** the thresholds come from offline analysis of these same train hours, so this is in-sample
  development evidence. Validation and test stay closed. Seven variants, no further search.

## 2. Mechanism — proposed, not yet verified

- `_ioc_sig` runs at the start of each callback. It sums executed lots and the price range per market
  `taker_order_id` over `trades`; `book_side == 'ask'` means an aggressive buy.
- **Follow:** schedules `(now + FOL_DELAY_US, sign)`. Due follows run right after C003's own take block through
  `_take`, which cancels same-side passive quotes and sizes to the band. It sets `last_take_us`, so C003's forecast
  takes pause for their 200 ms cooldown. Exit is left to C003's normal logic.
- **Pull:** opens `[now + PUL_DELAY_US, + PUL_HOLD_US)` on the side against the flow (after a big buy: no asks). The
  target is dropped there and the unchanged `_side` cancels resting orders.
- Expected failure modes:
  - C003 is often already with the IOC at the band (nothing to add);
  - a follow that flips C003 may be flipped back by its forecast within the 2 s edge window;
  - the position is held past 10 s, where the edge turns negative;
  - pulls also give up good fills.

## 3. Results after running

Runs: 2026-11-08T01:58:24Z, native engine, eight in parallel, exit 0, same plan `4027adf6…`.

| Candidate | Run | Net PnL | Δ vs baseline | Paired fold Δ | Penalty | Sampled DD | Screen |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- |
| `-baseline` | [`…e50fbbf6cf3e`](../runs/20261108T015824252750Z-e50fbbf6cf3e/outcome.json) | 217012 | — | — | 350 | 9624 | equals original C003 |
| `-off` | [`…2809b31fa98f`](../runs/20261108T015824240450Z-2809b31fa98f/outcome.json) | 217012 | 0 | 0 / 0 / 0 / 0 / 0 | 350 | 9624 | parity ✓ |
| `-f600` | [`…22b7f03e2e60`](../runs/20261108T015824258508Z-22b7f03e2e60/outcome.json) | 206286 | −10726 (−4.9%) | −5767 / −3005 / +1164 / −2252 / −866 | 198 | 9624 | **fail** |
| `-fsw` | [`…23a345a3d51a`](../runs/20261108T015824249696Z-23a345a3d51a/outcome.json) | 213711 | −3301 (−1.5%) | −700 / −2030 / −905 / +1155 / −821 | 350 | 9624 | **fail** |
| `-p600` | [`…b472bc69dcb8`](../runs/20261108T015824214795Z-b472bc69dcb8/outcome.json) | 211476 | −5536 (−2.6%) | −1113 / −2182 / −756 / +1210 / −2695 | 250 | 9624 | **fail** |
| `-f600p` | [`…e4317393bee7`](../runs/20261108T015824253829Z-e4317393bee7/outcome.json) | 201203 | −15809 (−7.3%) | −7307 / −3708 / +285 / −1702 / −3377 | 148 | 9624 | **fail** |
| `-f600late` (placebo) | [`…7890a4a1d0aa`](../runs/20261108T015824228839Z-7890a4a1d0aa/outcome.json) | 145079 | −71933 (−33%) | −25116 / −11041 / −13050 / −11717 / −11009 | 460 | 9876 | — |
| `-p600late` (placebo) | [`…7de0cc5572bd`](../runs/20261108T015824250767Z-7de0cc5572bd/outcome.json) | 230791 | +13779 | −1500 / −1848 / +17946 / −941 / +122 | 250 | 3277 | — |

### What the measurement shows

Fold concentration is in [`fold_diff_large_ioc.txt`](../../research/r3_bait_orders_20261108/results/fold_diff_large_ioc.txt).
Continuous train diagnostic replays are in
[`follow_trace.txt`, `follow_cost.txt`, `pull_cost.txt`](../../research/r3_bait_orders_20261108/results/).

- **These losses are systematic, not jump luck.** Unlike the earlier C003 variants, `-f600` and `-p600` differ from
  C003 in 39–169 seconds per fold. Outside each fold's three largest seconds, `-f600` loses in 4/5 folds and `-p600`
  in 5/5. The late follow placebo loses about 10k in every fold.
- **The signal is real.** Firing the same follow 5 s late costs −72k, against −11k on time. The follow fills
  themselves earn +0.63 / +0.81 ticks/lot at 1 / 2 s on 133k lots (92% fill rate).
- **Why the follow still loses: C003 already harvests the move.**
  - In the 2 s after a ≥ 600 IOC, C003 moves with the flow by itself: its position, signed by the flow direction,
    goes from −77 to +33 lots in 0.5 s. It trades 179k with-flow lots, mostly through its own forecast takes, at
    +1.25 ticks/lot by 2 s.
  - The follow pays up at +5 ms, earning +0.75/lot by 2 s.
  - Through `_take` it also blocks C003's better-timed takes for 200 ms and cancels C003's cheap same-side passive
    quotes (65k → 26k lots).
  - Extra exposure versus C003 is only +27 to +39 lots for about 1 s. The 2-s-window trading profit falls from 190.4k
    to 170.4k, matching the continuous-replay loss (−21.5k).
- **Why the pull loses:**
  - The against-flow passive fills it removes (61k → 28.5k lots) are profitable at C003's real holding horizon:
    +11.9k by 2 s. C003 recycles the position within 2–5 s, so the 5–30 s markouts measured earlier never become PnL.
  - The pull keeps only +10 to +14 extra lots for about 1 s. The 2-s-window profit falls from 190.4k to 178.0k.
- **The pull placebo's +13.8k is the 2617 s jump again** (fold 3, top-3 seconds +18.6k; the rest negative in every
  fold), like `-noimp` in the vacated-level guard.

### Decision

`archive`. All four reaction variants fail the screen.

- The follow variants do beat their placebo, but that only shows timing matters; it does not make them better than
  C003. Nothing goes into [FUTURE_STRATEGIES](../FUTURE_STRATEGIES.md).
- Reusable: `_ioc_sig` (executed lots per taker id, observable online), `_follow` with its delay placebo, and the
  delayed pull window.
- The large-IOC signal is real and may help a strategy *without* flow-driven takes. Standalone probes made +29k to
  +36k on the train hour. For C003 the information is already priced in by its flow features and forecast takes.

### Progress

| UTC / run / commit | Member / model / effort | What was tried | Result / lesson |
| --- | --- | --- | --- |
| 2026-11-08T01:58:14Z / 80f9eb50 | LufyCZ / claude-opus-5-5 / xhigh | registered (commit before the runs), seven variants fixed | not run |
| 2026-11-08T01:58:24Z / eight runs above | LufyCZ / claude-opus-5-5 / xhigh | five-fold expanding WF of all variants and placebos | parity exact; every reaction variant loses (−3.3k to −15.8k); late follow −72k; late pull +13.8k from one jump |
| 2026-11-08T02:10Z | LufyCZ / claude-opus-5-5 / xhigh | continuous train replays of f600/p600 + fill-composition trace | C003 already captures the move with better-timed takes; follow crowds them out; pulled fills were profitable at C003's 2–5 s holding horizon |
