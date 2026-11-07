# r2-20261107-204500z-hb8-vol-gate — Volatility gate on HB8 vs HB5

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
| ID / round | r2-20261107-204500z-hb8-vol-gate / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-204500z-hb8-vol-gate` |
| Created | 2026-11-07 20:45 UTC |
| Parents | [HB5 volatility extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (submitted candidate), [HB8 parameter retune](../r2-20261107-191000z-hb8-params/README.md) |
| Baselines | HB8 (`e1cfb6f5…`), HB8-R2 (HB8 + MAX_POS 50 + PULL_TH 0.6, walk-forward 28264), and the HB5 volatility gate under the same frozen-weight plan |

## 1. Hypothesis

The user asked to try the volatility gate with HB8 as well. HB8 is HB5's quoting/risk core plus an online expert selector (R) and a richer forecast (U). **If** the same causal realized-volatility gate is added to HB8, **then** HB8 improves over HB8-R2 as HB5 did, and might exceed the HB5 gate, because a better forecast could add to calm-period quoting and takes. Parent evidence points the other way: with identical parameter overrides HB8 was below HB5 (28264 vs 32703 walk-forward). So the comparison is open.

## Protocol

- **Code:** the same volatility controls as the parent `hb5_vol.py`, applied to unchanged HB8 by exact asserted edits (`tools/make_strategy_hb8.py`). All controls off must reproduce HB8 on every fold.
- **Evaluation:** the HTTP upload runner cannot evaluate HB8. It runs `--fit auto`, and HB8's changed `_features` is an unsupported fit contract. The sweep therefore runs locally with the parity-verified fold harness (`r2-20261107-191000z-hb8-params/tools/wf_sweep.py --setattr`). It uses the identical expanding walk-forward plan as the fixed runner records (`4f4e3444…`, `--fit fixed --model-available-us 67`: HB8/HB5 literal weights fitted before Round 2, no refit). The HB5 gate configurations are remeasured on the same plan with HB5 literal weights for an apples-to-apples core comparison. Runner records for finalists use `experiment.py run --fit fixed --model-available-us 67`.
- **Budget:** at most 80 HB8 configurations around the parent's winning region:
  - pull-all gate: MAX_POS {50,100} × window {5,10,30 s} × threshold {1.25,1.5,2.0,2.5};
  - reduce-only gate: MAX_POS 100 × window {3,5,10 s} × threshold {1.25,1.5,2.0} × EDGE2 {0.5,1.0}, plus MAX_POS 50 probes;
  - volatility-scaled cap;
  - PULL_TH {0, 0.6} on the best gate;
  - baselines.
- **Selection rule (fixed now; same as the parent):** maximum walk-forward PnL with ≥4/5 positive folds and penalty ≤ HB8-R2 + 2000. Adjacent thresholds must keep ≥60 % of the improvement. Within 2 %, choose fewer mechanisms.
- **Success criteria:**
  - "Gate transfers to HB8": the selected HB8 gate beats HB8-R2 by ≥5 % and ≥1000 on the walk-forward, and is positive on the check window [3600,6000) s and the full tape.
  - "HB8 gate preferable to the HB5 gate": it also beats the HB5 gate under the same literal-weight setting on the walk-forward, the check window and the full tape. It must also beat the submitted HB5 candidate (R2-refit weights: check 81452, full 232309) on the check window and full tape. HB8's forecast cannot be refit here, which is a disadvantage that is reported, not adjusted for.
- **Check:** continuous cold-start accounts on [3600,6000) s and the full tape with the parent `tools/sweep.py`. The whole Round 2 tape is already explored, so this is not an untouched holdout. No submission without a separate explicit request.

## 3. Results

Not run at registration.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:45 / registration | LufyCZ / claude-opus-5-5 / xhigh | Register HB8 volatility-gate comparison | not run |
