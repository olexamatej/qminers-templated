# r2-20261107-201000z-asym-pull — Asymmetric forecast pull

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
| ID / round | r2-20261107-201000z-asym-pull / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-asym-pull` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-asym-pull/strategy.py` on the experiment branch |
| Decision | archive (pivot phase; local-phase promote-candidate superseded) |

Incremental mechanism on the R2 reference maker. One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

If inventory-increasing quotes against the forecast are blocked while inventory-reducing quotes are always kept (and optionally improved by one tick), walk-forward PnL improves over the symmetric PULL_TH 0.6.

- Motivation from earlier evidence: Noncrash report: quotes against the forecast mark -0.057 ticks/lot, supportive +0.332; risk-reducing exits should not be pulled.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

Implemented in [strategy.py](strategy.py) (copy of hb5_r2ref.py; every new gate is a class constant; with
`PULL_INC_TH = PULL_RED_TH` or both 0 the code path reduces to the baseline pull exactly — verified fold for fold).

1. **Asymmetric pull** (`PULL_INC_TH`, `PULL_RED_TH`): when either is set, it replaces the symmetric
   `PULL_TH` block. A quote is "inventory-increasing" when its sign matches the inventory sign (or inventory
   is zero). The increasing side is withdrawn when `side*pred < -PULL_INC_TH`; the reducing side only when
   `side*pred < -PULL_RED_TH` (0 = never withdraw exits). Frozen: INC 0.5, RED 0.6 — the increasing side is
   pulled slightly earlier than the baseline 0.6, exits keep the baseline threshold.
2. **Large-inventory extra pull** (`INV_PULL_FRAC`): when `|inv| > FRAC * MAX_POS`, any forecast opposing the
   increasing side (`side*pred < 0`, no threshold) withdraws it. Frozen: 0.8 (40 lots).
3. **Reducing-side spread improvement** (`IMP_RED_TH`): at spread >= 2, improve the reducing quote one tick
   deeper inside the spread when `side*pred > IMP_RED_TH`. **Swept and clearly harmful** — kept off (0.0).

Frozen parameters: `EDGE2 = 1.0` (known small improvement, combined here), `PULL_INC_TH = 0.5`,
`PULL_RED_TH = 0.6`, `INV_PULL_FRAC = 0.8`, `IMP_RED_TH = 0.0`. Everything else unchanged from hb5_r2ref.

## 3. Results

### Local expanding walk-forward (identical plan to the baseline runner record, frozen weights, `wf_sweep.py --setattr`)

Baseline hb5_r2ref: **32702.87** (folds 10965 / -6103 / 3048.9 / 10992 / 13800, penalty 395).
Best: **frozen_default = 36052.87 (+3350.00 vs baseline)**, folds 11596 / -3785 / 4800.9 / 11600 / 11841,
4/5 folds positive, penalty 395 (<= baseline + 2000). Raw sweep outputs:
[stage1](sweep/stage1.jsonl), [stage2](sweep/stage2.jsonl), [stage3](sweep/stage3.jsonl),
[stage4](sweep/stage4.jsonl), [frozen re-check](sweep/frozen.jsonl); configs in `sweep/cfg_*.json`.
45 configurations measured. `e2_` prefix = `EDGE2: 1.0`; `iNN`/`rNN` = PULL_INC_TH/PULL_RED_TH;
`frac` = INV_PULL_FRAC; `imp` = IMP_RED_TH.

| Config | Total | Folds 1–5 | Penalty | Fills |
| --- | ---: | --- | ---: | ---: |
| frozen_default | 36052.87 | 11596.0 / -3785.0 / 4800.9 / 11600.0 / 11841.0 | 395 | 3124 |
| e2_i50_r60_frac0.8 | 36052.87 | 11596.0 / -3785.0 / 4800.9 / 11600.0 / 11841.0 | 395 | 3124 |
| e2_inc0.5_red0.6 | 36021.87 | 11577.0 / -3764.0 / 4710.9 / 11630.0 / 11868.0 | 395 | 3162 |
| e2_i50_r60_frac1.0 | 36021.87 | 11577.0 / -3764.0 / 4710.9 / 11630.0 / 11868.0 | 395 | 3162 |
| e2_inc0.45_red0.6 | 35943.87 | 11535.0 / -3733.0 / 4710.9 / 11630.0 / 11801.0 | 395 | 3154 |
| e2_i40_r60_frac0.8 | 35743.87 | 11505.0 / -3980.0 / 4829.9 / 11615.0 / 11774.0 | 395 | 3107 |
| e2_inc0.4_red0.6 | 35713.87 | 11496.0 / -3959.0 / 4732.9 / 11643.0 / 11801.0 | 395 | 3140 |
| e2_i20_r60_frac0.8 | 35711.87 | 10834.0 / -3806.0 / 5222.9 / 11891.0 / 11570.0 | 345 | 3022 |
| e2_inc0.2_red0.6 | 35702.87 | 10817.0 / -3783.0 / 5161.9 / 11908.0 / 11599.0 | 345 | 3044 |
| e2_i20_r60_frac1.0 | 35702.87 | 10817.0 / -3783.0 / 5161.9 / 11908.0 / 11599.0 | 345 | 3044 |
| e2_inc0.55_red0.6 | 35591.87 | 11386.0 / -4003.0 / 4710.9 / 11630.0 / 11868.0 | 395 | 3165 |
| edge2_1.0 | 35523.87 | 11357.0 / -4022.0 / 4665.9 / 11655.0 / 11868.0 | 395 | 3169 |
| e2_inc0.5_red0.65 | 35425.87 | 10935.0 / -4168.0 / 5119.9 / 11640.0 / 11899.0 | 395 | 3186 |
| e2_inc0.1_red0.6 | 35307.87 | 10871.0 / -3645.0 / 4956.9 / 11589.0 / 11536.0 | 345 | 2952 |
| e2_inc0.3_red0.6 | 35233.87 | 10928.0 / -3888.0 / 4813.9 / 11644.0 / 11736.0 | 395 | 3110 |
| e2_i20_r60_frac0.5 | 35197.87 | 10488.0 / -3813.0 / 5155.9 / 11836.0 / 11531.0 | 345 | 2962 |
| e2_inc0.2_red0.5 | 34729.87 | 10389.0 / -3433.0 / 4981.9 / 11735.0 / 11057.0 | 345 | 2923 |
| e2_inc0.5_red0.55 | 34598.87 | 10747.0 / -3449.0 / 4368.9 / 11226.0 / 11706.0 | 395 | 3093 |
| e2_i20_r60_imp0.4 | 34496.87 | 10080.0 / -3360.0 / 5025.9 / 11260.0 / 11491.0 | 395 | 3206 |
| e2_inc0.4_red0.5 | 34433.87 | 10720.0 / -3440.0 / 4612.9 / 11342.0 / 11199.0 | 395 | 3011 |
| e2_inc0.1_red0.5 | 34231.87 | 10453.0 / -3393.0 / 4719.9 / 11458.0 / 10994.0 | 345 | 2840 |
| e2_inc0.3_red0.5 | 33948.87 | 10304.0 / -3462.0 / 4593.9 / 11393.0 / 11120.0 | 395 | 2978 |
| e2_i20_r70_frac0.8 | 33751.87 | 10844.0 / -5054.0 / 4963.9 / 11561.0 / 11437.0 | 395 | 3083 |
| e2_inc0.2_red0.7 | 33746.87 | 10834.0 / -5031.0 / 4902.9 / 11575.0 / 11466.0 | 395 | 3108 |
| inc0.2_red0.6 | 33741.87 | 10887.0 / -5256.0 / 3330.9 / 11060.0 / 13720.0 | 345 | 3536 |
| e2_inc0.2_red0.4 | 33736.87 | 9982.0 / -3286.0 / 4780.9 / 11488.0 / 10772.0 | 345 | 2783 |
| e2_inc0.4_red0.7 | 33650.87 | 11416.0 / -5271.0 / 4419.9 / 11400.0 / 11686.0 | 445 | 3201 |
| e2_inc0.4_red0.4 | 33621.87 | 10521.0 / -3127.0 / 4268.9 / 11081.0 / 10878.0 | 395 | 2863 |
| i20_r60_frac0.5 | 33529.87 | 11119.0 / -5266.0 / 3205.9 / 10929.0 / 13542.0 | 345 | 3428 |
| e2_inc0.3_red0.4 | 33334.87 | 10095.0 / -3154.0 / 4411.9 / 11132.0 / 10850.0 | 395 | 2841 |
| e2_inc0.1_red0.4 | 32939.87 | 9842.0 / -3417.0 / 4596.9 / 11211.0 / 10707.0 | 345 | 2711 |
| inc0.8_red0.6 | 32786.87 | 10818.0 / -6167.0 / 3139.9 / 11148.0 / 13848.0 | 395 | 3720 |
| inc0.6_red0.6 | 32702.87 | 10965.0 / -6103.0 / 3048.9 / 10992.0 / 13800.0 | 395 | 3696 |
| baseline_off | 32702.87 | 10965.0 / -6103.0 / 3048.9 / 10992.0 / 13800.0 | 395 | 3696 |
| inc0.4_red0.6 | 32555.87 | 10877.0 / -5887.0 / 2824.9 / 11008.0 / 13733.0 | 395 | 3666 |
| inc0.2_red1.0 | 32454.87 | 12279.0 / -5829.0 / 264.9 / 11398.0 / 14342.0 | 395 | 3846 |
| inc0.8_red1.0 | 31901.87 | 12112.0 / -6749.0 / 265.9 / 11638.0 / 14635.0 | 445 | 4082 |
| inc0.6_red1.0 | 31539.87 | 12395.0 / -6906.0 / 214.9 / 11323.0 / 14513.0 | 445 | 4039 |
| inc0.4_red1.0 | 31106.87 | 12240.0 / -6709.0 / -81.1 / 11276.0 / 14381.0 | 445 | 3984 |
| inc0.2_red0.0 | 30890.87 | 12475.0 / -6551.0 / -895.1 / 11389.0 / 14473.0 | 395 | 3956 |
| inc0.8_red0.0 | 30579.87 | 12509.0 / -7475.0 / -940.1 / 11720.0 / 14766.0 | 445 | 4202 |
| inc0.6_red0.0 | 30233.87 | 12785.0 / -7602.0 / -998.1 / 11405.0 / 14644.0 | 445 | 4159 |
| inc0.4_red0.0 | 29414.87 | 12260.0 / -7405.0 / -1267.1 / 11315.0 / 14512.0 | 445 | 4097 |
| e2_i20_r60_imp0.2 | 28230.87 | 10553.0 / -6046.0 / 3193.9 / 9557.0 / 10973.0 | 395 | 3340 |
| i20_r60_imp0.2 | 16969.87 | 7827.0 / -9861.0 / 731.9 / 7495.0 / 10777.0 | 395 | 3816 |


**Official runner record** (parity with the sweep, frozen weights): run
[20261107T204605224591Z-2ca73607fd62](../runs/20261107T204605224591Z-2ca73607fd62/outcome.json) —
total 36052.87, penalty 395.13, fills 3124, worst fold -3785. Matches the sweep number exactly.

### Remote CPU-node runner (per-fold forecast refit, `--fit auto`)

Remote reference for hb5_r2ref = **27174.0** (folds 9361 / -3771 / 1810 / 10082 / 9692, penalty 100).

| Submission | Job | Run id | Total | Folds 1–5 | Penalty | Fills |
| --- | --- | --- | ---: | --- | ---: | ---: |
| frozen best (local JSON [remote/frozen-best.json](remote/frozen-best.json)) | 2a819112c0e34dcaa04ee540f9089b56 | 20261107T204558808021Z-08c71d3ea9b5 | **43294.0** | 11563 / 1648 / 4782 / 13233 / 12068 | 50 | 3246 |

Under the refit protocol the mechanism adds **+16120** over the remote reference and every fold is positive
(worst fold +1648 vs the reference's -3771), i.e. the gain is not frozen-weights-specific and mainly
protects the crash fold.

### What worked / failed

- **Working:** tightening only the increasing-side pull (0.5 vs symmetric 0.6) while keeping the exit pull at
  0.6 gives a consistent +180..+530 on top of EDGE2 1.0 (all of INC in [0.2, 0.5] at RED 0.6 beat EDGE2-only);
  the extra large-inventory pull at FRAC 0.8 adds ~+340. Combined: +529 over EDGE2-only, +3350 over baseline.
- **Failed:** relaxing or removing the reducing-side pull (RED 1.0 or off) loses 2.5–5k — at Round 2 volatility
  even exits get adversely selected and the 0.6 exit pull is protective, contrary to the pre-registered
  expectation. Improving the reducing quote inside the spread (IMP_RED_TH 0.2/0.4) is strongly harmful
  (28.2k / 17.0k). RED 0.7 also collapses (crash-fold sensitivity), so the optimum sits exactly at the
  baseline 0.6; the plateau in INC is broad (no knife-edge).
- The dominant share of the delta over baseline comes from EDGE2 1.0 (already known); the new asymmetric
  mechanism contributes +529 locally and +16120 vs reference under remote refit.

**Decision (local phase): promote-candidate** (36052.87 > 32702.87, 4/5 positive folds, penalty within
budget) — superseded by the team pivot below; kept as history.

## 4. Pivot phase: port onto hybrid_mm_hb5_r2vol (team lead, 20:55 UTC)

New team baseline [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) (vol-gated
HB5, pull-all while 10 s realized vol > 1.5, MAX_POS 100, HB25 refit): remote walk-forward **97133**,
**103573** with EDGE2 1.0. Ported the same mechanism into
[strategy_r2vol.py](strategy_r2vol.py) behind `PULL_INC_TH / PULL_RED_TH / INV_PULL_FRAC / IMP_RED_TH`
(defaults off; forecast/`_features` code byte-identical so the remote per-fold refit stays valid).
Parity check `params {}` reproduced the baseline exactly: **97133** (run
20261107T205456670669Z-b2504452c06e). Evaluated remotely with `qminers-remote-sweep` (--inflight 3),
23 configs: [stageR1](sweep/stageR1_remote.jsonl), [stageR2](sweep/stageR2_remote.jsonl),
[frozen re-check](sweep/frozen_final_remote.jsonl).

| Config (remote refit) | Total | Folds 1–5 | Penalty | Pos folds |
| --- | ---: | --- | ---: | ---: |
| e2_i70_r60 | 103583.00 | 29571 / 24775 / 13204 / 17523 / 18510 | 400 | 5/5 |
| frozen_final | 103583.00 | 29571 / 24775 / 13204 / 17523 / 18510 | 400 | 5/5 |
| e2 | 103573.00 | 29510 / 24763 / 13214 / 17586 / 18500 | 400 | 5/5 |
| e2_i60_r60 | 103573.00 | 29510 / 24763 / 13214 / 17586 / 18500 | 400 | 5/5 |
| e2_i65_r60 | 103552.00 | 29510 / 24749 / 13204 / 17581 / 18508 | 400 | 5/5 |
| e2_i70_r55 | 103548.00 | 29344 / 24298 / 13647 / 17471 / 18788 | 400 | 5/5 |
| e2_i60_r55 | 103538.00 | 29283 / 24286 / 13657 / 17534 / 18778 | 400 | 5/5 |
| e2_i80_r60 | 103311.00 | 29624 / 24775 / 12850 / 17491 / 18571 | 400 | 5/5 |
| e2_i40_r60 | 103089.00 | 29368 / 24832 / 12573 / 17772 / 18544 | 400 | 5/5 |
| e2_i50_r60 | 102922.00 | 29458 / 24735 / 13074 / 17316 / 18339 | 400 | 5/5 |
| e2_i50_r60_fr1.0 | 102922.00 | 29458 / 24735 / 13074 / 17316 / 18339 | 400 | 5/5 |
| e2_i60_r50 | 102128.00 | 28916 / 24404 / 13452 / 16810 / 18546 | 400 | 5/5 |
| e2_i50_r60_fr0.5 | 101137.00 | 29296 / 24443 / 12446 / 17196 / 17756 | 400 | 5/5 |
| e2_i60_r0 | 98232.17 | 29407 / 24722 / 7663 / 17277 / 19163 | 570 | 5/5 |
| e2_i50_r0 | 98128.17 | 29486 / 24680 / 7629 / 17331 / 19002 | 570 | 5/5 |
| e2_i80_r0 | 97970.17 | 29521 / 24734 / 7299 / 17182 / 19234 | 570 | 5/5 |
| e2_i40_r0 | 97777.17 | 29396 / 24777 / 7022 / 17544 / 19038 | 570 | 5/5 |
| e2_i60_r100 | 97341.00 | 29007 / 24681 / 7391 / 17068 / 19194 | 450 | 5/5 |
| parity_off | 97133.00 | 29014 / 25885 / 13601 / 13091 / 15542 | 250 | 5/5 |
| e2_i40_r100 | 96553.00 | 28865 / 24736 / 6721 / 17217 / 19014 | 450 | 5/5 |
| e2_i20_r60 | 95121.00 | 29810 / 24418 / 11639 / 16787 / 12467 | 450 | 5/5 |
| e2_i20_r0 | 90944.00 | 29691 / 24434 / 7187 / 16569 / 13063 | 600 | 5/5 |
| e2_i60_r60_imp40 | 88992.00 | 25896 / 24970 / 4844 / 18170 / 15112 | 400 | 5/5 |

**Finding:** under the refit forecast with the volatility gate, the asymmetric pull adds nothing. The
response surface is maximal exactly at the symmetric 0.6 (loosening the exit pull, tightening the
increasing-side pull, the large-inventory extra pull, and the reducing-side spread improvement are all
at or below the 103573 reference; tightening INC to 0.2 costs -8452, IMP_RED_TH -14581). The flat
best is INC 0.7 / RED 0.6 at **103583** (+10, run 20261107T210056874447Z-c12f18f47001) — noise, frozen into
strategy_r2vol.py only for completeness. Interpretation: VG_PULL_ALL already removes both sides during
volatility spikes, which is exactly where the asymmetric pull was earning its keep under frozen
Round 1 weights; the remaining adverse-selection edge it exploited (fold 2/crash) is closed by the
gate and the refit forecast.

**Final decision: archive** — do not merge the mechanism into the r2vol baseline; keep symmetric
PULL_TH 0.6. Baselines unchanged: 97133 (r2vol), 103573 (r2vol + EDGE2 1.0).

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:15–20:20 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Baseline parity + asym-pull implementation + stage 1 (14 configs) | baseline reproduced 32702.87; best inc0.2/red0.6 33741.87, EDGE2-only 35523.87 |
| 2026-11-07 20:25–20:40 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Stages 2–4: EDGE2 combos, INV_PULL_FRAC, IMP_RED_TH, neighbourhood (31 configs) | best e2+INC0.5/RED0.6/FRAC0.8 = 36052.87; IMP_RED_TH harmful; RED relaxation harmful |
| 2026-11-07 20:45–20:50 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Freeze + official runner record + remote refit eval | runner 36052.87 (matches sweep); remote refit 43294.0 vs remote ref 27174.0, 5/5 folds positive |
| 2026-11-07 20:55–21:10 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Pivot: port onto hybrid_mm_hb5_r2vol, parity + 23 remote refit configs (stageR1/R2) | parity 97133 exact; best 103583 vs 103573 reference (+10, noise); mechanism neutral under refit+vol gate |
