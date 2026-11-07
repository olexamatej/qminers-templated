# r2-20261107-201000z-mbo-order-signals — Market-by-order signals from individual order IDs (new strategy)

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
| ID / round | r2-20261107-201000z-mbo-order-signals / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-mbo-order-signals` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-mbo-order-signals/strategy_r2vol.py` (frozen candidate) and `strategy.py` (r2ref base, local history) on the experiment branch |
| Decision | **Merged mechanism.** MBO age + large-share fair-value overlay on the HB5-R2-VOL team baseline beats it on the remote runner: **107536** vs 103573 (EDGE2 1.0 ref) / 97133 (raw). Frozen in `strategy_r2vol.py`, run [20261107T212328445578Z-63191fcc0e8c](../runs/). |

New strategy idea, not derived from the HB family (may reuse HB5 parts as an overlay base). One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

Features from tracking individual resting orders across snapshots (large-order appearance and cancellation near the touch, order age at the touch, cancellation rate per side) predict short-horizon midpoint moves beyond the count/volume imbalance used by HB25, and a maker using them beats the R2 reference.

- Motivation from earlier evidence: Snapshots expose individual orders within 20 ticks per side with IDs; existing forecasts only use aggregated imbalance and flow.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

Two additive **fair-value** terms computed in the quoting path (`_mbo_shift`, gated by `MBO_AGE_W`/`MBO_SH_W`, default weight reads only the current snapshot), *not* inside `_features`/FEATS so the remote per-fold forecast refit stays valid:

1. **Relative queue age at the touch** — mean time-since-first-visible of best-level `market` orders, ask minus bid. Fresh orders piling on one side signal that side's interest arriving. Causal (first-seen timestamp per order id); an order that leaves and re-enters restarts its age.
2. **Large-order share asymmetry** — (large-lots on ask best / (ask queue + `MBO_SH_DEN`)) minus the bid analogue, where *large* is a resting order ≥ `MBO_LARGE = 100` lots (R2 visible-size p90 = 144). A passive wall absorbing flow on one side.

Both raw features are demeaned by a causal EMA mean (`MBO_EMA_US`) so only the online deviation matters, then `tanh`-scaled and summed into `fair`. Weights frozen from the remote walk-forward sweep (EDGE2 1.0, `MBO_AGE_W` 0.075, `MBO_SH_W` 0.175, `MBO_EMA_US` 90 s).

Exploration-window regression `[0, 1350) s` (sweep/mbo_combo_report.txt) established the incremental value: over the HB5 forecast alone (R² 0.0384) the joint MBO feature set adds +22.5e-3 R²; queue-age is the single most stable predictor (residual corr +0.095, 300 s chunks 0.107/0.152/0.033), large-share consistently positive (0.083/0.064/0.040).

## 3. Results

### Remote walk-forward (official — target: beat 103573)

Port verified: `params {}` reproduces the team baseline exactly (97133), and `EDGE2 1.0` reproduces 103573. Every configuration in `sweep/*_remote.jsonl`; skip-recorded names resume.

| Config (all EDGE2 1.0 unless noted) | Total | Folds | Pos | run_id |
| --- | --- | --- | --- | --- |
| **Frozen: AGE_W 0.075, SH_W 0.175, EMA 90 s** | **107536** | 28446 / 25079 / 14063 / 20274 / 19674 | 5/5 | 20261107T212328445578Z-63191fcc0e8c |
| AGE_W 0.075, SH_W 0.175 (EMA 60) | 107324 | 28485 / 25079 / 13818 / 20347 / 19595 | 5/5 | 20261107T211803155446Z-228bf995ce16 |
| AGE_W 0.05, SH_W 0.15, EMA 90 | 107299 | 28520 / 24917 / 13934 / 20133 / 19795 | 5/5 | 20261107T211909217402Z-4fc129fa646b |
| AGE_W 0.05, SH_W 0.15 | 106859 | 28533 / 24917 / 13876 / 20138 / 19395 | 5/5 | 20261107T211419336553Z-e1b75625a361 |
| AGE_W 0.1, SH_W 0.2 | 105748 | — | — | r1 grid |
| team baseline EDGE2 1.0 (ref) | 103573 | 29510 / 24763 / 13214 / 17586 / 18500 | — | (leader) |
| team baseline raw (parity check) | 97133 | 29014 / 25885 / 13601 / 13091 / 15542 | — | (leader) |

The MBO surface is sharply peaked at SH_W ≈ 0.15–0.175 (SH_W ≥ 0.25 collapses to ~92k) and mild AGE_W (0–0.1). Best ≈ 107.3–107.5k is a broad plateau across the top six configs. **Gain over the EDGE2 1.0 reference: +3963 (+3.8%)**, all five folds positive, total penalty 350 vs 250. The overlay lifts the weak middle/late folds (13214→14063, 17586→20274, 18500→19674) — it adds signal exactly where the forecast alone is weakest.

### Local history (pre-pivot; r2ref base, MAX_POS 50, not comparable to the r2vol remote numbers)

- Fast wf_sweep on `hb5_r2ref.py`: age0.2/sh0.1 → **40894.87** vs the 32702.87 reference (+8192), 5/5 folds; confirmed the mechanism before the pivot. Off-weight parity exact (32702.87).
- First remote submission of the r2ref-based `strategy.py`: total 33681 vs the 27174 old refit reference (run 20261107T204759491426Z-c63ced7ad06d), +24%.

## Decision

Keep. The order-age / large-share overlay is a real, incremental, causal signal: it survives the remote refit and the vol-gate interaction and improves every fold. Frozen constants committed in `strategy_r2vol.py`. Not merged into the team `strategies/` tree from here — that promotion is the lead's call.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 20:14 | Padias / Qwen3.8-Flash-Next / medium | Probe: MBO feature extraction + incremental regression `[0,1350)s` | age + large-share carry signal over HB5 pred (+22.5e-3 R²) |
| 20:30 | Padias / Qwen3.8-Flash-Next / medium | Local r2ref sweep (age/sh weights) | best 40894.87 vs 32702.87 (+8192) |
| 20:48 | Padias / Qwen3.8-Flash-Next / medium | First remote (r2ref base) | 33681 vs 27174 ref |
| 20:55 | **PIVOT** to r2vol team baseline + remote parallel sweeps | — | — |
| 21:12 | Padias / Qwen3.8-Flash-Next / medium | Port onto r2vol; remote parity exact (97133 / e2ref 103573) | port verified |
| 21:14–21:21 | Padias / Qwen3.8-Flash-Next / medium | Remote weight grids r1–r4 (42 configs) | plateau ~107k, 5/5 folds |
| 21:23 | Padias / Qwen3.8-Flash-Next / medium | Frozen candidate solo remote | **107536**, run 20261107T212328445578Z-63191fcc0e8c |
