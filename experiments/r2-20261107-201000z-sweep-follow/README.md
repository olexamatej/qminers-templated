# r2-20261107-201000z-sweep-follow — Sweep continuation taker (new strategy)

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
| ID / round | r2-20261107-201000z-sweep-follow / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-sweep-follow` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-sweep-follow/strategy.py` (local history) and `strategy_r2vol.py` (frozen remote candidate) on the experiment branch |
| Decision | **Negative result — overlay kept default-off; frozen candidate is the team baseline `hybrid_mm_hb5_r2vol` + EDGE2 1.0 (remote walk-forward 103573, run [20261107T211638009024Z-473ee8df70e0](../runs/20261107T211638009024Z-473ee8df70e0/outcome.json)). Sweep-follow adds nothing on top of the volatility gate.** |

New strategy idea, not derived from the HB family (may reuse HB5 parts as an overlay base). One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

An aggressive trade that sweeps more than one price level predicts continuation over 1-5 s; following it with an IOC and exiting by a short timer or opposite signal, as an overlay on the R2 reference, improves walk-forward PnL.

- Motivation from earlier evidence: R1 sweep-fade tested the opposite direction; R2 IOC takes mark positive by 1 s.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

Two mechanisms behind class constants, default off, ported onto the current team baseline `strategy_r2vol.py` (= `strategies/hybrid_mm_hb5_r2vol.py`, parity verified remotely: params `{}` → exactly 97133, run [20261107T210721191803Z-9bd5560ef3e9](../runs/20261107T210721191803Z-9bd5560ef3e9/outcome.json)):

1. **Sweep detection** (`SWEEP_ON`, `SWEEP_WIN_US`, `SWEEP_LOTS`, `SWEEP_LVLS`): rolling window over market-owner trades; a sweep fires per side when window aggressive lots ≥ `SWEEP_LOTS` or one callback clears ≥ `SWEEP_LVLS` distinct prices. Exploration-window offline analysis (`tools/analyze_sweeps.py`, [67 µs, 1350 s)): sell-side sweeps continue (2 s mid-move ≈ +0.95 ticks, win ≈ 83 %), buy-side ≈ 0/negative.
2. **Sweep pull** (`PULL_MS`, `PULL_B_ON`, `PULL_S_ON`): stop quoting the swept side for `PULL_MS` ms.
3. **Follow IOC** (`FOLLOW_*`): immediately after a sweep, IOC in the sweep direction sized inside the ±100 band; exit by timer (`HOLD_US`) or stop (`STOP_TICKS`) with IOC through the touch; skipped while the VG vol-gate is active. Does not touch `_features`/forecast code.

## 3. Results

### 3.1 Local history (old hb5_r2ref baseline, walk-forward total 32702.87; superseded by the pivot)

wf_sweep, `strategy.py` (overlay on hb5_r2ref), `sweep/stage1-3.jsonl`:

- Sweep pull was the only positive element: best `PULL_MS=300` → **39705.87** (+7003 vs 32702.87), reproduced across stages (e.g. p250 38034.87 twice). Detection thresholds mattered mildly (lots 200–400 ≈ equal, lv-only ≥ lots-only).
- Follow IOC entries lost heavily at every size/hold/stop variant (totals 4.6k–20k, i.e. −12k…−28k vs baseline): taking collided with the maker band — either unwinds bought the follow back or widened bands over-traded. A "risk position" variant that shifted the maker/unwind band instead of unwinding was worse still (size50: −49k).
- Conclusion on the old baseline: continuation was already monetized better by *not quoting* (pull) than by *taking*; measured before the pivot, so treated as mechanism evidence only.

### 3.2 Remote results on the new baseline (team pivot; EDGE2 = 1.0 anchor = **103573**, folds 29510/24763/13214/17586/18500; un-edged parity 97133)

`qminers-remote-sweep`, 5-fold expanding walk-forward with per-fold forecast refit; `sweep/remote_stageA.jsonl`, `remote_stageB.jsonl` (all configs include `EDGE2: 1.0, SWEEP_ON: 1`):

| Config | Total | vs 103573 |
| --- | --- | --- |
| B_pullB100 (pull asks on buy sweeps only, 100 ms) | 100275 | −3298 |
| B_pullS100_lotsonly | 99853 | −3720 |
| B_pullS100 | 99274 | −4299 |
| B_pullS250_lotsonly | 98865 | −4708 |
| B_pullS250_lots300 | 98438 | −5135 |
| A_pull100 (both sides) | 95878 | −7695 |
| A_pull250 | 91691 | −11882 |
| A_pull500 | 78094 | −25479 |
| A_pull1000 | 65031 | −38542 |
| A_follS_hold5 (follow sells, 5 s hold) | 82565.63 | −21007 |
| A_follS_s10 | 82129.59 | −21443 |
| A_follS (size 20, hold 2 s) | 72899.40 | −30674 |
| A_follS_stop2 | 74271.66 | −29301 |
| A_follS_size50 | 43428.62 | −60144 |
| A_pull250_both / A_pull250_follS / A_pull250_lv1 | 52501 / 62567 / 58954 | −51k…−44k |

Interpretation: on the r2vol baseline the VG realized-vol gate **already captures the sweep-pull value** (any `PULL_MS > 0` only removes quotes the gated baseline keeps → −4k…−38k). Follow IOCs push inventory through the ±100 band (fills race the passive quotes): totals carry penalty 9.8k–22k that takes never recover — the follow answer the pivot asked for is *negative, at every size and horizon tested*.

### 3.3 Decision

No overlay configuration beat 103573; the sweep mechanism is a **negative result on the current baseline**. Frozen candidate: `strategy_r2vol.py` with overlay default-off and `EDGE2 = 1.0` — recorded standalone as run [20261107T211638009024Z-473ee8df70e0](../runs/20261107T211638009024Z-473ee8df70e0/outcome.json), remote walk-forward **103573** (folds 29510/24763/13214/17586/18500). Do not submit any SWEEP_ON config. The detection code stays available default-off for future non-VG baselines where the local +7k pull gain may apply.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:15–20:40 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Local wf_sweep stages 1–2 (20+11 configs): pull +5–7k, follow −12k…−28k on 32702.87 baseline | committed |
| 2026-11-07 20:55 | Team lead | PIVOT to hybrid_mm_hb5_r2vol baseline + remote runner | — |
| 2026-11-07 21:05–21:16 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Remote parity (97133 exact) + 21 configs vs EDGE2 1.0 anchor | all below 103573; frozen = baseline + EDGE2 1.0 = 103573, run 20261107T211638009024Z-473ee8df70e0 |
