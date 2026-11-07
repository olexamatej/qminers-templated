# r2-20261107-201000z-online-rls-forecast — Online recursive least squares forecast (new strategy)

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
| ID / round | r2-20261107-201000z-online-rls-forecast / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-online-rls-forecast` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-online-rls-forecast/strategy.py` on the experiment branch |
| Decision | r2vol: negative (mechanism off). IFJ: marginal positive `RLS_GATE 1.4` = 173906 (+879 vs 173027), ridge-supported, not promoted without lead review |

New strategy idea, not derived from the HB family (may reuse HB5 parts as an overlay base). One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

A forecast whose coefficients adapt online with recursive least squares and a forgetting factor, using only causally matured labels, tracks regime changes better than frozen R1 weights; used in the R2 reference maker it improves walk-forward PnL.

- Motivation from earlier evidence: Frozen R1 forecast slope collapses to about 0.1 in the crash block; online adaptation needs no pre-fit and is fold-safe.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

Online RLS re-estimation of a maker strategy's own linear-forecast weights from **causally matured labels**: the current feature vector is sampled at most once per `RLS_STEP_US`; its label (mid move over the fitted horizon `RLS_H_US`) matures `RLS_H_US` later and is consumed only then, so every update uses strictly past data and is fold-safe (weights re-init from the prior per fold/run). Prior = the file's own COEF/INTERCEPT; prior covariance `RLS_P0 * I`; forgetting factor `RLS_LAM`; optional shrinkage toward the prior (`RLS_WD`), top-|coef| adaptation mask (`RLS_TOPK`), consumer split (`RLS_MODE`: blend feeds takes only / quotes only) and a **causal evidence gate**: the blended prediction is used only while the online model's EWMA realized move per unit forecast beats the offline model's by the `RLS_GATE` margin. The prediction actually used is `(1-BLEND)*frozen + BLEND*online`. Default `RLS_ON=0`; the parameter sets with RLS off and with blend 0 reproduce the baselines bit-exactly on the runner (97133 / 173027).

Evaluation followed the team-lead PIVOT: remote upload runner via `qminers-remote-sweep` (5 expanding folds; train-locked refit per fold for the HB25 base, fixed literal weights for IFJ). 46 remote configs, all recorded in [sweep/](sweep/).

## 3. Results

### 3.1 r2vol stage (history; superseded as baseline by PIVOT 2)

Base `strategies/hybrid_mm_hb5_r2vol.py` (remote parity 97133; teammate's `EDGE2=1.0` = 103573). 26 configs, [wave1](sweep/wave1_remote.jsonl) / [wave2](sweep/wave2_remote.jsonl):

| Config | Remote WF |
| --- | --- |
| parity (RLS off) / blend 0 sanity | 97133 / 97133 |
| best adaptive variant (topk6 + wd1e-3, blend 1) | 91862 |
| topk3 lam .9995, blend 1 | 86429 |
| blend .25 lam .9995 | 73076 |
| blend 1 lam .9995 | 39397 |
| blend 1 lam .9999 (near-frozen prior drift) | -583 |

Every use of the online forecast degraded PnL, monotonically in how far weights were allowed to drift from the per-fold OLS refit. Diagnostics: refit slope 0.64-1.09 vs online-RLS slope 0.13-0.46 - 26 free parameters on a 1 s label at ~2-3k samples per 5 min are dominated by estimation variance.

### 3.2 IFJ stage (PIVOT 2: base `strategies/insert_fair_mm.py`, prior = literal COEF fitted on [0,1350) s, H = 0.5 s)

20 configs, [wave1](sweep/wave1_ifj_remote.jsonl) - [wave4](sweep/wave4_ifj_remote.jsonl), [final](sweep/final_ifj_remote.jsonl). Parity `RLS_ON=0` = **173027** and blend 0 = 173027, exact. Ungated blends again degraded monotonically (b .25 -> 159278, b 1 lam .9995 -> 74953; take-only and quote-only modes, topk masks and weight decay all below parity). The evidence gate changed the picture:

| Gate (all weights, lam .9995, blend 1) | Remote WF | Penalty | Folds |
| --- | --- | --- | --- |
| 1.1 | 159882 | 150 | - |
| 1.25 | 173772 | 250 | 33272 52505 40641 23242 24112 |
| 1.3 / 1.35 | 173772 | 250 | same as 1.25 |
| **1.4 (frozen)** | **173906** | **250** | **33272 52505 40641 23242 24246** |
| 1.45 / 1.5 | 173897 | 250 | - |
| 1.5 topk6 | 171253 | 250 | - |
| 2 | 171804 | 250 | - |

Runner record of the frozen config: `20261107T215949753561Z-38e4dd9d07cd` (reproduces the wave-3 total exactly).

### 3.3 Reading

+879 (+0.5%) over parity with the identical penalty 250. Folds 2-4 are bit-identical to parity because the gate never engages there; the entire gain is fold 1 (+1464, +4.6%) with fold 5 -585 - the gate fires only in rare high-conviction windows and those happened to sit in the fold-1 segment. The 1.25-1.5 ridge (6 configs, all >= 173772) shows this is not a single-point fluke, but under the strict selection rule (>= 4/5 folds above the 173027 folds) it qualifies only weakly (3 folds equal, 1 above, 1 below). Treat as a candidate overlay, not a demonstrated win.

## 4. Decision

`strategy_r2vol.py` keeps the layer default-off (negative result). `strategy_ifj.py` ships with the frozen winner as file defaults (`RLS_ON=1, RLS_BLEND=1.0, RLS_LAM=0.9995, RLS_GATE=1.4`): as-committed it scores 173906 with no parameter overrides (run `20261107T220341022410Z-733d1cc4608e`); with `{"RLS_ON": 0}` it is the exact 173027 baseline. Honest summary: online RLS cannot beat an offline fit on the fit's own data within a fold; its only causal edge - realizing mid-fold that it is winning - was harvested by the evidence gate for +0.5%, concentrated in one segment. r2vol: clear negative, archived.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:10-22:40 | Padias / metacentrum nvidia Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent) | r2vol RLS layer + 26 remote configs (waves 1-2) | negative: parity 97133 exact, best adaptive 91862 |
| 2026-11-07 22:45-23:20 | Padias / metacentrum nvidia Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent) | PIVOT 2: RLS on IFJ forecast; gate/mode/topk, 20 remote configs (waves 1-4) + final | parity 173027 exact; gated g1.4 = **173906** (20261107T215949753561Z-38e4dd9d07cd), ridge-supported, single-fold-driven |
