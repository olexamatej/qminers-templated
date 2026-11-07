# r2-20261107-191000z-hb8-params — HB8 on Round 2 and parameter-only retune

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
| ID / round | r2-20261107-191000z-hb8-params / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-191000z-hb8-params` |
| Created | 2026-11-07 19:10 UTC |
| Parent | [HB5 parameter retune](../r2-20261107-185500z-vol-regime-params/README.md) (same approach, now on HB8); [HB8 import](../../research/hb8_import_20261107/README.cs.md) |
| Baseline | [HB8](../../strategies/hybrid_mm_hb8.py) SHA-256 `e1cfb6f5…c250c257`, unchanged; HB5 `f2747b98…bd58` as reference |
| Experimental code | `strategy.py` here: byte-identical HB8 class body except an explicit keyword constructor for swept constants; defaults equal HB8 values |

## 1. Hypothesis

The user requested the same parameter-only approach on HB8 before work on the volatility gate. HB8 is HB5 plus causal expert selection (R) and a richer forecast (U); its quoting/risk core is the same as HB5's. The R2 loss mechanism found for HB5 (adverse passive fills at high volatility, ±100 inventory flips) is therefore expected to persist. HB8's online expert gate may lessen it.

**If** existing HB8 constants are retuned, mainly forecast pull, spread≥2 edge and inventory cap, **then** HB8 becomes a Round 2 baseline that is positive on train walk-forward and on the later part of the tape. The mechanism is avoiding neutral/adverse passive fills and limiting carry.

- Forecast: unchanged HB8 literal weights. They were fitted on Round 1 / older tapes, which predate the whole Round 2 tape. No refit; walk-forward uses `--fit fixed --model-available-us 67` (R2 tape start). This is a researcher declaration, not a coefficient-OOS claim.
- Changes: only existing constants, via constructor arguments: MAX_POS, ORDER_SIZE, EDGE_INC, EDGE_RED, EDGE2, Z_FAIR_K, Z_TAKE_TH, PULL_TH, INV_SKEW, STEP_TH.
- **Success criterion ("new baseline"):** the selected configuration (a) beats unchanged HB8 on the train walk-forward aggregate with ≥4/5 positive folds, (b) is positive on [3600,6000) s, (c) beats HB8 in ≥3 of the 4 check 10-minute blocks, and (d) is positive on the full continuous tape with penalty ≤5000. If (b) or (d) fails, parameters are not enough for HB8 either. In that case, the best walk-forward configuration still serves as the reference for the volatility-gate experiment, labelled as such.
- Data/exposure: Round 2 `88ff641e…f9f4`. The whole tape is already economically exposed (parent experiments), so the check window is not an untouched holdout. The user explicitly requested the same check as the HB5 attempt.

## Protocol

- **Selection (required repository benchmark):** `experiment.py run --config <candidate> --fit fixed --model-available-us 67`. This uses default expanding walk-forward: 5 folds, initial fraction 0.375, scored [1350,3600) s in 450 s folds, with account/strategy reset per fold and native engine. Baselines HB8 and HB5 run unchanged on the identical plan. Parity check: the constructor copy with `params={}` must equal unchanged HB8 fold for fold. If it does not, the copy is broken and its results are not interpreted.
- **Sweep, stage 1 (one factor around HB8):** EDGE_INC/EDGE_RED ∈ {(0.4,0.3), (0.6,0.5)}; EDGE2 1.0; Z_FAIR_K ∈ {0.5, 1.0}; MAX_POS ∈ {50, 25}; ORDER_SIZE 100; PULL_TH ∈ {0.2, 0.4, 0.6}; Z_TAKE_TH ∈ {0.6, 1.2, off}; INV_SKEW 0.003; STEP_TH 0.3. **Stage 2:** factorial over the stage-1 improvers; total budget ≤80 configurations, all recorded.
- **Selection rule (fixed now):** maximum aggregate walk-forward PnL among configurations with ≥4/5 positive folds and total penalty ≤ HB8 penalty + 2000. Within 2 %, choose the configuration with fewer changed constants.
- **Check (user-requested, as in the parent):** selected, runner-up, HB8 and HB5 as one cold-start continuous account on [3600000000,6000000000) µs, with market-only prefix book replay, and on the full tape. Use the parent's `tools/sweep.py` with standard CLI risk settings. No changes after the check.

## 2. Mechanism

Proposed, not verified. This is the same as the parent: PULL_TH removes the side the forecast opposes; EDGE2 widens spread≥2 quotes; MAX_POS limits the flip size and carry. In HB8 the passive skew and take threshold use Z_FAIR_K/Z_TAKE_TH instead of FAIR_K/TAKE_TH.

## 3. Results

### Selection, recorded before the check (2026-11-07 19:40 UTC)

Baselines on the required runner walk-forward (`--fit fixed --model-available-us 67`, plan `4f4e3444…`) total HB8 **9324** (folds 11353, −25763, −8963, 11867, 20830; penalty 438) and HB5 **14499** (16207, −27092, −10118, 13082, 22420; penalty 545). Both are 3/5 positive folds. Under frozen weights, HB8 is below HB5 on Round 2 train. The params-`{}` copy equals HB8 exactly. The selection rule picks **MAX_POS 50 + PULL_TH 0.6**: 28264, 4/5 positive, penalty 533. It is within 2 % of the top eligible configuration, MAX_POS 50 + PULL_TH 0.6 + EDGE2 1.0 (28701, 4/5, penalty 238), and changes fewer constants. That configuration is the runner-up.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 19:10 / registration | LufyCZ / claude-opus-5-5 / xhigh | Register HB8 parameter-only retune under required walk-forward | not run |
