# r3-20261108-001500z-id-gap-jump — ID-gap jump alarm on joint6

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T001733862482Z-717a3f557c24](../runs/20261108T001733862482Z-717a3f557c24/outcome.json) | id-gap-jump-x1 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261108T001733873448Z-174b4f4da0ae](../runs/20261108T001733873448Z-174b4f4da0ae/outcome.json) | id-gap-jump-x0 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261108T001733878629Z-a2b2ba379732](../runs/20261108T001733878629Z-a2b2ba379732/outcome.json) | id-gap-jump-xd | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261108T001733883242Z-be6633608c49](../runs/20261108T001733883242Z-be6633608c49/outcome.json) | id-gap-jump-c0 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T001733883928Z-2542088cbd8f](../runs/20261108T001733883928Z-2542088cbd8f/outcome.json) | id-gap-jump-d1 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261108T001733886953Z-017e79834865](../runs/20261108T001733886953Z-017e79834865/outcome.json) | id-gap-jump-d2 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261108T001856039618Z-d4f7113c7bdf](../runs/20261108T001856039618Z-d4f7113c7bdf/outcome.json) | id-gap-jump-d2-r2 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 167969 | 6606 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33593.8 | 4479.17 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16524.0; F2: 34750.0; F3: 62082.0; F4: 17870.0; F5: 36743.0 |
| [20261108T001856058305Z-5fa22ac7d017](../runs/20261108T001856058305Z-5fa22ac7d017/outcome.json) | id-gap-jump-d1-r2 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 165500 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33100 | 4413.33 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14479.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T001856060560Z-f1e886abc5a4](../runs/20261108T001856060560Z-f1e886abc5a4/outcome.json) | id-gap-jump-x0-r2 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 165265 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33053 | 4407.07 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17715.0; F5: 36968.0 |
| [20261108T001856068730Z-e5926bdfca26](../runs/20261108T001856068730Z-e5926bdfca26/outcome.json) | id-gap-jump-x1-r2 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | -119965 | 47794.3 | 154932 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -23993 | -3199.07 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 9949.4; F2: -35601.66999999994; F3: -26444.020000000128; F4: -28776.71000000001; F5: -39092.029999999984 |
| [20261108T001856088381Z-e96deab1f55e](../runs/20261108T001856088381Z-e96deab1f55e/outcome.json) | id-gap-jump-c0-r2 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |
| [20261108T001856092828Z-ccaabf22f177](../runs/20261108T001856092828Z-ccaabf22f177/outcome.json) | id-gap-jump-xd-r2 | LufyCZ · claude-opus-5-5 · xhigh | 1021586b / train | Dokončeno | -120055 | 47794.3 | 154932 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | -24011 | -3201.47 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 9859.4; F2: -35601.66999999994; F3: -26444.020000000128; F4: -28776.71000000001; F5: -39092.029999999984 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r3-20261108-001500z-id-gap-jump / 3 |
| Team member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / `xhigh` (runner attribution line) |
| Branch | none — developed and committed directly on `main` at the user's request |
| Created | 2026-11-08T00:15Z, before any Round 3 PnL measurement of this code |
| Parent | Round 2 final submission [regime_ifj_joint6.py](../r2-20261107-211600z-regime-switch/final/regime_ifj_joint6.py), SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780` |
| Baseline | joint6 R3 train expanding WF run `20261108T001041609363Z-408918c3879a` from [r3 top-three](../r3-20261108-001100z-top-three/README.md): 165590 net PnL, folds 14569 / 33737 / 62276 / 17996 / 37012, penalty 500, drawdown 6598 |
| Code | [strategy.py](strategy.py) — joint6 plus `GAP_ON`/`GP_*`/`GX_*`; `GAP_ON = 0` reproduces the parent |

## Prior observation (why)

On the Round 2 private leaderboard (`data/round2_pnl.json`, 25 s curves) the winner Delfini made 1.875M against a peer
median of 1.02M. One 25 s bucket ending at 2925 s holds 148k of its excess (peers +9k), its top 10 buckets 47%, and it
had 4 negative buckets of 480 (us: 20). Its move in that bucket was ~14x the median peer move, consistent with roughly
1000 lots instead of 100. Inference only; no competitor code or fills are available.

Market-only diagnostics on the exposed R2 public tape `88ff641e…` (no strategy PnL):

- Once a jump is visible on the touch (>= 5 ticks), stale liquidity is gone in 16/18 jumps >= 15 ticks; value requires
  being in position ~40-300 ms earlier.
- The breach penalty is flat: 10000/s whenever |inventory| > 100 (`simulator.py` `_accrue_breach_penalty`), so an
  over-band position costs the same at 101 or 950 lots.
- Market inserts placed >= 20 ticks behind their own side's best are invisible in the 20-tick snapshot. R2: 29 in
  100 min; R3 train `[0,3600)` s: 29 in 60 min. **All 58 were followed within 150 ms by a >= 15-tick mid move.**
  Market order ids are consecutive, so such inserts show up as ids never seen in a snapshot or as a trade taker.
- Non-matching market IOCs consume ids invisibly too: 20.9/min (R2), 32.3/min (R3 train). The id-gap alarm therefore
  has ~1.5% precision for far inserts; >= 3 gap ids within 30 ms raises it to ~25%. It carries no direction.
- Offline edge (entry at touch +5 ms, 0.3 s): IMPJ trigger alone +1.6 / +1.3 ticks per lot (R2 / R3 train); with a gap
  within 50 ms +2.9 / +2.2. Below the ~3.3 ticks/lot penalty of holding 950 lots for 0.3 s, so the over-band variant is
  expected to lose on average unless rare large jumps dominate.

## 1. Hypothesis

**If unexplained order-id gaps mark jump onsets, then pulling passive quotes on them (defensive) and/or sizing a
gap-confirmed IMPJ take beyond the band (offensive) raises joint6 net PnL on Round 3 train walk-forward.** Criterion and
the six fixed variants are in [hypothesis.json](hypothesis.json) and the `*.json` candidates:

| Variant | Change vs joint6 |
| --- | --- |
| c0 | none (parity check) |
| d1 | pull passive quotes 150 ms after >= 2 gap ids within 30 ms |
| d2 | pull passive quotes 100 ms after any gap id |
| x0 | IMPJ within 50 ms of a gap id: no stale-depth limit, 5-tick slip, in-band size (ablation of x1) |
| x1 | x0 plus 800 extra lots, hold 200 ms, no passive quotes while holding |
| xd | x1 + d1 |

Protocol: default five expanding folds inside R3 train, fixed offline weights (no fit). No further parameter search on
these folds. A full-tape R2 replay is reported separately as an exposed, in-sample diagnostic.

## 2. Mechanism — proposed, not yet verified

`_gaps` collects market ids from fresh visible orders and trade takers; when the maximum id advances, ids in between
that were not seen are counted as unexplained. Our own orders use the `u…` namespace and are ignored. The offensive
direction is the IMPJ improver's side (a fresh insert that improves its touch by >= 2 and lands within 1 tick of the
stale opposite touch). Over-band inventory is returned by the parent `_unwind` after `GX_HOLD_US`.

## 3. Results after running

### Round 3 train, expanding walk-forward (registered protocol), 2026-11-08 00:19 UTC

Attribution printed by the runner: `LufyCZ / claude-opus-5-5 / xhigh`. Native engine, identical plan and settings
(5 ms, depth 20, 100/1000, 10000/s). Source `strategy.py` SHA-256 `7781548a9cf1da7ee74df4276aeb7a34c9229c48fca40225b453eb181ec5f383`
(`-r2` candidates). The first batch (`-r1` candidates, source `b7160323…`) ran c0 successfully
(`20261108T001733883242Z-be6633608c49`, 165590) but every `GAP_ON` variant crashed: the runner passes params as
constructor kwargs and the copy lacked a `**params` constructor. Those five failed runs are kept in the store.

| Variant | Run | Net PnL | vs joint6 | Fold wins | Penalty | Max DD | Folds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| c0 | `20261108T001856088381Z-e96deab1f55e` | 165590 | 0 | 0 | 500 | 6598 | 14569 / 33737 / 62276 / 17996 / 37012 |
| d1 | `20261108T001856058305Z-5fa22ac7d017` | 165500 | −90 | 0 | 500 | 6598 | 14479 / 33737 / 62276 / 17996 / 37012 |
| d2 | `20261108T001856039618Z-d4f7113c7bdf` | 167969 | +2379 (+1.4%) | 2 | 350 | 6606 | 16524 / 34750 / 62082 / 17870 / 36743 |
| x0 | `20261108T001856060560Z-f1e886abc5a4` | 165265 | −325 | 0 | 500 | 6598 | 14569 / 33737 / 62276 / 17715 / 36968 |
| x1 | `20261108T001856068730Z-e5926bdfca26` | −119965 | −285555 | 0 | 154932 | 47794 | 9949 / −35602 / −26444 / −28777 / −39092 |
| xd | `20261108T001856092828Z-ccaabf22f177` | −120055 | −285645 | 0 | 154932 | 47794 | 9859 / −35602 / −26444 / −28777 / −39092 |

c0 reproduces the baseline exactly. **No variant passes** the registered criterion (+2% and 4/5 fold wins).

### Exposed Round 2 full public tape (in-sample diagnostic, not evidence)

Direct CLI runs on `88ff641e…` with the constants baked into temporary copies (outside the repo): c0 495302.83
(equals the recorded joint6 full replay), d2 500276.83 (+4974), x1 159179.53 with 238754.47 penalty. Across the large
R2 jumps (PnL from t−2 s to t+3 s): at 5398.8 s (+120 ticks) c0 +7156, x1 −1057 — the over-band take did not capture
the largest jump (its 5-tick slip stops one tick short of the 2091-lot stale level at +6, and earlier false takes
leave it unwinding). At 5569.9 s c0 and x1 lost 10535 to a run-over; d2 made +609 by having pulled its quotes.
Tuning slip or windows to this one jump would be fitting the exposed tape; not done.

### Decision

**Archive.** Verified: the invisible far-insert precursor is real and transfers (29/29 on R3 train), but the
id-gap alarm cannot separate it from missed IOCs (~1.5% precision) and gives no direction. Sizing to the band edge on
it loses heavily (x1: −286k on R3 train WF); the penalty alone was 155k. The defensive any-gap pull (d2) is a small
positive on both tapes (+1.4% WF, +1.0% R2 full), mostly from avoiding run-overs, but fails the fold-consistency bar.
How Delfini sized up profitably remains unexplained; a more precise, directional precursor would be required.
Reusable: `_gaps` / `_gap_count` (unexplained-id counter) and the `GAP_ON` flags in [strategy.py](strategy.py).
The kwargs constructor uses `setattr` and is research-only; a submission must bake constants in.

Follow-up: d2 was frozen as a standalone, submission-shaped file and placebo-tested in
[r3-20261108-005100z-gap-pull](../r3-20261108-005100z-gap-pull/README.md). Parity passed, but a 2 s time-shifted
placebo recovers about half of the gain, and most of it traces to one jump plus path dependence, so "mostly from
avoiding run-overs" above is not established.
