# r2-20261107-215000z-ifj-take-sizing — Forecast-scaled IOC take sizing and passive take exits on IFJ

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
| ID / round | r2-20261107-215000z-ifj-take-sizing / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-215000z-ifj-take-sizing` |
| Created | 2026-11-07 21:50 UTC |
| Parents | [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (IFJ baseline and its 845-configuration parameter sweep); related, not duplicated: [ifj-reload-and-mbo-v2](../r2-20261107-213100z-ifj-reload-and-mbo-v2/README.md) |
| Baseline | [strategies/insert_fair_mm.py](../../strategies/insert_fair_mm.py) (IFJ, TAKE_SLIP_TH 1.5): remote runner walk-forward 173027 (31808 / 52505 / 40641 / 23242 / 24831; penalty 250; run `20261107T213727609488Z-e844eec82313`) |
| Experimental code | `experiments/r2-20261107-215000z-ifj-take-sizing/strategy_ifj.py` on the experiment branch |
| Decision | **archive**: no configuration beat 173027; everything stays default-off, the frozen file reproduces the IFJ baseline exactly (run `20261107T215643951768Z-b5426320f6aa`) |

## 1. Hypothesis

IFJ fires an IOC take when the forecast exceeds TAKE_TH and sizes it to the remaining ±100 band room (TAKE_MAX 200; only 3 of 845 parent configurations varied TAKE_MAX). Takes earn strongly positive short-horizon markouts, but the size ignores how strong the signal is and how much liquidity sits at the touch. **If** take size scales with forecast excess (|pred| − TAKE_TH) and is capped by a fraction of touch depth, and a filled take is exited by a passive order at entry + TX_TICKS (or a timer) instead of waiting for the forecast to flip, **then** remote walk-forward PnL improves over IFJ, because weak signals carry less inventory and strong ones more, and take profits are realised before the move fades.

- Success criterion: remote walk-forward above 173027 with ≥ 4/5 folds above the baseline folds, penalty ≤ 2250, and neighbouring settings also above 173027.
- Protocol: remote upload runner (`experiment.py run`, 5 expanding folds inside Round 2 train). IFJ's forecast coefficients are literals fitted on [0, 1350) s only, so all scored folds are out-of-sample for them; this experiment does not refit them. All-off parity must reproduce 173027. ≤ 60 configurations, all recorded. Validation and test are not opened.

## 2. Mechanism (as implemented)

In [strategy_ifj.py](strategy_ifj.py), two independent default-off mechanisms on top of IFJ (`TAKE_SLIP_TH` 1.5 baseline; COEF/INTERCEPT/features untouched):

- **TS — forecast-scaled IOC take sizing** (`TS_MODE`, default 0). Trigger unchanged; only size changes: `size = clip(TS_K * (|pred| - trigger_th), TS_MIN, band_room)` where `trigger_th = spread/2 + (TAKE_TH or gated TAKE_TH_G)` and `band_room` is the IFJ quantity (`MAX_POS − sign·inv − same-side expo`, capped by `TAKE_MAX`). Optional `TS_DEPTH_FRAC > 0` additionally caps size at that fraction of the opposite touch depth. Implemented in `_take`, which now receives the forecast excess and opposite depth.
- **TX — passive take exit** (`TX_MODE`, default 0). When a take IOC reaches a terminal state with a fill (FILLED, or CANCELED after partials), the strategy rests a reduce-only LIMIT on the reducing side at the volume-weighted take fill price ± `TX_TICKS`, sized to the fill (capped by current inventory), and lets normal quoting continue around it (tracked as a distinct order kind, excluded from quote recycling). After `TX_US` it is cancelled.

Swept parameters: `TS_MODE ∈ {1}`, `TS_K ∈ {50,100,200,400,800}`, `TS_MIN ∈ {10,25,50,100}`, `TS_DEPTH_FRAC ∈ {0,0.25,0.5,1.0}`; `TX_MODE ∈ {1}`, `TX_TICKS ∈ {1,2,3}`, `TX_US ∈ {200000,500000,1000000}`.

## 3. Results

**Verification:** all-off parity run reproduced the baseline exactly: total **173027**, folds 31808 / 52505 / 40641 / 23242 / 24831, penalty 250 (run `20261107T215141280619Z-4b6d89103899`).

38 configurations on the remote runner (identical 5-fold expanding plan), all recorded in [sweep/](sweep/). **Nothing beat 173027.** No row meets the selection rule (best TS-alone 141,879; best TX-alone 168,036; every fold of every variant below its baseline fold).

Stage 1 — TS sizing alone ([sweep/stage1_ts_remote.jsonl](sweep/stage1_ts_remote.jsonl)):

| Config | Total | Folds | Penalty |
| --- | ---: | --- | ---: |
| baseline (params {}) | **173027** | 31808, 52505, 40641, 23242, 24831 | 250 |
| TS_K50 min10 no-depth-cap | 112041 | 18461, 32425, 25161, 18811, 17183 | 50 |
| TS_K50 min25 no-depth-cap | 126809 | 20364, 39023, 28611, 19823, 18988 | 50 |
| TS_K50 min10 depth0.5 | 108872 | 18812, 30447, 24472, 18039, 17102 | 50 |
| TS_K50 min25 depth0.5 | 120836 | 20282, 35213, 27188, 19176, 18977 | 50 |
| TS_K100 min10 no-depth-cap | 121547 | 18927, 37499, 27642, 19883, 17596 | 50 |
| TS_K100 min25 no-depth-cap | 130847 | 20826, 40434, 30173, 20306, 19108 | 50 |
| TS_K100 min10 depth0.25 | 110276 | 18582, 30353, 24821, 18977, 17543 | 50 |
| TS_K100 min10 depth0.5 | 116577 | 18667, 34842, 26269, 19217, 17582 | 50 |
| TS_K100 min10 depth1.0 | 121052 | 19383, 37339, 26843, 19891, 17596 | 50 |
| TS_K100 min25 depth0.5 | 125045 | 20298, 37162, 28645, 19839, 19101 | 50 |
| TS_K200 min10 no-depth-cap | 129249 | 18835, 41615, 29826, 20565, 18408 | 100 |
| TS_K200 min25 no-depth-cap | 136286 | 20601, 43383, 32200, 20811, 19291 | 100 |
| TS_K200 min10 depth0.25 | 116107 | 19150, 31725, 27399, 19456, 18377 | 50 |
| TS_K200 min10 depth0.5 | 122392 | 18591, 37298, 28256, 19869, 18378 | 50 |
| TS_K200 min10 depth1.0 | 127164 | 18402, 39970, 29811, 20573, 18408 | 100 |
| TS_K200 min25 depth0.5 | 128128 | 19714, 38335, 30201, 20442, 19436 | 100 |
| TS_K400 min10 no-depth-cap | 137685 | 20323, 45318, 32415, 20688, 18941 | 150 |
| TS_K400 min25 no-depth-cap (best TS) | 141879 | 21513, 45817, 33642, 21120, 19787 | 150 |
| TS_K400 min10 depth0.5 | 127940 | 19650, 38402, 30573, 20253, 19062 | 150 |
| TS_K400 min25 depth0.5 | 131983 | 20355, 39261, 31817, 20616, 19934 | 150 |

Stage 2 — TX exit alone ([sweep/stage2_tx_remote.jsonl](sweep/stage2_tx_remote.jsonl)); every fold below baseline, penalty unchanged at 250:

| Config | Total | Folds |
| --- | ---: | --- |
| TX ticks1 200ms | 167836 | 30285, 50958, 39323, 23004, 24266 |
| TX ticks1 500ms (best TX) | 168036 | 30285, 51266, 39215, 23004, 24266 |
| TX ticks1 1000ms | 167970 | 30285, 51323, 39155, 22963, 24244 |
| TX ticks2 200ms | 167535 | 30255, 50738, 39283, 22993, 24266 |
| TX ticks2 500ms | 167735 | 30255, 51046, 39175, 22993, 24266 |
| TX ticks2 1000ms | 167664 | 30255, 51103, 39110, 22952, 24244 |
| TX ticks3 200ms | 167500 | 30255, 50706, 39280, 22993, 24266 |
| TX ticks3 500ms | 167700 | 30255, 51014, 39172, 22993, 24266 |
| TX ticks3 1000ms | 167629 | 30255, 51071, 39107, 22952, 24244 |

Stage 3 — best-of-each combos + TS neighbours ([sweep/stage3_combo_remote.jsonl](sweep/stage3_combo_remote.jsonl)) — combos are strongly sub-additive, neighbours confirm a monotone gradient toward baseline as size → `TAKE_MAX`:

| Config | Total | Folds | Penalty |
| --- | ---: | --- | ---: |
| TS400/25 + TX1/500ms | 97302 | 12066, 32093, 22780, 16923, 13440 | 100 |
| TS400/25 + TX2/500ms | 96943 | 11847, 32439, 22378, 16901, 13378 | 100 |
| TS400/25 + TX1/200ms | 97104 | 12129, 31622, 22988, 16876, 13489 | 100 |
| TS400/25 + TX3/500ms | 96906 | 11827, 32332, 22501, 16903, 13343 | 100 |
| TS_K800 min25 | 148569 | 23202, 47503, 36119, 21312, 20433 | 150 |
| TS_K400 min50 | 151093 | 23566, 48210, 36384, 21657, 21276 | 200 |
| TS_K400 min100 | 161738 | 27190, 49293, 39093, 22276, 23886 | 200 |
| TS_K400 min25 depth1.0 | 139034 | 20875, 43797, 33420, 21143, 19799 | 150 |

Frozen file (everything default-off) re-run once as `frozen`: **173027** (31808 / 52505 / 40641 / 23242 / 24831), penalty 250, run `20261107T215643951768Z-b5426320f6aa`.

**Decision: archive.** Both hypotheses are refuted on the shared benchmark:

- Scaling take size down for weak forecasts costs PnL roughly proportional to the skipped size: takes are net-positive across the whole signal range IFJ fires on, so under-sizing is lost edge, not reduced risk. The PnL gradient (TS_K 50 → 800: 112k → 149k; min 25 → 100: 142k → 162k) rises monotonically toward the constant `TAKE_MAX` sizing — the baseline sizing is at or beyond the local optimum in this dimension. The touch-depth cap strictly hurts at every fraction tried. This is consistent with the parent report's binding-constraint finding (88 % of take signals have no band room; the constraint is room, not size discipline).
- The passive take exit costs a near-constant ~5k regardless of offset/duration: exits at +1..3 ticks within 0.2–1 s crystallize profit that IFJ's full-band recycling already captures (and better, since the exit order also occupies reduce-side capacity that the quoting path would otherwise use), while the forecast-driven unwind remains the fade protection. Every fold loses, so it is not a fold-composition effect.
- The TS+TX combination is strongly sub-additive (−76k vs baseline vs −31k/−5k alone): with small takes and slow exits, the resting exit blocks follow-on takes and the band recycles slower.

Not established: whether sizing *up* beyond `TAKE_MAX` (with band-capable recycling) helps — out of scope here (the parent swept `TAKE_MAX`).

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:50 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 21:51 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Implement TS/TX on IFJ copy; all-off parity run | 173027 exactly (folds 31808/52505/40641/23242/24831, penalty 250), run `20261107T215141280619Z-4b6d89103899` |
| 2026-11-07 21:52–21:56 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Stage 1: 20 TS sizing configs; stage 2: 9 TX exit configs | TS best 141879 (K400 min25), all below baseline; TX best 168036 (ticks1 500ms), all folds below |
| 2026-11-07 21:55–21:56 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Stage 3: 8 combo/neighbour configs | combos 96.9–97.3k (sub-additive); TS neighbours rise monotonically toward baseline with size |
| 2026-11-07 21:57 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Freeze all-off, frozen confirmation run | 173027, penalty 250, run `20261107T215643951768Z-b5426320f6aa`; decision: archive |
