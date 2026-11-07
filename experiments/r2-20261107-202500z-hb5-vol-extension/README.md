# r2-20261107-202500z-hb5-vol-extension — Volatility-aware HB5 for Round 2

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
| ID / round | r2-20261107-202500z-hb5-vol-extension / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-202500z-hb5-vol-extension` |
| Created | 2026-11-07 20:25 UTC |
| Parents | [HB5 loss diagnosis + parameter retune](../r2-20261107-185500z-vol-regime-params/README.md), [HB8 retune / HB5-R2 reference](../r2-20261107-191000z-hb8-params/README.md), [non-crash volatility study](../r2-20261107-193300z-noncrash-volatility/README.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) SHA-256 `b48141d6…5d01` (HB5 + MAX_POS 50 + PULL_TH 0.6); original HB5 as context control |
| Related, not duplicated | [ordinary execution ablations](../r2-20261107-201000z-ordinary-ablations/README.md) (gpt-6.1-sol: forecast-against quote pulls, IOC gates, slow reversal; none conditioned on volatility) |

## 1. Hypothesis

Parent evidence: passive fills lose when causal trailing volatility is high. Measured as the trailing 30 s RMS of 1 s midpoint moves, the 5 s markout is +0.1–0.2 ticks/lot below ~2.5 ticks and −0.4 to −0.75 above, in both train and the later tape. Large moves carry ~81 % of R2 squared returns. Parameters alone (pull, smaller cap) reduced but did not remove the stress-period losses.

**If** HB5-R2 detects high-volatility/jump regimes causally and then restricts passive risk (cap, reduce-only or pull, optional flattening), **then** walk-forward PnL improves over HB5-R2, and the later tape ([3600,6000) s, including the crash) improves materially. The gate should also allow a larger cap in calm regimes. The mechanism is that most passive losses come from fills during stress, where 1 s adverse moves exceed the half-spread edge.

## Mechanism (implemented behind flags; all off reproduces HB5-R2 exactly)

The volatility state is computed in the quoting path from the market midpoint, outside `_features`, so the HB25 forecast contract and its runner fit adapter stay unchanged.

- `VG_WIN_US`: realized variance of midpoint changes over a trailing window. `vol = sqrt(Σ Δmid² / window_seconds)` is in ticks/√s, comparable to the RMS of 1 s moves.
- Gate trigger: `vol > VG_TH`, or a single-update jump `|Δmid| ≥ VG_JUMP` ticks. The gate stays on for `VG_HOLD_US` after the last trigger.
- Gate actions:
  - `VG_CAP`: per-side inventory limit while gated. 0 means reduce-only passive quoting; flat means no quotes.
  - `VG_PULL_ALL`: no passive quotes at all.
  - `VG_NOTAKE`: no forecast IOC takes.
  - `VG_FLAT`: IOC reduction of inventory above the gated cap at the touch.
  - On gate activation, live passive quotes are cancelled and re-placed under the new cap.
- Continuous alternatives (no gate):
  - `VS_REF`: per-side limit = MAX_POS·min(1, VS_REF/vol).
  - `VE_K`/`VE_REF`: spread-1 edges += VE_K·max(0, vol − VE_REF).
- `MAX_POS` 50/100 is varied jointly, to test whether gating lets a larger calm-regime cap pay.

## Protocol and evaluation

- **Selection benchmark:** the repository walk-forward through the HTTP upload runner (`runner/README.md`, karolina deployment, 32 parallel slots). That is `experiment.py run --config` with default 5 expanding folds and initial fraction 0.375, scored [1350,3600) s in ~450 s reset accounts. Each uploaded file is a standalone strategy with constants baked in.
- The runner uses `--fit auto`, so the HB25 forecast is **refit per fold on the train prefix** (`hb25-ols-v1`). Baselines (HB5-R2, original HB5, and a default-flag copy for parity) are remeasured on the same runner. The parity copy must equal HB5-R2 on every fold before any variant is interpreted.
- **Budget:** stage 1 ≤ 220 configurations over the families above; stage 2 ≤ 180 refinements/combinations around stage-1 leaders; total ≤ 400, all recorded. Runner responses are kept in `results/` as compact per-fold JSON lines, with generator, parameters and file SHA-256. Exact source is kept for baselines and finalists.
- **Selection rule (fixed now):** maximum aggregate walk-forward PnL among configurations with ≥4/5 positive folds and total penalty ≤ HB5-R2 + 2000. Robustness requirement for gate configurations: where adjacent VG_TH grid levels exist (same other settings), both must keep ≥ 60 % of the config's improvement over HB5-R2. If within 2 %, prefer fewer active mechanisms. A runner-up from a different mechanism family is also carried to the check.
- **Success criterion (new R2 baseline candidate):**
  - (a) Beats HB5-R2 on the runner walk-forward by ≥5 % and ≥1000, with ≥3/5 paired fold wins and ≥4/5 positive folds.
  - (b) On the check window [3600,6000) s, it is better than HB5-R2 under both forecast-coefficient choices (literal Round 1 HB5 weights, and an HB25 OLS refit on all of train [67,3600) s), and **positive** under at least one.
  - (c) The full continuous tape is positive with penalty ≤ 5000.
  - Failure of (b) means the gate does not transfer to the stress periods.
- **Check:** selected, family runner-up, HB5-R2 and HB5 run as one cold-start continuous account on [3600,6000) s (market-only prefix book replay) and on the full tape. This uses the parent `tools/sweep.py` with standard CLI risk settings. No parameter changes after the check.
- Exposure: the whole Round 2 public tape is already economically explored (parent experiments), so the check window is **not** an untouched holdout; it is only excluded from selection. Nothing here opens organizer submission. Active models are unchanged unless separately decided.

## 3. Results

### Selection, recorded before the check (2026-11-07 20:36 UTC)

Runner baselines (forecast refit per fold): HB5-R2 **27174** (9361, −3771, 1810, 10082, 9692; penalty 100), original HB5 9994.64, and the default-flag `hb5_vol.py` identical to HB5-R2 on every fold. Local fixed-weight parity of the default flags was also exact. The sweep covered 345 runner configurations ([stage 1](results/stage1_runner.jsonl) 204, [stage 2](results/stage2_runner.jsonl) 141), all completed. The rule in [selection.json](results/selection.json) selects **VG_PULL_ALL, VG_WIN 10 s, VG_TH 1.5, MAX_POS 100**: 97133; folds 29014, 25885, 13601, 13091, 15542; penalty 250; 5/5 paired wins. Its adjacent threshold 2.0 gives 88163. The family runner-up is **reduce-only gate (VG_CAP 0), VG_TH 1.25, VG_WIN 10 s, MAX_POS 100, EDGE2 1.0**: 80790, 5/5 positive.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:25 / registration | LufyCZ / claude-opus-5-5 / xhigh | Register volatility-aware HB5-R2 families, runner protocol, selection and check | not run |
