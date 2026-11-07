# r2-20261107-201000z-shock-guard — Jump and sweep shock guard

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
| ID / round | r2-20261107-201000z-shock-guard / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-shock-guard` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md); after the 20:55 UTC pivot: `strategies/hybrid_mm_hb5_r2vol.py` ([r2vol extension](../r2-20261107-202500z-hb5-vol-extension/README.md)) |
| Baseline | Pre-pivot: [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py), walk-forward 32702.87 local / 27174 remote. Post-pivot (what this experiment is judged against): `hybrid_mm_hb5_r2vol.py` = **97133** remote, and **103573** with `EDGE2 = 1.0` |
| Experimental code | `experiments/r2-20261107-201000z-shock-guard/strategy_r2vol.py` (frozen candidate) and `strategy.py` (pre-pivot overlay on hb5_r2ref), on the experiment branch |
| Variants | [strategy_r2vol.py](strategy_r2vol.py) frozen (guard on, `EDGE2 1.0`) · [strategy_r2vol_sg_off.py](strategy_r2vol_sg_off.py) same code with `SG_TICKS = 0.0` and the parent constants, for stacking · [strategy.py](strategy.py) pre-pivot overlay on hb5_r2ref |
| Decision | **promote-candidate**: remote walk-forward **111129** (5/5 positive, penalty 400), run `20261107T211939185257Z-36e091d1d224` ([raw runner response](remote/frozen_sg4_c2s.json)), +7556 over the 103573 reference |

Incremental mechanism on the R2 reference maker. One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

If after a causal shock (|1 s mid move| > K ticks or a multi-level sweep) the maker cancels passive quotes for a cooldown and flattens adverse inventory with IOC, walk-forward PnL improves.

- Motivation from earlier evidence: Large moves >5 ticks hold 81.4% of squared R2 train returns; passive fills around them are adversely selected.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism (as implemented)

`SG_*` overlay on the r2vol strategy, all off with `SG_TICKS = 0.0` (verified: parity 97133 fold-for-fold). The forecast code (`_features`, `FEATS`, `COEF`) is byte-identical to the parent so the runner's per-fold HB25 refit still works — the jump state is computed in the quoting path from the mid, exactly like the teammate's `VG_*` realized-vol state.

Per public callback, with `mid = (b1 + a1) / 2` (market orders only):

1. **Jump trigger.** Sample the mid into a ring buffer at most every `SG_STEP_US` (50 ms), drop samples older than `SG_WIN_US` (1 s), and compare the current mid with the oldest retained sample. `|jump| >= SG_TICKS` sets the shock direction to the sign of the jump.
2. **Sweep trigger (optional, off in the winner).** In one callback's `trades`, group aggressive volume by side (`book_side='ask'` = aggressive buying). `>= SG_LVLS` distinct prices or `>= SG_LOTS` lots on one side sets that direction; opposite directions in the same callback cancel out.
3. **Cooldown.** On a trigger set `sg_dir = dirn`, `sg_until = now + SG_COOL_US`. While `now < sg_until` the quoting targets are zeroed on the side the tape ran over (`sell` on an up-shock, `buy` on a down-shock), so the maker keeps quoting *with* the move. `SG_BOTH = 1` pulls both sides instead — that variant won.
4. **Optional flatten (off in the winner).** `SG_FLAT > 0` covers `SG_FLAT` of the inventory held against the move with an IOC at the touch, at most once per shock.

It composes with the parent's volatility gate: the SG cooldown is applied after the `VG_*` gate, so either one alone can pull a side.

Frozen constants (in `strategy_r2vol.py`): `SG_TICKS = 4.0`, `SG_COOL_US = 2_000_000`, `SG_BOTH = 1`, `SG_WIN_US = 1_000_000`, `SG_STEP_US = 50_000`, `SG_LVLS = 0`, `SG_LOTS = 0`, `SG_FLAT = 0.0`, plus the inherited `EDGE2 = 1.0` and `MAX_POS = 100`.

Activity check ([tools/shock_count.py](tools/shock_count.py), frozen config, local frozen-weight folds): 1542–24715 trigger evaluations per 450 s fold — i.e. the detector is *not* rare-event machinery, the cooldown is continuously re-armed while the move persists. The cooldown covers 10.9 % / 32.1 % / 14.7 % / 6.4 % / 5.8 % of callbacks per fold, of which 28–90 % overlaps the parent `VG_*` gate; the rest is new, direction-flagged coverage in the first seconds of a move, before 10 s realized vol has caught up.

## 3. Results

### Post-pivot track — remote runner, `hybrid_mm_hb5_r2vol` base, per-fold HB25 refit

Reference: `parity_off` = **97133** (folds 29014, 25885, 13601, 13091, 15542; penalty 250) — exact parity with the team baseline, which also confirmed the mechanism is inert when off. `e2only` (`EDGE2 = 1.0`) = **103573** (29510, 24763, 13214, 17586, 18500; penalty 400) is the number to beat. All rows: [stage R1](sweep/stageR1_remote.jsonl), [stage R2](sweep/stageR2_remote.jsonl), [edge map R3](sweep/stageR3_edge_remote.jsonl), [frozen + VG probes R4](sweep/stageR4_frozen_remote.jsonl); raw runner responses in [remote/](remote/).

| Config (`EDGE2 = 1.0` unless noted) | Total | Folds | Penalty |
| --- | ---: | --- | ---: |
| parent `SG` off (parity) | 97133 | 29014, 25885, 13601, 13091, 15542 | 250 |
| `e2only` reference | 103573 | 29510, 24763, 13214, 17586, 18500 | 400 |
| **frozen `SG_TICKS 4.0`, `COOL 2 s`, `BOTH 1`** | **111129** | **30941, 25657, 17068, 18734, 18729** | **400** |
| t4.0 c1.5 s / c2.5 s / c3 s / c5 s / c7 s | 109272 / 110058 / 109374 / 109825 / 109373 | – | 400 |
| t3.5 c1.5 s / c2 s / c2.5 s / c3 s | 108392 / 110027 / 108642 / 107265 | – | 400 |
| t4.5 c1.5 s / c2 s / c2.5 s / c3 s | 104437 / 106791 / 106753 / 106407 | – | 400 |
| t5 c1 s b0 / b1, c2 s, c3 s, c5 s b0 / b1, c7 s, c10 s b1 | 103860 / 104554, 105999, 105813, 103450 / 105851, 105770, 105428 | – | 350–400 |
| t3 c1 s b0 / b1, c5 s b0 / b1, c10 s b0 / b1 | 103850 / 102909, 102886 / 100801, 90098 / 84937 | – | 0–350 |
| t6 c2 s / c3 s / c5 s / c7 s (b1) | 103388 / 103365 / 103565 / 103845 | – | 400 |
| t7 c1 s b0 / b1, c5 s b0 / b1, c10 s b0 / b1 | 103597 / 103202, 103535 / 104605, 103282 / 104359 | – | 350–400 |
| frozen + `VG_TH 1.25` / `1.75` / `2.0` / `2.5` / `3.0` / `off` | 110269 / 107795 / 102256 / 102538 / 102746 / 97850 | – | 350–400 |
| frozen + `SG_LVLS 3` | 103995 | 30234, 25157, 12862, 18527, 17215 | 400 |
| frozen + `SG_LOTS 800` | 57026 | 21266, 21205, 4313, 13086, **−2844** | 50 |
| frozen + `SG_FLAT 0.5/1.0` (min 10 / 25 lots) | 78533 / 58872 / 78704 / 59412 | – | 972–3717 |

**Best vs reference: +7556 (111129 vs 103573), every fold improves, penalty unchanged at 400.** The frozen file reran to the identical number under run `20261107T211939185257Z-36e091d1d224` ([raw runner response](remote/frozen_sg4_c2s.json)).

What worked / failed:

- **Threshold has a real edge at 4 ticks per 1 s.** 3.5 ≈ 4.0 ≥ 4.5 ≫ 5 ≳ 6 ≈ 7; below 4 the guard fires so often that it degenerates into "stop quoting" (t3 c10 s = 84937, worse than the 97133 parent), above 4.5 it misses the moves that actually hurt. Cooldown 1.5–7 s is flat within 1.6 % at t4, so 2 s is a plateau choice, not a spike: every neighbour of the winner stays above 109272 (≥ +5.5 % over the reference).
- **Both-sides cooldown beats side-specific** on this base (t5 c5 s: 105851 with `BOTH` vs 103450 without; t4 only measured with `BOTH`). The directional idea was right about *when* to stop, not about being able to keep quoting the favourable side — the favourable side at spread 1 is exactly where the reversion fill comes from.
- **IOC flattening is clearly harmful** (−25 k to −45 k): it pays the spread on a move that mean-reverts anyway, and pushes the penalty from 400 to up to 3717. Same verdict on both bases.
- **Sweep triggers add nothing**: `SG_LVLS 3` slightly hurts (103995), `SG_LOTS 800` is catastrophic (one negative fold) — large one-sided aggressor batches at this instrument's depth are too common to be a shock signal.
- **The parent vol gate is complementary, not redundant**: lowering `VG_TH` to 1.25 or turning the jump detector off both lose (110269, 97850), and 1.5 remains the right `VG_TH`. The gain comes from the *short, sharp* reaction that 10 s realized variance cannot express.

### Pre-pivot track (history) — local `wf_sweep`, frozen weights, hb5_r2ref base

Same mechanism on `hb5_r2ref.py` (`SHOCK_*` constants in [strategy.py](strategy.py)); baseline 32702.87 (folds 10965, −6103, 3048.87, 10992, 13800) reproduced exactly, `params {}` parity verified. All rows: [stage 1](sweep/stage1_mid_shock.jsonl), [sweep trigger](sweep/stage1b_sweep_trigger.jsonl), [grid](sweep/stage2_grid.jsonl), [high threshold + flatten](sweep/stage3_highthresh.jsonl), [port debug](sweep/stage4_local_port_debug.jsonl).

| Config | Total | Penalty |
| --- | ---: | ---: |
| baseline (`params {}`) | 32702.87 | 395 |
| side-specific: t3 c1 s / t5 c2 s / t5 c5 s / t6 c5 s / t7 c5 s | 42433 / 41573 / 42954 / 44080 / 51882 | 150–395 |
| both sides: t3 c1 s / t5 c1 s / t5 c5 s / t7 c5 s / t9 c5 s | 48739 / 49660 / 49714 / 55242 / **56889** | 150 |
| t7 c5 s + `FLAT_FRAC 0.5` / `1.0` | 53354 / 45585 | 204 / 1408 |
| `SWEEP_LVLS 3` / `SWEEP_LOTS 600` | 42542 / 30365 | 395 / 345 |

Same qualitative conclusions (both-sides > side-specific, flatten harmful, long cooldowns at low thresholds hurt), which is why the port to the new base started directly at the both-sides variant. Two early remote submissions of the pre-pivot file failed with `"Expecting value: line 1 column 1 (char 0)"` ([midway](remote/midway-t5c5000.json), [retry](remote/midway-t5c5000-retry.json)); per the pivot this is the fit adapter rejecting the edited `_features`, and it disappeared once the overlay stopped touching the forecast code (all 56 post-pivot remote jobs completed).

## Decision

Budget: 111 distinct configurations (55 local pre-pivot + 56 remote post-pivot), all recorded in [sweep/](sweep/).

**promote-candidate.** `strategy_r2vol.py` with `SG_TICKS 4.0`, `SG_COOL_US 2e6`, `SG_BOTH 1`, `EDGE2 1.0` is the frozen candidate: remote expanding walk-forward **111129** on Round 2 train, 5/5 positive folds, penalty 400, run `20261107T211939185257Z-36e091d1d224`. It satisfies the pre-registered bar (above the reference, ≥4/5 positive folds, penalty within +2000, broad plateau around the chosen constants). No validation or test data was opened and nothing was submitted to the arena from this experiment.

Known limits: one 60-minute train segment and one anonymized instrument, so the ±0.5 tick threshold edge is a single-sample estimate; the gain is concentrated in folds 1 and 3 (+1431, +3854) and fold 2 is +894, so a plausible reading is "the guard helps most where the parent gate reacts late" rather than a uniform effect. A stacking agent should keep `SG_*` names and default-off defaults when combining with other winners.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:10–20:35 | Padias / cerit/qwen3.8-flash-next / medium | Implemented `SHOCK_*` overlay on hb5_r2ref, local sweep 34 configs (baseline parity 32702.87 verified) | best local 56889 (both sides, t9 c5 s) vs 32702.87; two remote submissions failed on the edited `_features` |
| 2026-11-07 20:55–21:20 | Padias / cerit/qwen3.8-flash-next / medium | Post-pivot: ported to `hybrid_mm_hb5_r2vol` as `SG_*` with `_features` untouched, 56 remote configs in 4 stages | parity 97133 exact; best 111129 at `SG_TICKS 4.0 / COOL 2 s / BOTH 1`; flatten and sweep triggers rejected |
| 2026-11-07 21:20 | Padias / cerit/qwen3.8-flash-next / medium | Froze constants, reran the frozen file remotely | 111129 reproduced, run `20261107T211939185257Z-36e091d1d224`; decision promote-candidate |
