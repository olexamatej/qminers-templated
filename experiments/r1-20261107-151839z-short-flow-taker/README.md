# r1-20261107-151839z-short-flow-taker — Conditional short-only 1 s forecast taker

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
| ID / round | r1-20261107-151839z-short-flow-taker / Round 1 |
| Member / model / reasoning effort | Padias / `kimi` / `max` |
| Branch | `experiments/r1-20261107-151839z-short-flow-taker` |
| Created / updated | 2026-11-07 15:18 UTC |
| Parent and sources | [short-bias maker](../r1-20261107-151317z-short-bias/README.md) (rejected persistent short exposure; explicitly proposes conditional shorting); [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) v1 causal forecast coefficients fitted on train `[0,4740)`; [T23 momentum](../r1-20261107-121500z-t23/README.md) and [T24 reversal](../r1-20261107-121500z-t24/README.md) (negative taker evidence). |
| Baseline | [`strategies/no_trade.py`](../../strategies/no_trade.py), measured in a new runner record under identical data/settings; expected PnL 0. |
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

**Proposed, not yet verified.**

- Inputs → signal → order: market-only L1/L2 queue quantities, signed aggressive trade flow over 100 ms/1 s/10 s, and 1 s/10 s/60 s mid changes feed the unchanged v1 linear coefficients from hybrid-mm. A sufficiently negative prediction sends a one-lot sell IOC at the best market bid. Long entries are forbidden.
- Exit and risk: after the first actual short fill, one second must elapse before a buy IOC covers the exact residual short at the best market ask. One pending intention blocks all other sends; partial fills and rejections remain reserved until their terminal event. A flat account waits one second before another entry. There is no averaging down and no long position.
- Causality: coefficients are literals from the earlier train-only fit, with no online training. Public features are updated before making the current callback's decision; future tape and private account mutations are not inputs. Private callbacks perform accounting/timing only and never send orders.
- Execution details: market-owned orders determine executable touches and feature quantities; my orders are excluded. Missing/crossed sides suppress actions. IOC residuals cancel. Rejected or unfilled entries release risk only after confirmation.
- Reusable components: hybrid-mm v1 feature/forecast formulas and T24's one-intention order-accounting pattern. The strategy remains one standalone file with a no-argument constructor plus explicit runner parameter defaults.
- Expected failure modes: two spread crossings and 5 ms latency may exceed the predicted move; weak forecasts may select adverse rather than continuing moves; sparse extreme signals may produce too few cycles; reuse of a train-fitted forecast limits generalization.

## 3. Results after running

**Not run.** No candidate, baseline, validation, test, promotion, or submission result exists yet.

### Reproduction and evidence

The locked [dataset manifest](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), hypothesis revision, candidate configurations, frozen source snapshots, and shared runner records will be linked here after execution. Runner records remain under `experiments/runs/<run-id>/`; no second run archive will be created.

| Run / role | Candidate | Parameters | Data / split | Result |
| --- | --- | --- | --- | --- |
| pending / baseline | no-trade candidate | `{}` | Round 1 `362e8208…` / train | not run |
| pending / primary | C001 | `entry_threshold=1.0` | identical | not run |
| pending / sensitivity | C002 | `entry_threshold=0.8` | identical | not run |
| pending / sensitivity | C003 | `entry_threshold=0.6` | identical | not run |

### Conclusion and decision

`pending`, because no measurement has run. Promotion requires the predeclared C001 criterion and appropriate out-of-sample evidence; this train-only experiment cannot establish private-round robustness.

### Interim attempts

| UTC / run / commit | Member / model / effort | What we tried | Result / error / lesson |
| --- | --- | --- | --- |
| 2026-11-07 15:18 UTC / registration | Padias / `kimi` / `max` | Registered conditional short-only forecast-taker hypothesis and three fixed train configurations | not run |
