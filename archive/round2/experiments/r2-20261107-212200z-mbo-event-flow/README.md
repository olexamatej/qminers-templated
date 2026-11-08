# r2-20261107-212200z-mbo-event-flow — Causal MBO insert-price innovation and cancel-cascade guard on volatility-gated HB5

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
| ID / round | r2-20261107-212200z-mbo-event-flow / 2 |
| Team member / model / reasoning effort | Padias / gemini-4-argon / low |
| Branch | `experiments/r2-20261107-212200z-mbo-event-flow` |
| Created | 2026-11-07 21:22 UTC |
| Parents | [hb5-vol-extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (`strategies/hybrid_mm_hb5_r2vol.py`), [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md), [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baselines | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) SHA-256 `1c3f9358…a2c` (remote runner WF `97133`, folds `29014 / 25885 / 13601 / 13091 / 15542`), plus `hb5_r2vol + EDGE2=1.0` (`e2ref`, remote WF `103573`, folds `29510 / 24763 / 13214 / 17586 / 18500`) and a fast midpoint-jump cooldown control (`jmp_ref`) |
| Experimental code | `experiments/r2-20261107-212200z-mbo-event-flow/strategy.py` on `experiments/r2-20261107-212200z-mbo-event-flow` / none |
| Decision | archive (superseded before measurement by merged `r2-20261107-205200z-insert-fair-jump-mm`, continued in `r2-20261107-213100z-ifj-reload-and-mbo-v2`) |

## 1. Hypothesis

`hybrid_mm_hb5_r2vol.py` inspects only static L1/L2 resting queues (`b1, b1-1, a1, a1+1`), market-taker trades, and trailing 10 s midpoint variance; it stops iterating `snapshot.bids`/`asks` beyond 2 ticks and never diffs consecutive snapshots to observe individual market `Insert` and `Cancel` events. In Round 2, re-quotes and sharp moves begin with rapid cancellations on the stale side alongside directional shifts in newly inserted limit-order prices relative to the prior midpoint before `mid` moves enough to trip midpoint-only volatility or jump gates.

**If** we add causal market-by-order (MBO) event-flow tracking within the public 20-tick book on top of `hybrid_mm_hb5_r2vol.py` — specifically **(M1) a de-biased trailing limit-insert price innovation** (`INS_K` fair shift and optional `INS_PRED_K` forecast supplement) and **(M2) an explicit near-touch cancel-cascade guard and cancel-OFI term** (distinguishing true market cancellations from trade fills via `Trade.maker_order_id`, pulling threatened passive quotes on rapid near-touch evacuation before `mid` jumps) — while keeping the exact `HB25` `_features` AST and per-fold `hb25-ols-v1` expanding refit intact, **then** remote walk-forward PnL improves over both `hb5_r2vol` (`97133`) and `e2ref` (`103573`), and remains additive on top of a fast midpoint-jump cooldown control (`jmp_ref`).

- **Prediction / signal target:** Causal 50–250 ms limit-insert fair-value innovation (ticks relative to prior midpoint, de-biased per side by a causal online depth EMA) and 25–150 ms explicit near-touch cancel flow/evacuation; underlying `HB25` 1 s OLS forecast is refitted per expanding fold by the runner (`hb25-ols-v1`).
- **Ablation structure:**
  1. Exact parity controls: untouched `hybrid_mm_hb5_r2vol.py`, default-off `strategy.py` (must match `97133` on every fold), `e2ref` (`EDGE2=1.0`, `103573`), and `jmp_ref` (`EDGE2=1.0` + causal midpoint jump cooldown).
  2. **Family M1 alone** (insert-price innovation on `e2ref`, M2 off).
  3. **Family M2 alone** (explicit near-touch cancel-OFI and cancel-cascade evacuation guard on `e2ref`, M1 off).
  4. **Stage 2 combinations & neighbourhood robustness:** leading M1 + M2 settings on `e2ref` and stacked on `jmp_ref` to test orthogonality against midpoint-only jump gating.
- **Success criterion:**
  - Beats both `hb5_r2vol` (`97133`) and `e2ref` (`103573`) on the remote runner's 5-fold expanding walk-forward by at least `+2000` PnL (and ≥ `+5%` over `hb5_r2vol`), wins ≥ `4/5` paired folds against `e2ref` (≥ `3/5` against `jmp_ref` when stacked), has `5/5` positive folds, and total penalty ≤ `baseline + 1000`.
  - Adjacent parameter neighbours of the selected configuration retain ≥ `60%` of the gain over the corresponding control.
  - Failure of these criteria archives the experiment without promotion.
- **Data and exposure:** Locked Round 2 dataset `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, train `[67, 3600000000)` µs only via the remote HTTP runner (`expanding-walk-forward-v1`, 5 folds, initial train fraction `0.375`, reset accounts, prefix book reconstruction). Validation and test are not opened here; the full public tape has prior team exposure and is not claimed as an untouched holdout.
- **Budget:** Stage 1 ≤ 60 remote runner configurations (controls + M1 grid + M2 grid + `jmp_ref`); Stage 2 ≤ 36 combinations and neighbourhood checks; total ≤ 96 configurations, all recorded with source SHA-256, remote job/run IDs, and fold metrics.

## 2. Mechanism

**Proposed, not yet verified.**

- **Boundary-exact MBO diff (`_mbo_step`):** Track visible `'market'` orders `(order_id -> (price, quantity))` within `MBO_SCAN` ticks of `(b1, a1)`, clamped inside `[bids[0].price - 19, asks[0].price + 19]`.
  - *Exact inserts:* Any current `'market'` order with `order_id` absent from `prev_side` whose price lies inside the *previous* callback's scanned visibility range (`p >= prev_scan_bid_lo` or `p <= prev_scan_ask_hi`) could not have scrolled in from outside the 20-tick window and is therefore a true market limit `Insert` since the previous callback.
  - *Exact cancels:* Accumulate `filled[t.maker_order_id] += t.quantity` over `trades` with `t.maker_owner == 'market'`. Any previous `'market'` order whose `prev_price` still lies inside the *current* callback's scanned visibility range (`prev_p >= curr_scan_bid_lo` or `prev_p <= curr_scan_ask_hi`) has explicit cancelled quantity `max(0, prev_qty - curr_qty - filled.get(oid, 0))`. Cold-start and empty-book transitions re-anchor without emitting synthetic inserts or cancels.
- **M1 — De-biased limit-insert innovation:** For each insert `(side s ∈ {+1,-1}, price p, qty q)` within `INS_MAX_DIST` ticks of `prev_mid`, compute clipped depth behind prior mid `d = clip(s * (prev_mid - p), -INS_CLIP, INS_CLIP)` and pre-update innovation `innov = s * (ins_ema_d - d)`, then update `ins_ema_d += INS_ALPHA * (d - ins_ema_d)`. Over trailing `INS_WIN_US`, `ins_sig = Σ(w_i * innov_i) / (Σ w_i + INS_PRIOR)` shifts `fair += INS_K * ins_sig` and optionally `epred = pred + INS_PRED_K * ins_sig`.
- **M2 — Explicit near-touch cancel-OFI & evacuation guard:** Over trailing `CAN_WIN_US`, sum explicit cancelled market lots `cb_vol, ca_vol` within `CAN_DIST` ticks of the prior touch. `can_ofi = tanh((ca_vol - cb_vol) / CAN_SCALE)` shifts `fair += CAN_K * can_ofi`. When near-touch explicit cancels on side `s` exceed `CAN_PULL_LOTS` and `CAN_PULL_FRAC * (touch_l12_qty + 100)` (with optional asymmetry ratio `CAN_ASYM`), passive quoting on that side (or both sides if `CAN_BOTH=1`) is paused for `CAN_COOL_US` and live passive quotes there are cancelled, respecting 5 ms cancel latency, pending reservations, fill guard, and ±100 band limits.
- **HB25 fit contract:** `FEATS` and `_features` remain byte/AST-identical to `strategies/hybrid_mm_hb5_r2vol.py`.

## 3. Results

Archived without measurement: immediately after registration on `main`, `LufyCZ` merged `r2-20261107-205200z-insert-fair-jump-mm` (`InsertFairMM`, `171682` / `173027` remote WF, `469088` full tape), which already replaces `HB5` with a standalone insert-price fair-value maker-taker. Our planned MBO cancel-flow, shrinkage/volume-weighted insert features, and inventory-reload mechanisms are moved directly onto the new `InsertFairMM` baseline in [r2-20261107-213100z-ifj-reload-and-mbo-v2](../r2-20261107-213100z-ifj-reload-and-mbo-v2/README.md).

### Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:22 / registration | Padias / gemini-4-argon / low | Register hypothesis, MBO insert/cancel mechanisms, ablations, and remote runner budget on `main` | not run |
| 2026-11-07 21:31 / archive | Padias / gemini-4-argon / low | Superseded before measurement by merged `r2-20261107-205200z-insert-fair-jump-mm`; continued in `r2-20261107-213100z-ifj-reload-and-mbo-v2` | archive |
