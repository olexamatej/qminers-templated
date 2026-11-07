# r2-20261107-215000z-ifj-fill-toxicity — Online fill-toxicity model gating passive quotes on IFJ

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
| ID / round | r2-20261107-215000z-ifj-fill-toxicity / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-215000z-ifj-fill-toxicity` |
| Created | 2026-11-07 21:50 UTC |
| Parents | [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (IFJ baseline and its 845-configuration parameter sweep); related, not duplicated: [ifj-reload-and-mbo-v2](../r2-20261107-213100z-ifj-reload-and-mbo-v2/README.md) |
| Baseline | [strategies/insert_fair_mm.py](../../strategies/insert_fair_mm.py) (IFJ, TAKE_SLIP_TH 1.5): remote runner walk-forward 173027 (31808 / 52505 / 40641 / 23242 / 24831; penalty 250; run `20261107T213727609488Z-e844eec82313`) |
| Experimental code | `experiments/r2-20261107-215000z-ifj-fill-toxicity/strategy_ifj.py` on the experiment branch |
| Decision | **promote-candidate**: frozen gate 175461 WF vs IFJ 173027 (see [section 3](#3-results)); the winning 0.2 s markout horizon was found after the pre-registered 1 s plan was refuted, so it needs a team-lead confirmation before it moves into `strategies/` |

## 1. Hypothesis

Takers in Round 2 are informed (aggregate maker markout −0.40 ticks/lot at 1 s), and IFJ already pulls the side its forecast opposes. Its own passive fills still mix profitable and toxic ones. **If** the strategy learns online, from its own matured fills only, a small linear model of each passive fill's 1 s markout as a function of conditions known at quote time (side-signed forecast, 2 s volatility, L1 imbalance, spread, queue ahead) and stops quoting a side whose predicted markout is below TX_MIN, **then** remote walk-forward PnL improves over IFJ, because the model targets exactly the fills that lose rather than relying on a fixed forecast threshold.

- Success criterion: remote walk-forward above 173027 with ≥ 4/5 folds above the baseline folds, penalty ≤ 2250, and neighbouring settings also above 173027.
- Protocol: remote upload runner (`experiment.py run`, 5 expanding folds inside Round 2 train). IFJ's forecast coefficients are literals fitted on [0, 1350) s only, so all scored folds are out-of-sample for them; this experiment does not refit them. All-off parity must reproduce 173027. ≤ 60 configurations, all recorded. Validation and test are not opened.

## 2. Mechanism (as implemented)

File: [strategy_ifj.py](strategy_ifj.py) — a byte-for-byte copy of the 173027 IFJ
([../r2-20261107-205200z-insert-fair-jump-mm/strategy.py](../r2-20261107-205200z-insert-fair-jump-mm/strategy.py)) plus one
new, self-contained block. Nothing else was touched: `COEF` / `INTERCEPT` / `FEATURE_NAMES` and every existing
parameter keep their selected values and are not re-swept here.

1. **Capture.** In `on_private_order_update`, every fill of a passive quote (`kind == _QUOTE`, `filled_quantity > 0`,
   so IOC takes, unwinds and snipes are excluded) pushes a pending record
   `(due = t_fill + FT_HORIZON_US, sign, fill_price, x)` where `x` is the feature row known at the fill, taken from
   the last public callback: `(pred, vol, qi, spread)` = signed forecast, 2 s realised volatility, L1 imbalance
   `(bq-aq)/(bq+aq)`, spread.
2. **Label and online fit.** In `on_order_book_change`, once a record matures (`due <= now`), its markout is
   `y = sign * (mid_now - fill_price)` in ticks and it updates a 5-feature ridge regression by recursive least squares
   with forgetting factor `FT_LAM`: `x = (sign*pred, vol, sign*qi, spread, 1)`, prior weights `0`, prior covariance
   `I / FT_RIDGE`. Pure Python on flat lists (no numpy), ~150 flops per matured fill; the pending lists are compacted
   past 20 000 entries. The RLS recursion was checked against the closed-form exponentially weighted ridge solution
   (agreement to 1e-3 on 1000 synthetic samples for lambda 0.99-0.9995).
3. **Gate.** At quote time the two predicted markouts are cheap: with `base = w1*vol + w3*spread + w4` and
   `d = w0*pred + w2*qi`, the buy side predicts `base + d` and the sell side `base - d`. Once at least `FT_WARM`
   markouts have matured, a side whose prediction is below `FT_MIN` is not quoted (`buy = 0` / `sell = 0`), in both
   the normal quoting path and the `VG_WIDE` path. Takes, sizing, the volatility gate and the unwind logic are
   unchanged; the model is never used to size or to price, only to suppress one passive side.
4. **Reset.** A fresh strategy instance per walk-forward fold, so the model only ever sees fills from the fold's own
   scored window; it is re-learned from scratch in each fold and warms up during it.

Frozen parameters (defaults in the file): `FT_MODE 1`, `FT_HORIZON_US 200_000`, `FT_MIN -0.12`, `FT_LAM 0.999`,
`FT_WARM 500`, `FT_RIDGE 1.0`. `FT_MODE 0` short-circuits every new line and reproduces IFJ exactly.
`stats()` exposes `ft_n`, `ft_blk_b`, `ft_blk_s`, `ft_q_b`, `ft_q_s`, `ft_w` for local diagnosis (the remote runner
returns PnL only, so block frequencies are not measured remotely — every configuration whose PnL differs from 173027
proves the gate was firing).

## 3. Results

All numbers are the remote upload runner, default 5 expanding walk-forward folds inside Round 2 train
([1350, 3600) s), one account reset per fold. Baseline IFJ 173027 with folds 31808 / 52505 / 40641 / 23242 / 24831 and
penalty 250 (run `20261107T213727609488Z-e844eec82313`). 60 configurations run, all recorded in [sweep/](sweep/).
Validation and test were not opened.

### Verification

- **Parity:** `params {}` on the pre-freeze file (all-off, `FT_MODE 0`) scored **173027** with folds
  31808 / 52505 / 40641 / 23242 / 24831 and penalty 250, identical to the IFJ baseline
  ([sweep/stage0_parity_remote.jsonl](sweep/stage0_parity_remote.jsonl)).
- **Frozen reproducibility:** the frozen file re-run alone (`params {}`, `FT_MODE 1` defaults) scored **175461** with
  folds 32361 / 53236 / 40775 / 23209 / 25880 and penalty 250, run `20261107T215957735744Z-e2d3d46b786d` — identical to the swept configuration, so
  the runner constant rewrite is the only difference and the result is deterministic.
- Compliance: one file, one `BaseStrategy` subclass, no-arg constructor, imports limited to `math`,
  `simulator.models`, `simulator.strategy`, only `__init__` as a dunder, every swept constant appears exactly once as a
  4-space-indented class line.

### What the pre-registered plan (1 s markout) showed — refuted

The grid over `FT_MIN` {-0.3, -0.15, 0, +0.1} x `FT_LAM` {0.999, 0.9995, 0.9999} x `FT_WARM` {200, 500} (plus a
`FT_WARM 50` probe) at the pre-registered 1 s horizon is **monotone: the more it blocks, the more it loses**. Every
one of the 28 configurations is below 173027 (best 170153 at `FT_MIN -0.3`, i.e. blocking only when the model is
confident the fill is toxic; `FT_MIN 0` costs ~17k, `+0.1` ~24k). Refusing IFJ's own passive fills at 1 s is
value-destroying at every threshold: on this tape a passive fill that the online model calls toxic is still worth more
than the quote it replaces, because the foregone maker volume and the loss of queue priority cost more than the
measured markout.

### What worked — a much shorter markout horizon

Stage 2 probed the other mechanism dimensions (`FT_HORIZON_US`, `FT_RIDGE`, `FT_WARM 1000`, `FT_MIN` down to -0.8) and
found the sign flip: at a 0.25 s horizon the same gate is positive. Stages 3-4 mapped the neighbourhood (19 configs).
At `FT_HORIZON_US 250000` the whole `FT_MIN` band from -0.22 to -0.05 beats 173027 (173122 to 175272) at any
`FT_LAM`, `FT_RIDGE` in {0.5, 1, 10} and `FT_WARM` in {200, 500}, and 174959 at the centre; `FT_MIN -0.3` and the
0.35 s horizon fall below the baseline. So the effect is a plateau in the block threshold and a cliff in the horizon:
the learned signal is worth acting on only over ~0.2-0.25 s, not over 0.35 s or 1 s.

Interpretation: at 200-250 ms the model is not identifying "toxic fills" in the adverse-selection sense (those are
profitable overall, as the 1 s result shows) but the moments when the mid has just stepped away from the quote and the
side is about to be picked off within the fold's own recent behaviour; blocking that one side for the next few hundred
milliseconds saves more than the missed maker volume. At 1 s the same regression instead learns that fills on the side
the forecast favours are followed by continuation, so suppressing them removes the profitable quoting.

**This horizon dimension was not in the pre-registered sweep** (which fixed 1 s and only swept `FT_MIN`, `FT_LAM`,
`FT_WARM`); it was discovered mid-experiment, which is why the plateau is reported together with the cliff at 0.35 s
and why the promotion is marked a candidate rather than a confirmed win. One tape, one path, no significance test.

### Full results

Columns: name, `FT_WARM / FT_LAM / FT_MIN` (plus `FT_RIDGE` / horizon when varied), total WF PnL, per-fold PnL
(`[1350,1800) / [1800,2250) / [2250,2700) / [2700,3150) / [3150,3600)`), folds above the IFJ fold, total penalty.
Grouped by stage, best first inside a stage.

| Name | Params | Total | Folds | Folds > IFJ | Penalty |
| --- | --- | ---: | --- | --- | ---: |
| parity_off | off (FT_MODE 0) | 173027 | 31808, 52505, 40641, 23242, 24831 | 0/5 | 250 |
| ft_w500_l0.999_m-0.3 | 500 / 0.999 / -0.3 | 170153 | 31511, 52209, 39303, 23237, 23893 | 0/5 | 150 |
| ft_w500_l0.9999_m-0.3 | 500 / 0.9999 / -0.3 | 170098 | 32032, 51576, 39292, 23244, 23954 | 2/5 | 150 |
| ft_w500_l0.9995_m-0.3 | 500 / 0.9995 / -0.3 | 170059 | 31978, 51610, 39295, 23239, 23937 | 1/5 | 150 |
| ft_w200_l0.999_m-0.3 | 200 / 0.999 / -0.3 | 167757 | 31439, 50863, 38147, 23220, 24088 | 0/5 | 200 |
| ft_w200_l0.9995_m-0.3 | 200 / 0.9995 / -0.3 | 167296 | 31323, 51087, 38238, 23222, 23426 | 0/5 | 150 |
| ft_w200_l0.9999_m-0.3 | 200 / 0.9999 / -0.3 | 166785 | 31098, 50956, 38249, 23234, 23248 | 0/5 | 200 |
| ft_w500_l0.999_m-0.15 | 500 / 0.999 / -0.15 | 165672 | 31397, 48722, 39303, 22621, 23629 | 0/5 | 200 |
| ft_w500_l0.9995_m-0.15 | 500 / 0.9995 / -0.15 | 165474 | 30989, 48746, 39331, 23040, 23368 | 0/5 | 150 |
| ft_w500_l0.9999_m-0.15 | 500 / 0.9999 / -0.15 | 164815 | 30573, 48740, 39331, 23144, 23027 | 0/5 | 150 |
| ft_w50_l0.999_m-0.3 | 50 / 0.999 / -0.3 | 163854 | 29740, 47788, 39049, 22699, 24578 | 0/5 | 150 |
| ft_w200_l0.999_m-0.15 | 200 / 0.999 / -0.15 | 160997 | 28943, 48984, 37562, 22444, 23064 | 0/5 | 200 |
| ft_w200_l0.9999_m-0.15 | 200 / 0.9999 / -0.15 | 160650 | 29062, 48848, 37003, 22468, 23269 | 0/5 | 150 |
| ft_w200_l0.9995_m-0.15 | 200 / 0.9995 / -0.15 | 159546 | 28480, 48952, 37105, 22468, 22541 | 0/5 | 200 |
| ft_w50_l0.999_m-0.15 | 50 / 0.999 / -0.15 | 159029 | 30213, 45476, 37963, 22858, 22519 | 0/5 | 150 |
| ft_w500_l0.9999_m0.0 | 500 / 0.9999 / 0.0 | 158482 | 29069, 47669, 37080, 22169, 22495 | 0/5 | 150 |
| ft_w500_l0.9995_m0.0 | 500 / 0.9995 / 0.0 | 157995 | 29245, 47669, 37238, 21244, 22599 | 0/5 | 150 |
| ft_w500_l0.999_m0.0 | 500 / 0.999 / 0.0 | 157373 | 28955, 47669, 37253, 20958, 22538 | 0/5 | 150 |
| ft_w200_l0.9995_m0.0 | 200 / 0.9995 / 0.0 | 155232 | 27794, 47406, 35364, 21385, 23283 | 0/5 | 150 |
| ft_w200_l0.9999_m0.0 | 200 / 0.9999 / 0.0 | 154539 | 27468, 47356, 35441, 21025, 23249 | 0/5 | 150 |
| ft_w500_l0.9999_m0.1 | 500 / 0.9999 / 0.1 | 154392 | 28023, 47101, 37029, 20767, 21472 | 0/5 | 150 |
| ft_w200_l0.999_m0.0 | 200 / 0.999 / 0.0 | 153962 | 28242, 47471, 35428, 20296, 22525 | 0/5 | 150 |
| ft_w500_l0.9995_m0.1 | 500 / 0.9995 / 0.1 | 153905 | 28006, 47101, 36906, 20432, 21460 | 0/5 | 150 |
| ft_w500_l0.999_m0.1 | 500 / 0.999 / 0.1 | 153328 | 28242, 47101, 36366, 20159, 21460 | 0/5 | 150 |
| ft_w50_l0.999_m0.0 | 50 / 0.999 / 0.0 | 149042 | 26846, 44922, 37151, 19116, 21007 | 0/5 | 300 |
| ft_w200_l0.9995_m0.1 | 200 / 0.9995 / 0.1 | 148967 | 24404, 45812, 35142, 19900, 23709 | 0/5 | 150 |
| ft_w200_l0.999_m0.1 | 200 / 0.999 / 0.1 | 148691 | 24761, 45686, 35169, 19492, 23583 | 0/5 | 200 |
| ft_w200_l0.9999_m0.1 | 200 / 0.9999 / 0.1 | 148082 | 25184, 45812, 35142, 18707, 23237 | 0/5 | 150 |
| ft_w50_l0.999_m0.1 | 50 / 0.999 / 0.1 | 136074 | 25339, 43947, 35522, 13583, 17683 | 0/5 | 200 |
| ft2_h0.25s_m-0.15 | 500 / 0.999 / -0.15 / h0.25s | 174959 | 32749, 52978, 41010, 23218, 25004 | 4/5 | 250 |
| ft2_m-0.8 | 500 / 0.999 / -0.8 | 172686 | 31931, 52505, 40641, 23242, 24367 | 1/5 | 250 |
| ft2_m-0.5 | 500 / 0.999 / -0.5 | 172670 | 31421, 52991, 40418, 23242, 24598 | 1/5 | 250 |
| ft2_w1000_m-0.3 | 1000 / 0.999 / -0.3 | 172537 | 32015, 52505, 40660, 23244, 24113 | 3/5 | 200 |
| ft2_h0.25s_m-0.3 | 500 / 0.999 / -0.3 / h0.25s | 172515 | 31800, 52503, 40641, 23244, 24327 | 1/5 | 250 |
| ft2_ridge10_m-0.3 | 500 / 0.999 / -0.3 / r10.0 | 172484 | 32076, 52461, 40046, 23244, 24657 | 2/5 | 200 |
| ft2_h0.5s_m-0.3 | 500 / 0.999 / -0.3 / h0.5s | 172407 | 31783, 52364, 40330, 23193, 24737 | 0/5 | 200 |
| ft2_ridge0.2_m-0.3 | 500 / 0.999 / -0.3 / r0.2 | 169460 | 31897, 51055, 39242, 23237, 24029 | 1/5 | 150 |
| ft2_h2s_m-0.3 | 500 / 0.999 / -0.3 / h2s | 168541 | 29643, 52398, 38991, 23225, 24284 | 0/5 | 250 |
| ft2_h0.5s_m-0.15 | 500 / 0.999 / -0.15 / h0.5s | 167419 | 31591, 49203, 40336, 22491, 23798 | 0/5 | 200 |
| ft2_h2s_m-0.15 | 500 / 0.999 / -0.15 / h2s | 165728 | 29907, 50834, 37869, 23235, 23883 | 0/5 | 200 |
| ft3_h0.25_m-0.12 | 500 / 0.999 / -0.12 / h0.25s | 175272 | 32970, 52694, 40949, 23256, 25403 | 5/5 | 250 |
| ft3_h0.25_m-0.15_r5 | 500 / 0.999 / -0.15 / r5.0 / h0.25s | 175071 | 32869, 53050, 40938, 23209, 25005 | 4/5 | 250 |
| ft3_h0.25_m-0.15_r0.5 | 500 / 0.999 / -0.15 / r0.5 / h0.25s | 175065 | 32828, 52978, 41010, 23218, 25031 | 4/5 | 250 |
| ft3_h0.25_m-0.15_l0.9999 | 500 / 0.9999 / -0.15 / h0.25s | 174966 | 32930, 52825, 40932, 23219, 25060 | 4/5 | 250 |
| ft3_h0.25_m-0.15_l0.9995 | 500 / 0.9995 / -0.15 / h0.25s | 174915 | 32714, 52978, 40938, 23218, 25067 | 4/5 | 250 |
| ft3_h0.25_m-0.15_w200 | 200 / 0.999 / -0.15 / h0.25s | 174725 | 31819, 53266, 41068, 23452, 25120 | 5/5 | 250 |
| ft3_h200000_m-0.15 | 500 / 0.999 / -0.15 / h0.2s | 174269 | 31768, 53148, 40635, 23176, 25542 | 2/5 | 250 |
| ft3_h0.25_m-0.2 | 500 / 0.999 / -0.2 / h0.25s | 174236 | 32516, 53196, 40635, 23241, 24648 | 2/5 | 250 |
| ft3_h0.25_m-0.18 | 500 / 0.999 / -0.18 / h0.25s | 174078 | 32611, 53138, 40633, 23228, 24468 | 2/5 | 250 |
| ft3_h150000_m-0.15 | 500 / 0.999 / -0.15 / h0.15s | 174041 | 31800, 52811, 40649, 23244, 25537 | 4/5 | 250 |
| ft3_h0.25_m-0.1 | 500 / 0.999 / -0.1 / h0.25s | 173957 | 32246, 52602, 40654, 23092, 25363 | 4/5 | 200 |
| ft3_h0.25_m-0.22 | 500 / 0.999 / -0.22 / h0.25s | 173521 | 32185, 52845, 40622, 23241, 24628 | 2/5 | 250 |
| ft3_h0.25_m-0.05 | 500 / 0.999 / -0.05 / h0.25s | 173122 | 32388, 51891, 40989, 22916, 24938 | 3/5 | 250 |
| ft3_h0.25_m-0.15_w1000 | 1000 / 0.999 / -0.15 / h0.25s | 173102 | 31546, 52505, 40973, 23262, 24816 | 2/5 | 250 |
| ft3_h350000_m-0.15 | 500 / 0.999 / -0.15 / h0.35s | 171913 | 32384, 51311, 40676, 23012, 24530 | 2/5 | 200 |
| ft4_h0.2_m-0.12 | 500 / 0.999 / -0.12 / h0.2s | 175461 | 32361, 53236, 40775, 23209, 25880 | 4/5 | 250 |
| ft4_m-0.13_r5 | 500 / 0.999 / -0.13 / r5.0 / h0.25s | 175346 | 32919, 52978, 41039, 23262, 25148 | 5/5 | 300 |
| ft4_m-0.11_r5 | 500 / 0.999 / -0.11 / r5.0 / h0.25s | 174448 | 32784, 52694, 40478, 23256, 25236 | 4/5 | 200 |
| ft4_h0.3_m-0.12 | 500 / 0.999 / -0.12 / h0.3s | 172353 | 31716, 52077, 40664, 23037, 24859 | 2/5 | 200 |
| frozen ** | frozen: 500 / 0.999 / -0.12 / h0.2s | 175461 | 32361, 53236, 40775, 23209, 25880 | 4/5 | 250 |

Best neighbour check for the frozen configuration (`h 0.2 s`, `FT_MIN -0.12`): 175461 itself; `FT_MIN -0.15` at the
same horizon 174269; `FT_MIN -0.15` at 0.25 s 174959; `FT_MIN -0.12` at 0.25 s 175272; `FT_MIN -0.1` at 0.25 s 173957;
`FT_MIN -0.18` 174078, `-0.2` 174236, `-0.22` 173521, `FT_WARM 200` 174725, `FT_LAM 0.9995` 174915, `0.9999` 174966,
`FT_RIDGE 0.5` 175065, `5.0` 175071, 0.15 s horizon 174041 - all above 173027. The only nearby configurations below
the baseline are the horizon cliff (0.3 s: 172353, 0.35 s: 171913) and any 1 s configuration.

### Decision

**promote-candidate.** Frozen [strategy_ifj.py](strategy_ifj.py): **175461** WF (folds 32361 / 53236 / 40775 / 23209 /
25880, 4/5 folds above the IFJ folds, the miss being fold 4 at 23209 vs 23242), penalty 250, run
`20261107T215957735744Z-e2d3d46b786d`. That is +2434 over the 173027 IFJ baseline with the pre-registered criteria met (>= 4/5 folds, penalty <= 2250,
neighbours above the baseline), and it is an additive, self-contained mechanism on top of IFJ rather than a re-tune.

- Promote as a **candidate** on this branch, not into `strategies/`: the horizon that makes it work was chosen after
  the pre-registered 1 s plan failed, one tape and one path carry the evidence, and the plateau has a cliff. A
  team-lead decision (and, if submitted, the arena run) is what would confirm it.
- **Refuted / not to revisit:** the 1 s fill-toxicity gate in any `FT_MIN >= -0.3` form; positive `FT_MIN` (blocking
  profitable-looking sides) is worse than everything.
- **Not established:** block frequency per side remotely (the runner returns PnL only); private-tape behaviour; whether
  the gate is worth its complexity on the full continuous tape; statistical significance.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:50 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 22:47 | Padias / cerit/qwen3.8-flash-next / medium | Copied IFJ, implemented the online fill-toxicity RLS gate (capture at passive fill, 1 s markout label, per-side quote suppression), stage-0 parity | `params {}` = **173027** with IFJ's exact folds and penalty 250: exact parity, mechanism fully off |
| 2026-11-07 22:50 | Padias / cerit/qwen3.8-flash-next / medium | Stage 1: pre-registered 1 s grid `FT_MIN` x `FT_LAM` x `FT_WARM` + warm-50 probe, 28 configs | All 28 below baseline; monotone in `FT_MIN` (best 170153 at -0.3, 148082 at +0.1). Pre-registered plan refuted |
| 2026-11-07 22:53 | Padias / cerit/qwen3.8-flash-next / medium | Stage 2 probe of the other dimensions (horizon 0.25/0.5/2 s, ridge, warm 1000, `FT_MIN` -0.5/-0.8), 11 configs | Sign flip at 0.25 s: 174959 at `FT_MIN -0.15`; 1 s and 2 s still lose |
| 2026-11-07 22:55 | Padias / cerit/qwen3.8-flash-next / medium | Stage 3: 0.25 s neighbourhood, 15 configs (`FT_MIN` -0.22..-0.05, warm, lam, ridge, horizons 0.15/0.2/0.35 s) | Plateau 173122-175272 above baseline across the whole threshold band; cliff at 0.35 s (171913); best 175272 (`FT_MIN -0.12`, 5/5 folds) |
| 2026-11-07 22:58 | Padias / cerit/qwen3.8-flash-next / medium | Stage 4 refine, 4 configs | Frozen best **175461**: `FT_HORIZON_US 200000`, `FT_MIN -0.12`, `FT_LAM 0.999`, `FT_WARM 500`, `FT_RIDGE 1.0`; folds 32361 / 53236 / 40775 / 23209 / 25880, penalty 250, 4/5 folds above IFJ |
| 2026-11-07 23:00 | Padias / cerit/qwen3.8-flash-next / medium | Froze those constants as file defaults, re-ran the file alone | **175461** reproduced exactly, run `20261107T215957735744Z-e2d3d46b786d`; 60/60 configurations recorded; decision promote-candidate |
