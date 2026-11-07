# r2-20261107-204500z-hb8-vol-gate — Volatility gate on HB8 vs HB5

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204500z-hb8-vol-gate / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-204500z-hb8-vol-gate` |
| Created | 2026-11-07 20:45 UTC |
| Parents | [HB5 volatility extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (submitted candidate), [HB8 parameter retune](../r2-20261107-191000z-hb8-params/README.md) |
| Decision | **archive**: the gate transfers to HB8, but HB5 beats HB8 in every like-for-like pairing; the submitted HB5 candidate stays; no promotion, no submission |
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

### Implementation and parity

[tools/make_strategy_hb8.py](tools/make_strategy_hb8.py) is derived from the parent generator. Only three HB8-specific anchors differ (header, the `exp` import, and HB8's `active_th` take condition), and the added lines are otherwise identical to `hb5_vol.py`. With all controls off, [hb8_vol.py](hb8_vol.py) reproduces the HB8 runner record exactly on every compared field of all five folds (9324.23). HB8-R2 overrides reproduce 28264.1 ([parity](results/parity_wf.jsonl), plan `4f4e3444…`).

### Walk-forward grid (identical 53 configurations on both cores, literal weights, fixed plan)

[HB8 grid](results/hb8_grid_wf.jsonl), [HB5 grid](results/hb5_grid_wf.jsonl), [configs](results/grid.json).

- **The gate transfers:** 53/53 HB8 configurations beat HB8-R2 (28264). The median is 50978 and the best is 70371.
- **HB5 dominates:** in all 53 configurations HB5 scores higher than HB8 with identical parameters. The median is 66761 vs 50978. Best per family (HB5 vs HB8): pull-all 80849 vs 68944, reduce-only 80082 vs 65868, volatility-scaled cap 63755 vs 52938.

The selection rule ([selection.json](results/selection.json)) picks **pull-all gate, 10 s, threshold 1.5, MAX_POS 100, PULL_TH 0**: 70371, 5/5 positive, penalty 338. The runner-up (reduce-only gate, same window/threshold, PULL_TH 0) gives 68934.

### Check (not used for selection; whole tape previously explored)

| Policy | Walk-forward | Check [3600,6000) | Check blocks (k) | Full tape | Full runtime |
| --- | ---: | ---: | --- | ---: | ---: |
| HB8-R2 (parent) | 28264 | −27358 | −33.3, +6.0, +10.1, −10.1 | +23364 | ~110 s |
| **HB8 + gate, selected** | 70371 | **+20420** | −7.9, +13.7, +18.9, −4.3 | **+132055** | 117 s |
| HB8 + gate, runner-up | 68934 | +56603 | +6.0, +22.8, +20.8, +7.1 | +173046 | 117 s |
| HB5 + same config as HB8 selected (literal weights) | 78399 | +53462 | −2.9, +37.0, +23.7, −4.3 | +170835 | 35 s |
| HB5 + same config as HB8 runner-up (literal weights; post-check reference) | 79216 | +71159 | +9.8, +27.5, +26.1, +7.8 | +212099 | 35 s |
| Submitted HB5 candidate (R2-fit weights) | 97133 (runner, refit) | +81452 | +25.2, +27.6, +23.8, +4.8 | +232309 | 28 s |

**Criterion outcome:**
- "Gate transfers to HB8": **pass**. 70371 vs 28264 on the walk-forward; check +20420; full +132055.
- "HB8 gate preferable": **fail on every component**. It is below HB5 with the identical configuration on the walk-forward (70371 vs 78399), the check (20420 vs 53462) and the full tape (132055 vs 170835). It is also below the submitted HB5 candidate on the check and full tape. The HB8 runner-up likewise loses to HB5 with its configuration (56603 vs 71159, 173046 vs 212099).

### Conclusion and decision

- The volatility gate is a core-independent improvement: it lifts HB8 as much as HB5 relative to each core's R2 reference.
- HB8's R/U forecast machinery does not add value on Round 2 in any tested pairing, and it is 3–4× slower. HB8's forecast cannot be refit through the runner adapter. Even against HB5 with its own literal Round 1 weights, HB8 loses.
- **Decision: archive.** The submitted HB5 candidate (`strategies/hybrid_mm_hb5_r2vol.py`) remains the preferred Round 2 strategy. No promotion, no active.json change, no submission.
- Observation for a future registered follow-up, not a selection: on HB5, the reduce-only gate with PULL_TH 0 (literal weights) had every one of the ten full-tape 10-minute blocks positive (+212099). Combining it with R2-fit weights is untested.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:45 / registration | LufyCZ / claude-opus-5-5 / xhigh | Register HB8 volatility-gate comparison | not run |
| 2026-11-07 20:46–21:00 / implementation, parity, grids, check | LufyCZ / claude-opus-5-5 / xhigh | hb8_vol with exact HB8 parity; 53-config walk-forward grid on HB8 and HB5 (local harness, fixed plan); check of HB8 selected/runner-up plus HB5 pairings | Gate transfers to HB8 (70371 WF, check +20420, full +132055), but HB5 wins in every pairing; archive |
