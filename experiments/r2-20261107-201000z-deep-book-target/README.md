# r2-20261107-201000z-deep-book-target — Deep-book imbalance inventory target (new strategy)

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
| ID / round | r2-20261107-201000z-deep-book-target / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (implementation agent; registered by claude-opus-5-5 / high) |
| Branch | `experiments/r2-20261107-201000z-deep-book-target` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-deep-book-target/strategy.py` on the experiment branch |
| Decision | archive: no deep-book actuation beats the baseline credibly; best +840 of 103573 is an isolated knife-edge |

New strategy idea, not derived from the HB family (may reuse HB5 parts as an overlay base). One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

A slow signal from depth imbalance across levels 2-20 and its changes predicts multi-second drift; using it to set an inventory target the maker skews toward improves walk-forward PnL over the R2 reference.

- Motivation from earlier evidence: Existing forecasts use only the touch; the public snapshot includes 20 ticks of depth that is unused.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- **Pivot (21:00 UTC):** mid-experiment the team baseline moved to `strategies/hybrid_mm_hb5_r2vol.py` (remote 97133,
  103573 with `EDGE2 1.0`) and evaluation moved to the remote Barbora2 runner, so the success target became 103573.
  The pre-pivot local results are kept below as history.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

**Signal.** The public snapshot carries 20 ticks of depth per side as individual orders. Aggregating them by price
and weighting by distance gives one new number, computed in the quoting path (`_deep_update`, never in `_features` /
`FEATS` so the remote HB25 refit adapter stays valid):

```
deep_imb = ( sum_d w_d * V_bid(d) - sum_d w_d * V_ask(d) ) / ( sum_d w_d * (V_bid(d) + V_ask(d)) + 1 ),
  d = 1..19 ticks behind the touch (levels 2..20), w_d = DEEP_DEC**(d-1), market-owned orders only
```

recomputed at most every `DEEP_EVERY_US` (100 ms) and optionally EMA'd (`DEEP_EMA_US`). Five causal usages, each
behind its own constant, all OFF by default:

| Constant | Use |
| --- | --- |
| `DEEP_K`, `DEEP_TGT`, `DEEP_SK` | inventory target `T = clip(DEEP_K * deep_imb, +-DEEP_TGT)`, then `fair += DEEP_SK * (T - inv) / MAX_POS` |
| `DEEP_CAP`, `DEEP_CLO` | asymmetric exposure: `lim_long = lim * clip(1 - DEEP_CAP * deep_imb, DEEP_CLO, 1)`, short mirrored (a cap is never raised above what the volatility gate allows) |
| `DEEP_PULL` | `|deep_imb|` beyond the threshold -> cancel quoting the side the depth opposes |
| `DEEP_SYM`, `DEEP_SYM_TH` | de-risk: `|deep_imb| >= DEEP_SYM_TH` -> multiply **both** inventory caps by `DEEP_SYM` |
| `DEEP_PRED` | extra term added to the forecast before `FAIR_K`, the take gates and the pull rule |

An earlier `DEEP_LIM` variant (shift the band to `MAX_POS +- T`) was left out of the ported file: raising a cap above
`MAX_POS` while the unwind still triggers at `MAX_POS` produces a permanent quoting/unwinding fight that drove
inventory to 368 lots and penalty into the millions locally (stage 2). `DEEP_CAP` is its capped replacement.

`strategy_r2vol.py` freezes `EDGE2 = 1.0` (the team baseline) with every `DEEP_*` control at 0/off.

## 3. Results

### Local history on the old HB5-R2 reference (frozen weights, `wf_sweep`, baseline 32702.87)

Exploration first ([tools/sample_book.py](tools/sample_book.py) + [tools/analyse.py](tools/analyse.py),
[output](diagnostics/explore_0_1350.txt), train [0,1350) s only, 250 ms grid, 5334 samples):

| Feature (levels beyond the touch) | corr with next 5 s | corr with next 30 s | incremental R2 over L1 (30 s) | sign stable across thirds |
| --- | ---: | ---: | ---: | --- |
| weighted imbalance 2-20, decay 0.8 | -0.002 | **-0.051** | +2.0e-3 | yes (-0.100 / -0.028 / -0.012) |
| same, EMA 15-30 s | -0.001 | -0.032 | +0.1e-3 | **no** (-0.39 / -0.02 / +0.10) |
| distance to each side's biggest deep level (sum) | +0.09 (1 s) | +0.11 | +10e-3 (1 s) | **no** (-0.03 / +0.19 / +0.15); correlates -0.15 with realised vol → regime proxy |
| L1 imbalance (already used by the forecast) | +0.039 | +0.014 | — | yes |

The only *stable* deep-book information is the level of the beyond-touch imbalance, negatively related to the next
10-30 s move, and it is an order of magnitude weaker than what the touch already provides at the 1 s horizon this
maker actually trades. The apparent 1 s winner (`wallsum`) is a volatility-regime proxy that flips sign in the first
third of the window and duplicates the volatility gate, so it was not used.

Local walk-forward of the overlay on `hb5_r2ref.py` (5 folds; penalty in brackets). Every configuration is in
[sweep/](sweep/) — [stage 1](sweep/stage1.jsonl) (forecast term), [stage 2](sweep/stage2.jsonl) (band shift),
[stage 3](sweep/stage3.jsonl) / [stage 4](sweep/stage4.jsonl) (capped cap, pull gate, symmetric de-risk):

| Configuration | Total | Δ vs 32702.87 |
| --- | ---: | ---: |
| baseline (all DEEP\_\* off) | **32702.87** [395] | — |
| `DEEP_CAP 1.0`, EMA 15 s | 32731.87 [345] | +29 |
| `DEEP_SYM 0.5` th 0.8 | 32502.87 [345] | -200 |
| `DEEP_CAP 0.5` | 31682.87 [345] | -1020 |
| `DEEP_PRED` ±0.3 / ±0.6 / -1.2 | 29486 / 18284 / 14383 / 8144 / -10563 | worse in both signs |
| `DEEP_PULL 0.4 / 0.7` | 4062 / 13708 | -28641 / -18995 |
| `DEEP_K -40, DEEP_SK 0.9` (fair skew toward the target) | -3478 | -36181 |
| `DEEP_LIM` band shift (removed, see section 2) | -3.2M … -9.9M | penalty 3M–9.9M |

### Remote runner on the new team baseline `hybrid_mm_hb5_r2vol.py` (HB25 forecast refit per fold)

Parity: params `{}` = **97133** (run `20261107T205751964386Z-3d0e168dcb9b`), exactly the team's number; `EDGE2 1.0` =
**103573** (run `20261107T205751988745Z-3754bf7e0c3b`). The frozen file (section 2, `EDGE2 1.0`, overlay off) was
re-run on its own as the official record: **103573**, folds 29510 / 24763 / 13214 / 17586 / 18500, penalty 400, run
`20261107T210646552991Z-dd9a01f611e2` ([record](sweep/remote_final.jsonl)). 41 configurations:
[remote_s1](sweep/remote_s1.jsonl) / [remote_s2](sweep/remote_s2.jsonl) / [remote_s3](sweep/remote_s3.jsonl).
Every configuration is positive in all five folds, so the differences are PnL quality, not survival.

| Configuration (all with `EDGE2 1.0` unless noted) | Total | Penalty | run_id |
| --- | ---: | ---: | --- |
| **`DEEP_SYM 0.5`, `DEEP_SYM_TH 0.8`** | **104413** | 400 | `20261107T210051238410Z-fddfe9651b93` |
| `DEEP_SYM 0.6` th 0.8 | 103699 | 400 | `20261107T210429612535Z-9ac625f6bb34` |
| `DEEP_SYM 0.7` th 0.8 | 103803 | 400 | `20261107T210056638522Z-04b8bf4076c8` |
| `DEEP_SYM 0.5` th 0.8 + EMA 5 s / 15 s | 103660 | 400 | `20261107T210429703119Z-b7c7da8eeb83` |
| `DEEP_SYM 0.4` / `0.3` th 0.8 | 103015 / 102376 | 400 | `…0fc279d5122e` / `…2e62d70d49bb` |
| baseline `EDGE2 1.0` (overlay off) | 103573 | 400 | `20261107T205751988745Z-3754bf7e0c3b` |
| `DEEP_SYM 0.5` th 0.9 / 0.75 / 0.7 / 0.6 | 102939 / 102543 / 102141 / 97523 | ≤450 | `…4137c51587b8`, `…3c09315eb38a`, `…cb8ac24a81a3`, `…ac24a4d1e1c1` |
| `DEEP_SYM 0.5` th 1.0 / 1.2 | 103573 (identical to baseline) | 400 | `…7a9cb10bcec3` / `…116ca8d86b40` |
| `DEEP_CAP 0.5` / `1.0`, EMA 15 s | 103084 / 102316 | 400 | `…0c0f23bff8bd` / `…df63347d2be0` |
| `DEEP_CAP 1.0` with `CLO 0.7` / `0.2` | 98445 / 91290 | 450 | `…5bd0113538af` / `…eacb1540a2c9` |
| `DEEP_CAP 1.0` / `2.0`, EMA 0 | 93385 / 91507 | 450 | `…b90a43947492` / `…aaa0fece876b` |
| `DEEP_PRED +0.3` / `-0.3` | 93278 / 82139 | 200 / 107 | `…bbab833ec83b` / `…d9f193882e49` |
| `DEEP_K ±100, SK 0.5`; `K -300, SK 1.0` | 94933 / 94187 / 62326 | 500–553 | `…25893787482d`, `…b45dc26de0ba`, `…5d52abbc4e69` |
| `DEEP_PULL 1.0` / `0.7` / `0.4` | 103573 / 82907 / 62242 | 400 / 50 / 100 | `…6f6df80be171`, `…c22443d08f24`, `…6198a4de7af4` |
| `DEEP_SYM 0.5` th 0.8 without `EDGE2 1.0` | 97809 | 350 | `20261107T210459006044Z-1cc7488c7462` |
| `VG_TH 1.3` / `1.7` (gate-owner parameter, context only) | 103138 / 98823 | — | `…6b933cf43f47` / `…fb2337ec3ceb` |

**What worked / failed.** Only the symmetric de-risk gate comes near the baseline, and its surface over the threshold
is 0.6 → 97523, 0.7 → 102141, 0.75 → 102543, **0.8 → 104413**, 0.9 → 102939, ≥ 1.0 → 103573 exactly (`|deep_imb| < 1`
by construction, so `DEEP_SYM_TH ≥ 1.0` can never fire; measured on the whole train tape, `|deep_imb| ≥ 0.8` 18.4 % of
the time, ≥ 0.9 8.6 %, ≥ 1.0 0 %). That single point gains +840 (+0.8 %) while its immediate neighbours lose
900–1800. `DEEP_CAP`, `DEEP_PRED`, `DEEP_PULL` and the explicit inventory target lose 1k–41k, in both signal signs.
The local sweep on the old reference says the same (best +29 on 32703).

**Decision: archive.** One isolated peak with losses in every direction on two independent baselines is selection
noise across 41 deterministic single-path evaluations, not an edge, so no constant is promoted. `strategy_r2vol.py`
keeps `EDGE2 = 1.0` with all `DEEP_*` off (remote record `frozen_default`) and keeps the overlay behind its constants
as reusable code. Revisit only for slower inventory carry (10-30 s), not at this maker's 1 s quoting horizon.


## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:2x | Padias / cerit/qwen3.8-flash-next / medium | Setup (native build, dataset cache) + baseline parity check `hb5_r2ref.py` params `{}` | 32702.87 (folds 10965 / −6103 / 3049 / 10992 / 13800), exact baseline match |
| 2026-11-07 20:3x | Padias / cerit/qwen3.8-flash-next / medium | Step 1 exploration on train [0,1350) s: 20-tick book sampled at 250 ms, depth-imbalance / wall features vs future 5 s and 30 s mid change | levels 2–20 weighted imbalance is negatively related to the next 10–30 s move (−0.015 / −0.05 Pearson, stable sign across thirds), incremental R² over the L1 block +2.0e-3; EMA-smoothed depth imbalance is regime-unstable → use the instantaneous signal ([diagnostic](diagnostics/explore_0_1350.txt)) |
| 2026-11-07 20:4x / local stages 1-2 | Padias / cerit/qwen3.8-flash-next / medium | 21 configurations on `hb5_r2ref.py` (forecast term, then band shift + fair skew toward the inventory target) | all worse; `DEEP_LIM` band shift above `MAX_POS` fights the unwind trigger → inventory 94–368 lots, penalty 3M–9.9M (mechanism bug, replaced by `DEEP_CAP`) |
| 2026-11-07 20:5x / local stages 3-4 | Padias / cerit/qwen3.8-flash-next / medium | 18 further configurations at `--workers 1` after the CPU-saturation notice (capped asymmetric cap, pull gate, symmetric de-risk) | best `DEEP_CAP 1.0` + EMA 15 s = 32731.87 (+29); everything else -200 to -28641 |
| 2026-11-07 21:0x / pivot to HB5-R2-VOL | Padias / cerit/qwen3.8-flash-next / medium | Ported the overlay onto `hybrid_mm_hb5_r2vol.py` outside the forecast code, exact parity 97133, then 41 remote configurations at `--inflight 3` | best `DEEP_SYM 0.5 / TH 0.8` = 104413 vs 103573 (+0.8 %) but isolated (neighbours 97523–103803); all other usages 62k–103k → **archive** |
