# r2-20261107-213100z-ifj-reload-and-mbo-v2 — Forecast-conditioned inventory reload, latency-aligned MBO forecast, and execution refinements on InsertFairMM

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
| ID / round | r2-20261107-213100z-ifj-reload-and-mbo-v2 / 2 |
| Team member / model / reasoning effort | Padias / gemini-4-argon / low |
| Branch | `experiments/r2-20261107-213100z-ifj-reload-and-mbo-v2` |
| Created | 2026-11-07 21:31 UTC |
| Parents | [InsertFairMM breakthrough](../r2-20261107-205200z-insert-fair-jump-mm/README.md), [HB5-R2-VOL](../r2-20261107-202500z-hb5-vol-extension/README.md) |
| Baselines | `ifj_submit_r2.py` (`experiments/r2-20261107-205200z-insert-fair-jump-mm/strategy.py`, SHA-256 `e5e5fe02…`, remote WF `171682`, folds `31793 / 51006 / 40462 / 23242 / 25179`, full tape `469088`) and `s5_SLIP1.5` (`TAKE_SLIP_TH = 1.5`, remote WF `173027`, folds `31808 / 52505 / 40641 / 23242 / 24831`) |
| Experimental code | `experiments/r2-20261107-213100z-ifj-reload-and-mbo-v2/strategy.py` on `experiments/r2-20261107-213100z-ifj-reload-and-mbo-v2` |
| Decision | pending |

## 1. Hypothesis

Lukas's `InsertFairMM` (`r2-20261107-205200z-insert-fair-jump-mm`) achieved `171682`–`173027` on the remote 5-fold expanding walk-forward (`469088` full continuous tape), and its post-run diagnostics identified three specific bottlenecks that were never exploited in the strategy:
1. **88% of take-signal callbacks have zero band room** (`|inv| == 100`), while gated takes earn `+2.19` ticks/lot at 5 s vs `+0.81` calm. Unconditional `VG_RED = 1` failed in Stage 4 because keeping passive exits resting while `sign(inv) * pred > 0` gives away continuation; meanwhile, when the move stalls or turns neutral (`sign(inv) * pred <= PMAX`), `InsertFairMM` sits stuck at `±100` (cancelling all passive quotes while gated, never stepping 1 tick inside wide spreads on the reducing side when calm, and never using near-zero/negative reducing IOC take thresholds at `spread == 1`).
2. **Forecast target & MBO feature noise:** `tools/fit.py` fitted `mid(t + H) - mid(t)` instead of post-latency `mid(t + H) - mid(t + 5 ms)`; `ib1/ia1` use unshrunk `sb1 / nb1 - tb` (so a single 1-lot deep insert creates a multi-tick spike); and fast `25 ms` / volume-weighted / touch-improving inserts plus explicit market cancellations (`prev_orders` diff minus `Trade.maker_order_id` fills) raised walk-forward correlation by `+0.012` in offline diagnostics without ever being tested in `InsertFairMM`.
3. **Passive queue churn & cascade adverse selection:** `_side` has zero quote hysteresis (`0.01`-tick `fair` wiggles cancel front-of-queue orders) and no defensive passive cancel pull when L1/L2 explicit cancellations collapse the touch.

**If** we extend `InsertFairMM` with **(A) forecast-conditioned inventory reload** (gated passive exits only when `sign(inv) * pred <= VG_RED_PMAX`, reducing-side spread improvement `IMP_RED` at `spread >= 2` when `|inv| >= IMP_RED_MIN` and forecast has stalled, and asymmetric/negative reducing take margins `TAKE_TH_RED` / `TAKE_TH_G_RED`), **(B) a post-5ms latency-aligned, regularized MBO linear forecast fitted strictly on `[60, 1350) s`** (Bayesian-shrunk + `log1p(qty)`-weighted + `25 ms` fast insert center, improving/joining inserts, and explicit visible/touch cancel flow, with separate fast take horizon `COEF_T` tested cleanly), and **(C) execution microstructure guards** (passive `QUOTE_HYST` and defensive `CASCADE_PULL` on explicit touch-cancel collapse), **then** remote walk-forward PnL improves materially over both `ifj_submit_r2` (`171682`) and `s5_SLIP1.5` (`173027`) with all 5 folds `[1350, 3600) s` strictly out-of-sample for the fitted weights.

- **Prediction target & causal fit discipline:** Post-latency midpoint move `mid(t + H) - mid(t + 5 ms)` (`H ∈ {0.25, 0.5, 0.75}` s) fitted **exclusively on `[60, 1350) s`** (with ridge/shrinkage hyperparameters chosen on an internal `[60, 900) -> [900, 1350) s` split inside the Fold 1 prefix so `[1350, 3600) s` is 100% out-of-sample across all 5 remote WF folds).
- **Ablation structure:**
  - **Stage 0:** Exact remote runner parity on `ifj_submit_r2` (`171682`), `s5_SLIP1.5` (`173027`), and `strategy.py` with all new flags off.
  - **Stage 1A (Inventory Reload alone, v1 forecast):** `VG_RED_PMAX`, `IMP_RED`, `TAKE_TH_RED` / `TAKE_TH_G_RED`, `EDGE_RED` conditioned on stalled forecast, and modest `CAP_EXTRA` / `MAX_POS` reload headroom.
  - **Stage 1B (MBO Forecast v2 alone, baseline policy):** Latency-aligned `+5ms` v1 refit (`F1`), shrunk + volume-weighted + `25 ms` inserts (`F2a`), explicit visible/touch cancel flow + improving/joining inserts (`F2b`), and dual quote/take horizons (`COEF` + `COEF_T`).
  - **Stage 1C (Execution Microstructure alone):** `QUOTE_HYST`, defensive `CASCADE_PULL`, and `TAKE_SLIP_TH` interaction.
  - **Stage 2 (Stack + Neighbourhood Stability):** Combine only mechanisms that improved walk-forward PnL in Stage 1, verify adjacent parameter plateau stability on the remote runner, and freeze a single primary winner + different-family runner-up before running check `[3600, 6000) s` and full continuous tape.
- **Success criterion:**
  - Remote WF aggregate ≥ `178000` (`>= +5000` over `173027` and `>= +6300` over `171682`), `5/5` positive folds, wins ≥ `4/5` folds vs `171682`, and total breach penalty ≤ `1000`.
  - Parameter neighbours around the selected config retain ≥ `60%` of the WF gain over `173027`.
  - Cold-start check `[3600, 6000) s` and full continuous tape beat `ifj_submit_r2` (`469088` full tape) with penalty ≤ `2500`.
- **Data and exposure:** Round 2 public CSV `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. As documented in the parent experiment, `[3600, 6000) s` has prior team exposure and is excluded from model fitting and Stage 1/2 config selection, not claimed as an untouched holdout.
- **Budget:** ≤ 240 remote runner configurations across Stages 0–2 (`--inflight 16` to share the 32-slot runner politely), every run logged with source SHA-256, remote run ID, and fold metrics.

## 2. Mechanism

**Proposed, not yet verified.**

- **A. Forecast-conditioned inventory reload:**
  - *Stalled-move gated passive exit (`VG_RED_PMAX`):* While `self.gated` and `inv != 0`, allow reduce-only passive quoting on the reducing side only when `sign(inv) * pred <= VG_RED_PMAX` (so we ride strong bursts while `sign(inv) * pred > VG_RED_PMAX`, then passively exit once the forecast stalls or reverses).
  - *Reducing-side wide-spread step-in (`IMP_RED`):* When `spread >= 2`, `|inv| >= IMP_RED_MIN`, and `sign(inv) * pred <= IMP_RED_PMAX`, allow up to `IMP_RED` (`1` tick) spread improvement on the reducing quote only (`lim_b = min(a1 - 1, b1 + imp_b)`), jumping ahead of the ~1,200-lot touch queue to free up to 200 lots of fresh take capacity.
  - *Active band reload (`TAKE_TH_RED`, `TAKE_TH_G_RED`):* Lower (including negative, e.g. `-0.25 .. 0.05`) IOC threshold when a take reduces `|inv| >= TAKE_RED_MIN`, capped to reduce toward `0` rather than flipping to the opposite `±100` bound when `pt` is below normal `th`.
- **B. Causal MBO v2 linear forecast (fitted strictly on `[60, 1350) s` against `mid(t + H) - mid(t + 5 ms)`):**
  - Bayesian-shrunk insert centers `ib_sh = (sb - nb * typ_b) / (nb + INS_PRIOR)` across `25 ms`, `100 ms`, and `500 ms`, plus `log1p(qty)`-weighted insert centers and touch-improving/joining insert counts.
  - Exact visible/touch explicit market cancellations tracked by diffing `prev_mkt: dict[oid, (side, price, qty)]` within the 20-tick visibility intersection minus `trades` `maker_order_id` fills (`cxv50, cxt50, cxv200`).
- **C. Execution microstructure:**
  - `QUOTE_HYST`: retain existing resting passive quote at `o[1]` if `|raw_quote_cont - o[1]| <= QUOTE_HYST` and `o[1]` remains passive and within `MAX_DEPTH`, preserving FIFO queue priority.
  - `CASCADE_PULL`: when explicit touch cancellations over `50 ms` exceed `CASC_FRAC` of touch depth, pull the threatened passive side for `CASC_HOLD_US`.

## 3. Results

not run

### Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:31 / registration | Padias / gemini-4-argon / low | Register hypothesis, 3-family ablation plan, causal `[60, 1350) s` fit discipline, and runner budget on `main` | not run |
