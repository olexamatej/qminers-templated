# r1-20261107-151839z-short-flow-taker — Conditional short-only 1 s forecast taker

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · kimi · max.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T153402474841Z-f1abc62bdc86](../runs/20261107T153402474841Z-f1abc62bdc86/outcome.json) | r1-20261107-151839z-short-flow-taker-N000 | Padias · kimi · max | 362e8208 / train | Dokončeno | 0 | 0 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 0 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T153428342512Z-e9ab48db47da](../runs/20261107T153428342512Z-e9ab48db47da/outcome.json) | r1-20261107-151839z-short-flow-taker-C001 | Padias · kimi · max | 362e8208 / train | Dokončeno | 4 | 9 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 0.0333334 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T153515801166Z-45b339b8a084](../runs/20261107T153515801166Z-45b339b8a084/outcome.json) | r1-20261107-151839z-short-flow-taker-C002 | Padias · kimi · max | 362e8208 / train | Dokončeno | -172 | 173 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | -1.43334 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T153602962487Z-7221c3723cb0](../runs/20261107T153602962487Z-7221c3723cb0/outcome.json) | r1-20261107-151839z-short-flow-taker-C003 | Padias · kimi · max | 362e8208 / train | Dokončeno | -669 | 669 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | -5.57501 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-151839z-short-flow-taker / Round 1 |
| Member / model / reasoning effort | Padias / `kimi` / `max` |
| Branch | `experiments/r1-20261107-151839z-short-flow-taker` |
| Created / updated | 2026-11-07 15:18 UTC / 2026-11-07 15:39 UTC |
| Parent and sources | [short-bias maker](../r1-20261107-151317z-short-bias/README.md) (rejected persistent short exposure; explicitly proposes conditional shorting); [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) v1 causal forecast coefficients fitted on train `[0,4740)`; [T23 momentum](../r1-20261107-121500z-t23/README.md) and [T24 reversal](../r1-20261107-121500z-t24/README.md) (negative taker evidence). |
| Baseline | [`strategies/no_trade.py`](../../strategies/no_trade.py), [matched N000 run](../runs/20261107T153402474841Z-f1abc62bdc86/outcome.json), measured PnL 0 under identical data/settings. |
| Experimental / promoted code | `strategy.py` on this experiment branch / none |

## 1. Hypothesis

Written before implementation or measurement: **If the existing causal v1 forecast of the mid move over the next 1 s is below −1.0 tick, then selling one lot with an IOC at the bid and buying it back with an IOC after 1 s will earn positive PnL versus no-trade, because the forecasted fall can cover the one-tick round-trip spread when the entry spread is one tick.**

- Prediction target and horizon: reuse, without refitting, hybrid-mm v1's mid-at-`t + 5 ms + 1 s` minus mid-at-`t + 5 ms` linear forecast. This is an execution experiment, not a new model fit or claim of forecast skill.
- Change versus parents: conditional short-only exposure from a flat account, rather than HB1's persistent short inventory or symmetric taker entries. No passive quoting and no new coefficients.
- Primary candidate and sensitivity variants: C001 `entry_threshold=1.0`; C002 `0.8`; C003 `0.6`. All use one lot, `hold_us=1_000_000`, `cooldown_us=1_000_000`, `warmup_us=60_000_000`, `max_spread_ticks=1`, and a one-lot maximum short position. Thresholds were fixed before running; no validation or test tuning.
- Success criterion: C001 train PnL > the identical no-trade baseline, penalty = 0, sampled drawdown ≤ 5 000, at least 10 flat-to-flat position cycles, inventory within [−1,0] throughout, and runtime < 900 s. C002/C003 are disclosed sensitivity checks, not an opportunity to redefine success after seeing results. Failure of C001 rejects the hypothesis; no promotion from sensitivity variants without a new experiment.
- Data and prior access: Round 1 CSV SHA-256 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`. Locked train `[8661,7200000000)` µs only. The forecast's original fit used `[0,4740)` train, so the full-train result is development evidence and partly in-sample for the forecast, not an independent holdout. Historical full-tape access exists in the team; this experiment opens neither validation nor the reserved test and makes no unseen-data claim.
- Protocol: native engine, competition settings (5 ms actions, depth 20, penalty-free ±100, hard ±1000, 10 000/s), flat cold account, book/FIFO reconstructed from the prefix, feature warmup inside the measured train, EOF drain and terminal markout retained. Signal history uses only delivered public snapshots and market trades. Baseline and all three candidates use the same split and runner environment.

## 2. What works and how it works

**Implemented and measured. Technical behavior is verified by the focused lifecycle test and the fill ledgers; economic interpretations remain development-only.**

- Inputs → signal → order: market-only L1/L2 queue quantities, signed aggressive trade flow over 100 ms/1 s/10 s, and 1 s/10 s/60 s mid changes feed the unchanged v1 linear coefficients from hybrid-mm. A sufficiently negative prediction sends a one-lot sell IOC at the best market bid. Long entries are forbidden.
- Exit and risk: after the first actual short fill, one second must elapse before a buy IOC covers the exact residual short at the best market ask. One pending intention blocks all other sends; partial fills and rejections remain reserved until their terminal event. A flat account waits one second before another entry. There is no averaging down and no long position.
- Causality: coefficients are literals from the earlier train-only fit, with no online training. Public features are updated before making the current callback's decision; future tape and private account mutations are not inputs. Private callbacks perform accounting/timing only and never send orders.
- Execution details: market-owned orders determine executable touches and feature quantities; my orders are excluded. Missing/crossed sides suppress actions. IOC residuals cancel. Rejected or unfilled entries release risk only after confirmation.
- Reusable components: hybrid-mm v1 feature/forecast formulas and T24's one-intention order-accounting pattern. The strategy remains one standalone file with a no-argument constructor plus explicit runner parameter defaults.
- Expected failure modes: two spread crossings and 5 ms latency may exceed the predicted move; weak forecasts may select adverse rather than continuing moves; sparse extreme signals may produce too few cycles; reuse of a train-fitted forecast limits generalization.

## 3. Results after running

All four predefined train runs completed with exit code 0 on the native engine. The primary threshold passed the written train criterion, but its total gain was only 4 ticks and the two lower-threshold sensitivities lost money. No validation, test, promotion, or submission was run.

### Reproduction and evidence

- Data: locked [Round 1 manifest](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), CSV SHA-256 `362e8208…1735940`, train `[8661,7200000000)` µs, 2 646 627 measured events, actual end 7 199 997 241 µs.
- Hypothesis: [revision 1](../hypotheses/r1-20261107-151839z-short-flow-taker/r1.json), registered before candidates and results.
- Strategy: implementation commit `6fc1ba6`, candidate-freeze commit `866bbf1`; source SHA-256 `ea33784c86315d2dcb222653248627a9559692bbd5f519434c02b08d49f69557`. Each run's `request.json` and `source/` capture the actual artifact.
- Environment/settings: CPython 3.13.9, `simulator._engine_native`, account `flat-cold-start-market-history-eof-drain-v1`, 5 ms action latency, public depth 20, ±100 penalty-free inventory, hard ±1000 and 10 000/s. All comparisons used the same runner and lockfiles.
- Technical check: the focused public/private lifecycle test passed before measurement. Independent reads of all three fill ledgers found minimum inventory −1, maximum 0 and terminal inventory 0.

| Run / role | Config | Threshold | PnL (Δ baseline) | DD sampled | Penalty | Closed cycles | Fills IDs / lots | Final I | Runtime s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [20261107T153402474841Z-f1abc62bdc86](../runs/20261107T153402474841Z-f1abc62bdc86/outcome.json) / baseline | [N000](../configs/r1-20261107-151839z-short-flow-taker-N000.json) | — | 0 (0) | 0 | 0 | 0 | 0 / 0 | 0 | 25.596 |
| [20261107T153428342512Z-e9ab48db47da](../runs/20261107T153428342512Z-e9ab48db47da/outcome.json) / primary | [C001](../configs/r1-20261107-151839z-short-flow-taker-C001.json) | 1.0 | **4 (+4)** | 9 | 0 | 187 | 374 / 374 | 0 | 47.153 |
| [20261107T153515801166Z-45b339b8a084](../runs/20261107T153515801166Z-45b339b8a084/outcome.json) / sensitivity | [C002](../configs/r1-20261107-151839z-short-flow-taker-C002.json) | 0.8 | −172 (−172) | 173 | 0 | 723 | 1 446 / 1 446 | 0 | 46.862 |
| [20261107T153602962487Z-7221c3723cb0](../runs/20261107T153602962487Z-7221c3723cb0/outcome.json) / sensitivity | [C003](../configs/r1-20261107-151839z-short-flow-taker-C003.json) | 0.6 | −669 (−669) | 669 | 0 | 1 573 | 3 146 / 3 146 | 0 | 45.818 |

`experiment.py compare` accepted all three candidates against N000, confirming compatible dataset, split, environment, engine, account mode, execution settings and measured event range. Full source hashes, parameters, output hashes and original small results are in the linked run directories; interpretations were appended as runner notes.

### Conclusion and decision

- **Observed:** C001 met every predeclared numeric requirement: PnL +4 > 0, penalty 0, sampled drawdown 9 ≤ 5 000, 187 ≥ 10 closed cycles, inventory within [−1,0], and runtime 47.15 < 900 s. The narrow train hypothesis is therefore **supported**, not refuted.
- **Sensitivity:** C001 earned only 0.021 ticks per closed cycle. C002 and C003 were negative, so weakening the forecast gate added losing trades rather than revealing a broad shorting edge. This is consistent with round-trip spread and latency consuming weaker predictions; that mechanism is an explanation, not something these runs independently identify.
- **Limits:** C001's `pnl_se=14.83` exceeds its gain and is not a significance test. The full train includes the original forecast fit interval, and no fresh validation or test was opened. One public train result does not demonstrate transfer to private data.
- **Decision: `archive`, no promotion.** Although the primary criterion passed, the effect is too small and insufficiently validated to add to `strategies/` or claim a demonstrated robust contribution. Preserve the standalone implementation and evidence for a possible future team-authorized validation decision or new-data experiment.
- **Next question:** does the exact frozen C001 retain its positive sign on genuinely new data, without lowering the threshold? Any such evaluation is a separate explicit held-out-data/team-budget decision. No submission was made.

### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / error / lesson |
| --- | --- | --- | --- |
| 2026-11-07 15:18 UTC / registration / `2a11592` | Padias / `kimi` / `max` | Registered conditional short-only forecast-taker hypothesis and three fixed train configurations | Hypothesis frozen before implementation/results. |
| 2026-11-07 15:31 UTC / implementation / `6fc1ba6` | same | Implemented short-only execution and one focused lifecycle test | Test passed; native backend verified; no market result yet. |
| 2026-11-07 15:33 UTC / candidate freeze / `866bbf1` | same | Froze N000 and C001–C003 | Same source hash and settings; only threshold varied across C001–C003. |
| 2026-11-07 15:34–15:36 UTC / runner | same | Ran no-trade and all three short-flow configurations on train | Baseline 0; C001 +4; C002 −172; C003 −669; all completed, penalty 0. |
| 2026-11-07 15:39 UTC / evaluation | same | Compared all runs, checked fill-ledger bounds, recorded interpretation | Primary criterion supported narrowly; archived without promotion for lack of robust/out-of-sample evidence. |
