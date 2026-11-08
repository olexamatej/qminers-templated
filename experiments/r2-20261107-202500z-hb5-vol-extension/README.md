# r2-20261107-202500z-hb5-vol-extension — Volatility-aware HB5 for Round 2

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
| ID / round | r2-20261107-202500z-hb5-vol-extension / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-202500z-hb5-vol-extension` |
| Created | 2026-11-07 20:25 UTC |
| Parents | [HB5 loss diagnosis + parameter retune](../../archive/round2/experiments/r2-20261107-185500z-vol-regime-params/README.md), [HB8 retune / HB5-R2 reference](../../archive/round2/experiments/r2-20261107-191000z-hb8-params/README.md), [non-crash volatility study](../../archive/round2/experiments/r2-20261107-193300z-noncrash-volatility/README.md) |
| Baseline | [hb5_r2ref.py](../../archive/round2/experiments/r2-20261107-191000z-hb8-params/hb5_r2ref.py) SHA-256 `b48141d6…5d01` (HB5 + MAX_POS 50 + PULL_TH 0.6); original HB5 as context control |
| Decision | **promote as candidate**: all pre-registered criteria pass; [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) (byte-identical to [hb5_r2vol.py](hb5_r2vol.py)); no submission |
| Related, not duplicated | [ordinary execution ablations](../../archive/round2/experiments/r2-20261107-201000z-ordinary-ablations/README.md) (gpt-6.1-sol: forecast-against quote pulls, IOC gates, slow reversal; none conditioned on volatility) |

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

### Sweep findings (runner walk-forward, forecast refit per fold)

- **Gating works almost everywhere:** 110/120 stage-1 reduce-only gate configurations beat HB5-R2, as do all of the jump (18/18), volatility-scaled cap (30/30), pull-all (12/12), no-take (6/6) and volatility-scaled edge (6/6) configurations. **IOC flattening while gated hurt in all 12** (best 25753): crossing the spread costs more than the carry it avoids.
- **The gate makes the full 100-lot cap pay:** the best configurations all use MAX_POS 100. Short windows (3–10 s) and thresholds of 1.25–2.0 ticks/√s lead, with broad plateaus. For example, reduce-only at a 3 s window gives 73.5–76.5k for thresholds 1.25–2.0, and pull-all at a 10 s window gives 97.1k / 88.2k / 74.5k at thresholds 1.5 / 2.0 / 2.5.
- Combinations: EDGE2 1.0 adds about +5–10k to reduce-only gates. PULL_TH 0 is slightly better than 0.6 once gated (78.9k vs 71.8k at threshold 1.5). Jump triggers, VS_REF and ORDER_SIZE add little on top of the volatility gate.

### Check (user-requested in the parent; not used for selection) — [window](results/check_window.jsonl), [full](results/check_full.jsonl), [HB5](results/check_window_hb5orig.jsonl)

Two forecast weight sets are compared: the literal Round 1 HB5 weights (R1), and an HB25 OLS refit on all of R2 train [67,3600) s ([fit.json](results/train_fit/fit.json): 1290711 rows, last row 3598.99 s, information contained).

| Policy | Check R1 | Check R2-fit | Check blocks R2-fit (k) | Full R1 | Full R2-fit | Full penalty (R2-fit) |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| HB5 | −112850 | −113014 | −88.3, −2.9, +27.4, −49.2 | −57926 | −64500 | 3317 |
| HB5-R2 | −28974 | −21568 | −21.3, +4.2, +13.0, −17.4 | +36799 | +35022 | 826 |
| **Selected (pull-all gate)** | **+45128** | **+81452** | +25.2, +27.6, +23.8, +4.8 | **+156260** | **+232309** | 1147 |
| Runner-up (reduce-only + EDGE2) | +49150 | +67302 | +24.0, +20.7, +20.3, +2.2 | +171067 | +204798 | 943 |

With the R2 train fit, all ten full-tape 10-minute blocks of the selected policy are positive (23.7, 28.9, 33.2, 30.3, 12.7, 23.3, **24.0** in the crash block, 27.6, 23.8, 4.8). With R1 weights the crash and final blocks are still slightly negative (−26.1k, −4.8k), but far better than HB5-R2 (−28.6k, −15.2k) and HB5 (−90.4k, −46.3k). Note that full-tape blocks before 3600 s are in-sample for the R2-fit weights.

**Criterion outcome:**
- (a) Pass: 97133 vs 27174 (+257 %), 5/5 paired wins, 5/5 positive folds.
- (b) Pass: better than HB5-R2 under both weight sets, and positive under both.
- (c) Pass: full tape +156260 / +232309, penalty ≤1147.

### Frozen candidate and verification

[hb5_r2vol.py](hb5_r2vol.py), SHA-256 `1c3f9358…a2c`, is `hb5_vol.py` with VG_PULL_ALL, VG_WIN_US 10 s, VG_TH 1.5, MAX_POS 100 and the R2 train-fit COEF/INTERCEPT. It reproduces the check exactly:
- standard CLI full tape 232308.75 (penalty 1147.25, 28.4 s wall, 55 MB RSS);
- check window 81452.17;
- the remote runner walk-forward of the frozen file is 97133 with identical folds (run `20261107T203736609544Z-4c7205a264db`; the runner refits the weights per fold).

It is promoted as [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py), with role `candidate` in active.json. HB5 remains the listed baseline.

### What we know and do not know

- **Mechanism (supported):** passive quoting is profitable in calm periods and loses in volatility bursts. A causal 10 s realized-volatility gate that withdraws passive quotes during bursts removes most stress losses and lets the strategy use the full ±100 band otherwise. Takes stay active while gated.
- **Not established:**
  - Private-data performance. The whole public tape was explored, and the gate hypothesis was motivated partly by diagnostics that included the check window, so the check is only "not used for selection".
  - Statistical significance on one path.
  - Behavior under a different volatility scale: the threshold is in absolute ticks/√s; a market with a different tick/volatility ratio would need recalibration.
  - Whether refitting the weights on the whole public tape would be better for submission.
- Runner records live on the Barbora2 deployment (`state/`, run IDs in `results/*.jsonl`); compact fold metrics, parameters and file SHA-256s are here. Full sources are kept for baselines and the frozen candidate; every sweep variant is regenerable by `tools/runner_client.py::generate` from `hb5_vol.py` and its parameters.

### Arena submission (user-requested, 2026-11-07 20:42 UTC)

On the user's explicit request ("submit the best strategy for evaluation"), `strategies/hybrid_mm_hb5_r2vol.py` was uploaded with `submit_strategy.py`. Its SHA-256 is `1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c`, byte-identical to the frozen and verified `hb5_r2vol.py`. The token came from the main checkout's gitignored `.env` and was never printed. The arena returned `evaluationId` **`f5704c4d-7a3a-4c31-8544-e537cc25ab52`** at 20:42:35 UTC.

Before upload, a static AST comparison against the Round 1-submitted HB5 found that the only new import is `math.sqrt` (math was already used). There are no prohibited names, the only dunder is `__init__`, there is one class, and the no-argument constructor loads. Local success does not prove server sandbox acceptance. Per the dashboard rules, the latest successful submission becomes the default Round 2 final. **The evaluation outcome and final selection must be checked on the dashboard.** The number of Round 2 submissions used before this one is not recorded in this repository.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:25 / registration | LufyCZ / claude-opus-5-5 / xhigh | Register volatility-aware HB5-R2 families, runner protocol, selection and check | not run |
| 2026-11-07 20:26–20:37 / implementation, runner baselines, 345-config sweep, check, freeze | LufyCZ / claude-opus-5-5 / xhigh | hb5_vol controls with exact local and runner parity; stage 1 (204) + stage 2 (141) on the upload runner; check under R1/R2-fit weights; frozen file verified by CLI, check window and runner | Selected pull-all gate 97133 WF (5/5); check +45128/+81452; full +156260/+232309; all criteria pass; promote as candidate |
| 2026-11-07 20:42 / arena submission | LufyCZ / claude-opus-5-5 / xhigh | User-requested upload of hybrid_mm_hb5_r2vol.py (1c3f9358…) | evaluationId f5704c4d-7a3a-4c31-8544-e537cc25ab52; outcome pending on dashboard |
