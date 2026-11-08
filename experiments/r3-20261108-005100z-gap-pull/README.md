# r3-20261108-005100z-gap-pull — joint6 + hidden-insert quote guard (d2), frozen and placebo-tested

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T005241983509Z-4b253b51dcc7](../runs/20261108T005241983509Z-4b253b51dcc7/outcome.json) | gap-pull-gp | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 167969 | 6606 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33593.8 | 4479.17 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16524.0; F2: 34750.0; F3: 62082.0; F4: 17870.0; F5: 36743.0 |
| [20261108T005241999830Z-1c6325f9781f](../runs/20261108T005241999830Z-1c6325f9781f/outcome.json) | gap-pull-hold200 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 167835 | 6678 | 400 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33567 | 4475.6 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16275.0; F2: 34913.0; F3: 62082.0; F4: 17838.0; F5: 36727.0 |
| [20261108T005242004299Z-ed592776cd14](../runs/20261108T005242004299Z-ed592776cd14/outcome.json) | gap-pull-shift2s | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 166666 | 6457 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33333.2 | 4444.43 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15772.0; F2: 34455.0; F3: 62618.0; F4: 17113.0; F5: 36708.0 |
| [20261108T005242037559Z-c7763ef2f600](../runs/20261108T005242037559Z-c7763ef2f600/outcome.json) | gap-pull-hold50 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 167852 | 6606 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33570.4 | 4476.05 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 15991.0; F2: 34894.0; F3: 62276.0; F4: 18012.0; F5: 36679.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r3-20261108-005100z-gap-pull / 3 |
| Team member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / `xhigh` (runner attribution line) |
| Branch | none — developed and committed directly on `main` at the user's request |
| Created | 2026-11-08T00:51Z, before any run of this code |
| Parent | variant d2 of [r3-20261108-001500z-id-gap-jump](../r3-20261108-001500z-id-gap-jump/README.md), run `20261108T001856039618Z-d4f7113c7bdf`; base policy [regime_ifj_joint6.py](../r2-20261107-211600z-regime-switch/final/regime_ifj_joint6.py) `1d9c33c2…` |
| Baseline | joint6 R3 train expanding WF `20261108T001041609363Z-408918c3879a` / parity rerun `20261108T001856088381Z-e96deab1f55e`: 165590 |
| Code | [strategy.py](strategy.py) — standalone, constants only (no runtime overrides); [variants/](variants/) differ by one constant each |

## Why

Background and the tell itself: [FUTURE_STRATEGIES.md](../FUTURE_STRATEGIES.md) rule 1 and
[r3-20261108-001500z-id-gap-jump](../r3-20261108-001500z-id-gap-jump/README.md). In short: market ids are consecutive;
an id never seen in a snapshot or as a trade taker is a missed IOC (common) or an insert ≥ 20 ticks behind its own best
(rare; 58/58 followed by a ≥ 15-tick move within 150 ms on R2 + R3 train). Pulling passive quotes on any such id (d2)
was the only positive variant: +2379 on R3 train WF (2/5 fold wins), +4974 on the exposed R2 full tape.

Attribution of the existing d2 vs joint6 fold curves (1 s samples), done before this registration:

| Source | PnL difference |
| --- | ---: |
| Second ending 1360 s (fold 1): +67-tick jump at 1359.7 s, three hidden inserts at 1359.67–1359.68 s | +2444 |
| Second ending 1985 s (fold 2): −12.5-tick move, no hidden insert nearby | +1202 |
| Everything else (pulls on missed-IOC gaps, lost quoting) | ≈ −1267 |
| Total | +2379 |

So the gain rests on essentially one hidden-insert jump. That is the intended mechanism but thin evidence.

## 1. Hypothesis

**The frozen standalone guard reproduces d2, and its gain comes from pull timing: the same pulls delayed by 2 s do not
reproduce it.** Criteria are fixed in [hypothesis.json](hypothesis.json):

| Candidate | File | Role |
| --- | --- | --- |
| gp | [strategy.py](strategy.py) | frozen guard: `GP_MIN 1`, `GP_WIN_US 30000`, `GP_HOLD_US 100000`; must equal the d2 run exactly |
| shift2s | [variants/shift2s.py](variants/shift2s.py) | placebo: identical alarm pattern, every pull starts 2 s later |
| hold50 | [variants/hold50.py](variants/hold50.py) | sensitivity: 50 ms hold |
| hold200 | [variants/hold200.py](variants/hold200.py) | sensitivity: 200 ms hold |

Protocol: default five expanding folds inside R3 train (`1021586b…`, `[1095, 3600000000)` µs), fixed weights, no fit.
Timing is supported if gp − shift2s ≥ +1000 and shift2s ≤ 165590 + 500. Sensitivity runs are never selected.
No promotion from train alone; validation/test stay closed unless the user explicitly opens a frozen-candidate check.

## 2. Mechanism — proposed

`_gaps` collects market ids from fresh visible orders and `Trade.taker_order_id`; when the maximum id advances, ids in
between that were not seen are unexplained. Our ids (`u…`) are ignored. `_guard_update` sets `gp_until = now + hold`
on every callback with ≥ `GP_MIN` unexplained ids in the trailing `GP_WIN_US`; while `now < gp_until` the passive-quote
section cancels quotes and returns. Takes, IMPJ, the HB25 trigger and unwinds are untouched. The placebo queues each
alarm time and applies the same window at alarm + 2 s. Known limits: the alarm has ~1.5 % precision for real hidden
inserts and no direction; each false alarm costs ~130 ms of quoting.

## 3. Results after running

### R3 train, expanding walk-forward — 2026-11-08 00:53 UTC

Runner attribution `LufyCZ / claude-opus-5-5 / xhigh`; native engine; identical plan/settings to the baseline.

| Candidate | Run | Net PnL | vs joint6 | Fold wins | Penalty | Max DD | Folds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| joint6 | `20261108T001856088381Z-e96deab1f55e` | 165590 | — | — | 500 | 6598 | 14569 / 33737 / 62276 / 17996 / 37012 |
| **gp** | `20261108T005241983509Z-4b253b51dcc7` | **167969** | **+2379** | 2 | 350 | 6606 | 16524 / 34750 / 62082 / 17870 / 36743 |
| shift2s (placebo) | `20261108T005242004299Z-ed592776cd14` | 166666 | +1076 | 3 | 500 | 6457 | 15772 / 34455 / 62618 / 17113 / 36708 |
| hold50 | `20261108T005242037559Z-c7763ef2f600` | 167852 | +2262 | 3 | 350 | 6606 | 15991 / 34894 / 62276 / 18012 / 36679 |
| hold200 | `20261108T005241999830Z-1c6325f9781f` | 167835 | +2245 | 2 | 400 | 6678 | 16275 / 34913 / 62082 / 17838 / 36727 |

- **Parity: passed.** gp reproduces the d2 run exactly, fold by fold.
- **Timing: not supported by the registered rule.** gp − shift2s = +1303 (≥ 1000 ✓), but the placebo itself is
  +1076 over joint6 (limit +500 ✗).
- **Sensitivity:** 50/100/200 ms holds all land at +2.2k to +2.4k.

Per-event decomposition against joint6 (1 s fold curves; "hidden-insert windows" = [−1, +3] s around the other
hidden inserts in the scored folds):

| Candidate | Total | 1360 s jump (+67 ticks, hidden inserts) | 1985 s move (no hidden insert) | Other hidden-insert windows | Rest |
| --- | ---: | ---: | ---: | ---: | ---: |
| gp | +2379 | +2444 | +1224 | 0 | −1289 |
| shift2s | +1076 | +1792 | +1224 | 0 | −1940 |
| hold50 | +2262 | +1792 | +1224 | 0 | −754 |
| hold200 | +2245 | +2444 | +1272 | 0 | −1471 |

Observed: the 1985 s gain is identical for gp, the placebo and hold50, with no hidden insert there, so it is not
produced by a pull at that moment; the placebo also gets 73 % of the 1360 s jump gain. Proposed explanation
**[unverified]**: most of the difference is path dependence (different inventory/queue state when the move arrives)
after the variants diverge, not the alarm. The timing-specific part is about +650 at the 1360 s jump plus +650 less
drag than the placebo. The other hidden-insert jumps in the scored folds contributed nothing to any variant.

### Decision

**Archive; do not promote.** The guard is implemented, frozen and submission-shaped ([strategy.py](strategy.py),
SHA-256 `106a5dd32bdaf366b67cf28173a333bb0e6beb21bafb1118ac6ab9c5e051c04d`; only parent imports, no runtime overrides)
and is a small positive on R3 train WF (+1.4 %) and the exposed R2 full tape (+1.0 %), robust to hold time. But the
gain rests on one jump, fails fold consistency (2/5) and is half reproduced by a placebo, so it is not shown to come
from the alarm. Reusable as an optional component if a future round has more hidden-insert jumps; a frozen-candidate
validation check needs explicit user authorization.


### Celá páska Round 3 (výslovně povolená uživatelem, 2026-11-08)

Na pokyn uživatele („run cela paska for all of these“) byly kandidáty tohoto experimentu (gp, hold50, hold200, shift2s) souvisle přehrány přes celou pásku Round 3 (jeden účet, 2 412 805 eventů, nativní simulátor, `exchange-simulator` execution config) pomocí [tools/replay_full_tape.py](../../tools/replay_full_tape.py) nad zachyceným zdrojem každého běhu (hash ověřen). Validation i test jsou tím prozkoumané, nejsou už nedotčeným holdoutem a výsledek nelze použít jako výběr na nedotčených datech. Padias / claude-sonnet-5-5 / high. Důkazy: [full-tape/](full-tape/), [whole-dataset-results.json](whole-dataset-results.json). Součet foldů a souvislý replay jsou různé účty.

| Kandidát | Celá páska PnL |
| --- | ---: |
| gap-pull-hold50 | 440330.64 |
| gap-pull-shift2s | 433277.64 |
| gap-pull-hold200 | 453614.64 |
| gap-pull-gp | 446384.64 |
