# r2-20261107-205200z-insert-fair-jump-mm — Insert-price fair value maker-taker with jump protection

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
| ID / round | r2-20261107-205200z-insert-fair-jump-mm / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-205200z-insert-fair-jump-mm` |
| Created | 2026-11-07 20:52 UTC |
| Parents | [HB5-R2-VOL volatility gate](../r2-20261107-202500z-hb5-vol-extension/README.md) (current R2 candidate), [HB5 loss diagnosis](../r2-20261107-185500z-vol-regime-params/README.md) |
| Baseline | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) SHA-256 `1c3f9358…a2c`: runner WF 97133 (run `20261107T203736609544Z-4c7205a264db`), local full tape 232308.75, check [3600,6000) 81452.17 |
| Experimental code | new standalone strategy on the experiment branch (not an overlay of HB5) |

## Pre-measurement market analysis (descriptive, market-only replay; no strategy run)

Done before registration with offline scripts (to be committed under `tools/`), on the whole public R2 tape (already economically exposed, see [ROUND2_SPLITS](../ROUND2_SPLITS.cs.md)):

- **Jumps.** 20 fast moves of ≥15 ticks within 100 ms (largest −95 at 3873 s, +111 at 5398 s, about ±50 at 1559/2763/3423/4825/5569 s). They are re-quotes. The stale side is cancelled over about 10–30 ms, then the book re-forms 15–110 ticks away. Afterwards the move does not continue on average. There is no reliable price, flow or imbalance precursor 1–10 s earlier. An oracle that knows the jump time could hit stale liquidity worth 20–100k per large jump. Reacting at 5 ms to the stale-side cancel cascade still reaches 10–93k on the biggest jumps. Simple single-cancel triggers fire thousands of times with near-zero edge.
- **Takers are informed.** 7.0M lots trade. Aggregate maker markout is +0.58 ticks/lot at 0 s, but −0.40 at 1 s and −0.46 at 30 s. Following takers blindly 5 ms late loses 0.3–0.5 ticks/lot.
- **Insert-price fair value.** Take the visible limit-order inserts in the last 50–100 ms, measure each insert's price minus the prior mid (clipped), and average them per side. The bid mean plus the ask mean predicts the mid change: corr 0.25 at 100–250 ms and 0.10–0.17 at 1 s, nearly identical in [0,3600) and [3600,6000). In the top 1 %, the mid moves +2.0 ticks within 0.25–1 s against a 1.9-tick spread. Flow, imbalance and return features reach only 0.04–0.11.
- HB5-R2-VOL earns a steady 23–33k per 10 minutes; its net PnL around the 20 jumps is about −2.7k.

## 1. Hypothesis

**If** a new maker-taker strategy uses a short-horizon linear forecast built mainly on the visible insert-price center (plus L1/L2 imbalance, signed market flow and recent mid changes) for fair-value skew, quote pulling and IOC takes, keeps a causal volatility/jump gate for passive quotes, and optionally adds a stale-liquidity jump sniper, **then** its expanding walk-forward PnL beats HB5-R2-VOL. **Because** the insert center reveals the other agents' updated value before the touch moves: passive fills against it are the adverse ones, and takes in its direction clear the spread.

- Prediction target: mid change from decision time + 5 ms to + H (H ∈ {0.25, 0.5, 1} s chosen on the fit prefix), features computed by the strategy code itself in record-only mode (exact parity).
- Coefficient fit: OLS on **[0, 1350) s only** (the first walk-forward fold's train prefix). All five scored folds [1350, 3600) are then out-of-sample for the coefficients. Literal coefficients are baked into the file, and the runner resolves to `fixed` (no `FEATS` contract).
- What changes vs. the baseline: everything (new code). Ablations: the insert feature off (forecast without it, refit on the same prefix), takes off, gate off, sniper off.
- **Success criterion:**
  - (a) Runner WF aggregate ≥ 1.10 × 97133, with ≥ 4/5 positive folds and total penalty ≤ baseline + 2000.
  - (b) Continuous cold-start check window [3600, 6000) s: positive and above the HB5-R2-VOL check (81452).
  - (c) Full continuous tape: positive with penalty ≤ 5000.
  - Failing (a) refutes the hypothesis on the shared benchmark.
  - The user's stretch target of 1M full-tape PnL is reported, not a criterion.
- Data and access: Round 2 public CSV `88ff641e…f9f4`. The whole tape was already economically explored by earlier experiments and by the descriptive analysis above. [3600, 6000) is therefore **not** an untouched holdout, only excluded from selection.
- Protocol: selection on the remote upload runner (default 5 expanding folds, initial fraction 0.375, account reset per fold, market-only prefix replay). The user explicitly authorized wide compute use: budget ≤ 3000 runner configurations, all recorded as compact JSON lines with parameters and SHA-256. Selection rule: maximum WF aggregate among configurations with ≥ 4/5 positive folds and penalty ≤ baseline + 2000. The selected configuration plus a runner-up from a different mechanism family are then run once on the check window and the full tape. No changes after the check; later changes become new attempts recorded as such. For a submission build, coefficients may be refit on more data; that is a separate recorded artifact.

## 2. Mechanism (proposed, not yet verified)

- Signals per public callback:
  - Visible order-ID diff gives the inserts and their price minus the prior mid, clipped ±C, with windowed per-side means.
  - L1/L2 queue imbalance.
  - Signed market-taker flow over 0.1/1 s.
  - Mid changes over 0.1/1/10 s.
  - Trailing realized volatility over 10 s.
- Forecast → fair = mid + K·pred. Passive quotes go at the touch, improving inside the spread when spread ≥ 2. The side opposed by the forecast is pulled beyond PULL_TH. IOC takes fire beyond TAKE_TH, sized within the ±100 band.
- Volatility gate: pull passive quotes when realized vol exceeds VG_TH.
- Jump guard and sniper (optional): on a stale-side cascade signature, cancel the threatened quotes and optionally IOC into the remaining stale liquidity, then unwind into the re-formed book.
- Risk: worst-case same-side exposure within the hard limit, an unwind IOC above ±100, a fill guard, and order lifecycle tracking (pending cancels count as live).

## 3. Results

Not run at registration.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:52 / registration | LufyCZ / claude-opus-5-5 / xhigh | Descriptive tape analysis; register hypothesis, fit window, runner protocol and criteria | not run |
| 2026-11-07 20:58 / runner stage 0 | LufyCZ / claude-opus-5-5 / xhigh | v1 defaults vs re-measured HB5-R2-VOL on identical runner plan | v1 128713 (5/5, pen 300) vs baseline 97133 (5/5, pen 250); runs `20261107T205802568913Z-e4b979adcd9b`, `20261107T205802555155Z-97c8fac226ad` |
| 2026-11-07 21:00–21:45 / runner stages 1–5 | LufyCZ / claude-opus-5-5 / xhigh | 111 + 320 + 26 + 26 + 260 configurations ([results/](results/)); flags: thin-book gate, separate take horizons, inventory skew, reduce-only gate, gated take margin, take slip, naive jump sniper | Plateau 170–173k WF; `TAKE_TH_G 0.1` +9.7k; naive sniper −0.1M to −4.7M (precision impossible: forecast not aligned with jump direction at the snipe moment); thin gate, inventory skew, reduce-only gated quotes, other horizons do not help. 8 stage-5 submits failed with HTTP 429 |
| 2026-11-07 21:18 / user-requested full tape + arena submission (side agent) | LufyCZ / claude-opus-5-5 / xhigh | Full continuous tape at the user's explicit request (exposes [3600,6000) for these configs) and submission `175d5a58-6e7b-48dd-bab4-d80b95b9c872` | 432116 (stage-2 best) / 469088 (+`TAKE_TH_G` 0.1), every 10-min block positive; see [submission/](submission/) and [results/full/](results/full/) |
| 2026-11-07 21:45 / offline diagnostics | LufyCZ / claude-opus-5-5 / xhigh | Extended linear features, GBM, insert subgroups, vol-interacted forecast, take-room binding | 88 % of take-signal callbacks have no band room; gated takes +2.19 ticks/lot at 5 s vs +0.81; GBM and vol interactions overfit; extra linear features +0.012 WF corr. Work continues |
