# r2-20261107-201000z-vol-gate — Causal volatility gate on passive quoting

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
| ID / round | r2-20261107-201000z-vol-gate / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-vol-gate` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-vol-gate/strategy.py` on the experiment branch |
| Decision | pending |

Incremental mechanism on the R2 reference maker. One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

If passive quoting/inventory is reduced when causal trailing 30 s RMS of 1 s midpoint changes exceeds a threshold (shrink MAX_POS and/or pull the inventory-increasing side) while IOC takes stay on, walk-forward PnL improves over the R2 reference.

- Motivation from earlier evidence: Parent diagnosis: passive 5 s markout flips negative at trailing vol about 2.5 ticks in both train and check (-0.5 to -0.75 ticks/lot); takes stay positive.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

**Stage 1 (local, `strategy.py`, hb5_r2ref base).** Causal trailing volatility `vol` = RMS of 1 s-sampled market-mid changes over a trailing `VOL_WIN` samples, sampled in `on_order_book_change` at ≥ 1 s spacing (past-only, cold start per fold, trusted after 10 samples). While `vol >= VOL_TH` the gate is on:
- bit 1 (`VOL_MODE`): clamp the per-side passive entry cap `lb/ls` to `VOL_MAXPOS` (existing inventory is not force-flattened; unwind stays at `MAX_POS`). IOC takes unaffected.
- bit 2: withhold/cancel the passive side that would increase `|inventory|` (the reducing-side quote and IOC takes stay on); `VOL_ZERO=1` additionally blocks both sides at inventory 0.
- `VOL_CONT=1`: continuous variant, entry cap = `MAX_POS·clip(VOL_REF/vol, VOL_LO, 1)` (implemented, untested locally before the pivot).
All overlays off by default: `params {}` reproduced the baseline runner record exactly (32702.87, folds 10965 / −6103 / 3049 / 10992 / 13800).

**Stage 2 (remote, `strategy_r2vol.py`, team-best base).** After the 20:55 UTC pivot the mechanism was ported onto `strategies/hybrid_mm_hb5_r2vol.py` (teammate's pull-all gate, MAX_POS 100, remote 97133; +EDGE2 1.0 → 103573) as independent `G_*` class constants, default `G_MODE = 0` (= r2vol unchanged). The port keeps `_features`/FEATS byte-identical (remote per-fold refit requirement). `G_MODE` bit 1 = clamp `lb/ls` to `G_MAXPOS` while `gvol >= G_TH` (re-quote on gate entry); bit 2 = pull the inventory-increasing side. `gvol` is the 1 s-sampled RMS estimator over `G_WIN` s, separate from the teammate's tick-wise realized-vol `_vol`. Because the teammate's pull-all gate already zeroes both sides above 1.5, meaningful combinations either disable it (`VG_TH 0`, my gate replaces it) or raise it so my side-pull covers the gap below.

## 3. Results

### Local history (wf_sweep, frozen Round 1 weights, baseline 32702.87)

Stage 1 grid ([sweep/stage1_grid.jsonl](sweep/stage1_grid.jsonl), 60 configs, `strategy.py` on hb5_r2ref, parity record [stage0_sanity.jsonl](sweep/stage0_sanity.jsonl)):

| Config | Total | Folds | Penalty | Verdict |
| --- | ---: | --- | ---: | --- |
| baseline hb5_r2ref | 32702.87 | 10965 / −6103 / 3049 / 10992 / 13800 | 395 | reference |
| **cap20+side-pull, WIN 15, TH 2.0 (best)** | **46023.00** | 10665 / 4938 / 6365 / 10637 / 13418 | 150 | +13320, 5/5 folds positive, fold-2 loss −6103 → +4938 |
| cap20 only, WIN 15, TH 2.0 | 45615 | 10367 / 4753 / 6338 / 10714 / 13443 | 150 | cap is the main driver |
| cap20+side-pull, WIN 30, TH 1.5 | 43512 | 10272 / 4892 / 5888 / 9812 / 12648 | 150 | shorter window better |
| side-pull only, WIN 15, TH 2.0 | 35252 | 11372 / −4418 / 3696 / 10887 / 13715 | 395 | pull-only weak; fold 2 still negative |
| side-pull only + flat-at-zero, WIN 15, TH 2.5 | 36726 | 8539 / 39 / 3971 / 10462 / 13715 | 395 | go-flat at inv 0 fixes fold 2, gives up fold 1 |

All 5 VOL_TH × 3 VOL_WIN × {cap, pull, pull-flat, both} combinations are recorded in the jsonl; the ordering is stable (cap ≫ cap+pull ≫ pull; WIN 15 > WIN 30 > WIN 60; TH 1.5–2.5 plateau, 4.0 weaker), so the best is not knife-edge. Remote mid-way single submission of the 46023 freeze (job 21ddbd3f48ff4929929e7677a09edbb9, run [20261107T203654312590Z-1f9cb211ed92](../runs/20261107T203654312590Z-1f9cb211ed92), refit protocol): 39238 (folds 9725 / 4471 / 5527 / 10154 / 9361, penalty 50, [remote/midway-1.json](remote/midway-1.json)) vs the 27174 remote reference — same +12k direction under refit weights.

### Remote sweep vs the team best (103573 target)

Stage 2 ([sweep/stage2_remote.jsonl](sweep/stage2_remote.jsonl), 28 configs, official runner, refit protocol). Parity configs reproduced the team numbers exactly: `params {}` → **97133** (folds 29014 / 25885 / 13601 / 13091 / 15542) and `EDGE2 1.0` → **103573** (29510 / 24763 / 13214 / 17586 / 18500), so the port is faithful and the comparisons below are apples-to-apples.

| Group | Best config | Total | vs 97133 (base) | Verdict |
| --- | --- | ---: | ---: | --- |
| A — my gate replaces pull-all (`VG_TH 0`, cap/side-pull, WIN 10/15/30 × TH 1.5/2.0/2.5, 20 cfg) | `A_m3_t2.0_w10` | 63805 | −33328 | clear loss; side-pull alone (`A_m2`) 37723 with two negative folds |
| B — my soft cap layered under their pull-all (3 cfg) | `B_cap40_t1.5` | 95438 | −1695 | still a loss (extra cancel/re-quote churn without extra protection) |
| C — pull-all threshold raised, side-pull fills the gap (3 cfg) | `C_vg2.0_sp1.5` | 89846 | −7287 | loss |

Consistent pattern: under the refit protocol with MAX_POS 100, the teammate's tick-wise 10 s pull-all at 1.5 dominates every variant of my 1 s-sampled side-pull/cap gate; no config beat 97133, let alone 103573. My local +13320 was specific to the frozen-weights hb5_r2ref (MAX_POS 50) environment where no gate existed at all.

Stage 3 confirmation round ([sweep/stage3_remote.jsonl](sweep/stage3_remote.jsonl), 9 configs, all on top of the EDGE2 1.0 / pull-all reference):

| Config | Total | vs 103573 | Note |
| --- | ---: | ---: | --- |
| `D_e2_Bcap60_t2.0` (loose cap gate above their 1.5) | 103225 | −348 | closest miss, still a loss |
| `D_e2_Bcap40_t1.5` | 101727 | −1846 | |
| `D_e2_Bcap40_t1.25` | 100375 | −3198 | |
| `D_e2_vg1.25` / `D_vg1.25` (threshold tune only) | 96383 | −7190 / −750 | 1.5 is their optimum, both directions worse |
| `D_e2_vg1.75` / `D_vg1.75` | 95171 | −8402 / −1962 | |
| `D_e2_vg2.0_sp1.5` | 92843 | −10730 | |
| `D_e2_A_m1_t2.0_w10` | 76730 | −26843 | |

Diagnostic for the team: the `D_e2_vg*` and plain `D_vg*` duplicate pairs returned **identical** totals (e.g. both 96383), confirming `EDGE2` is inert on Round 2 under the refit protocol (spread ≥ 2 rare) — the reported “103573 with EDGE2 1.0” equals 97133 plus spread-1 path perturbation, not a real second lever.

## 4. Verdict / summary

**Local hypothesis confirmed, remote extension rejected.** The trailing-vol gate on passive quoting is a real mechanism: on hb5_r2ref it lifted the local walk-forward from 32702.87 to 46023 with 5/5 positive folds ([stage1_grid.jsonl](sweep/stage1_grid.jsonl)), and the direction survived remote refit (39238 vs 27174, [remote/midway-1.json](remote/midway-1.json)). But it does **not** beat the teammate's pull-all gate: ported onto `hybrid_mm_hb5_r2vol` as default-off `G_*` overlays (parity exact at 97133 / 103573), all 37 remote configs ≤ 103573, best 103225. Once a strong gate exists at MAX_POS 100, side-selectivity and softer caps only add churn — the crash protection is already captured, and pulling only the increasing side leaves the decreasing-risk adverse-selection on the other side. Frozen candidate: `strategy_r2vol.py` with all `G_*` off (identical to team best); nothing to promote. Official runner record of the frozen candidate (run [20261107T212014195896Z-9041b2d501df](../runs/20261107T212014195896Z-9041b2d501df), `--fit fixed`, native backend, hypothesis r1 + candidate registered via `experiment.py`): local total 96355 (folds 28137 / 26674 / 9614 / 13084 / 18846, penalty 200) — bit-identical fold-for-fold to the wf_sweep replay of the same strategy, confirming harness parity. Total remote sweep budget used: 37 configs (28 + 9), inside the ≤ 40 cap; the teammate's earlier 345-config study is separate.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:15–20:35 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Parity check + stage 1 local grid (60 cfg) on hb5_r2ref | best cap20+side-pull WIN15 TH2.0 = 46023 (+13320 vs 32702.87), 5/5 folds positive |
| 2026-11-07 20:36 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Remote mid-way single submission of the 46023 freeze | remote 39238 vs 27174 remote ref (job 21ddbd3f48ff…) |
| 2026-11-07 20:55–21:20 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Pivot: port side-pull/cap gate onto r2vol as G_* overlays, remote sweep stage 2 (28 cfg) vs 103573 | parity exact (97133 / 103573); best port variant 63805 — clear loss |
| 2026-11-07 21:20–21:35 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Remote sweep stage 3 confirmation (9 cfg on top of pull-all + EDGE2) | best 103225 < 103573; negative result, nothing promoted |
