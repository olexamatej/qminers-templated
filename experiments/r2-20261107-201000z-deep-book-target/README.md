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
| Decision | pending |

New strategy idea, not derived from the HB family (may reuse HB5 parts as an overlay base). One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

A slow signal from depth imbalance across levels 2-20 and its changes predicts multi-second drift; using it to set an inventory target the maker skews toward improves walk-forward PnL over the R2 reference.

- Motivation from earlier evidence: Existing forecasts use only the touch; the public snapshot includes 20 ticks of depth that is unused.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

Proposed, not yet verified.

## 3. Results

not run

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:2x | Padias / cerit/qwen3.8-flash-next / medium | Setup (native build, dataset cache) + baseline parity check `hb5_r2ref.py` params `{}` | 32702.87 (folds 10965 / −6103 / 3049 / 10992 / 13800), exact baseline match |
| 2026-11-07 20:3x | Padias / cerit/qwen3.8-flash-next / medium | Step 1 exploration on train [0,1350) s: 20-tick book sampled at 250 ms, depth-imbalance / wall features vs future 5 s and 30 s mid change | levels 2–20 weighted imbalance is negatively related to the next 10–30 s move (−0.015 / −0.05 Pearson, stable sign across thirds), incremental R² over the L1 block +2.0e-3; EMA-smoothed depth imbalance is regime-unstable → use the instantaneous signal ([diagnostic](diagnostics/explore_0_1350.txt)) |
