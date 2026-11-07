# r1-20261107-152300z-hybrid-ablation — Subtractive ablation of the HB1 forecast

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
| ID / round | r1-20261107-152300z-hybrid-ablation / Round 1 |
| Member / model / reasoning effort | Padias / `kimi` / `max` (from live `PI_MODEL` / `PI_REASONING_LEVEL`) |
| Branch | `experiments/r1-20261107-152300z-hybrid-ablation` |
| Created / updated | 2026-11-07 15:23 UTC / 2026-11-07 15:36 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md), frozen HB1 `hybrid_mm_hb1.py`, source SHA-256 `02e34839cabde43c5d5984b17df5c84852a47a79201d1c01a8bf8018313d951e`; original implementation commit `40ed078`. Parent [queue-mm](../r1-20261107-130600z-queue-mm/README.md) and its failed takes, pulls, queue-aware pullback and sizing alternatives remain unchanged. |
| Baseline | [baseline.py](baseline.py), intended byte-identical copy of HB1; its results here are **not run**. Historical parent results are train 336 372 and validation 114 846, but formal comparisons here will rerun the baseline in the same Python 3.13.9 environment. |
| Experimental / promoted code | `strategy.py` on the experiment branch / none |

## 1. Hypothesis

Written before any measurement in this experiment: **Removing weak or redundant feature groups from HB1's fixed 25-term, one-second mid forecast will improve trading PnL by reducing noisy quote repositioning, without changing execution or inventory risk.** The forecast is used only through the existing fair-value skew; no new market feature, model, horizon, threshold or execution action is introduced.

- Prediction target and horizon: unchanged HB1 causal target, market mid at `t + 5 ms + 1 s` minus mid at `t + 5 ms`. Coefficients stay frozen from the parent's fit on `[0,4740)` seconds. This experiment tests coefficient-group ablations, not a refit.
- Change versus parent: zero predeclared groups of prediction terms before the unchanged `FAIR_K=0.45` quote skew. HB1 quoting, asymmetric edges, pending-order lifecycle, ±100 inventory target, oversubscription, fill guard and unwind stay byte-for-byte equivalent.
- Rationale: the parent reports that small nonlinear/OFI additions add at most 0.003 R² while the dominant gain comes from order-count imbalance and short flow. Queue imbalance already enters fair value independently, so weak duplicate terms may reposition quotes without adding useful directional information.
- Predeclared train ablations, referenced by names in `FEATS`: `no_dynamics` removes `dm1,dm10,dm60,dm100,dm300,tsl,lastdir,lastdir_tsl`; `no_micro` removes `half,qi_f1s,sp2,lbq,laq,v1s`; `no_queue` removes `qi,qi3,qi_sp2,qi2,qid,ni,lbq,laq`; `no_slow` removes `f10s,dm10,dm60,f3s,tsl,dm300`; `core4` retains only `f100,f1s,ni,f300`; `lean8` retains only `qi,f100,f1s,dm1,qid,ni,f300,qi_f1s`. The HB1 all-features control is run in every selected window. There will be no reactive extra parameter family after two ablations fail the gate.
- Success criterion: advance an ablation only if it improves PnL by at least 1% over HB1 on **both** chronological train windows `[0,4800)` and `[4800,7200)` seconds. The frozen finalist must also beat HB1 on full train with no worse 20-minute-block minimum, sampled drawdown no more than 2 000, and penalty below 0.5% of PnL. One finalist plus the same current-environment HB1 baseline may then run once on validation `[7200,9600)`; promotion requires at least +1% PnL, penalty <0.5%, and sampled drawdown ≤2 000. Otherwise archive.
- Data and access: locked Round 1 CSV SHA-256 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`. Train window selection is development evidence. Historical full-tape access, including HB1 exposure, means validation is not certified unseen. The reserved test suffix is not opened.
- Protocol: native engine, competition latency/depth/risk settings, flat cold starts with market-prefix book reconstruction and EOF drain. The parent's existing harness uses the same settings and appends every attempted configuration to the experiment ledger. Formal finalist/control comparisons use `experiment.py run`; `pnl_se` is not treated as a significance test.

## 2. What works and how it works

Proposed, not yet verified:

- Inputs → existing L1/L2/order-count/flow/recent-mid features → identical fixed linear coefficients with a feature group removed → existing fair-value and passive LIMIT quotes → unchanged private-fill accounting and pending-cancel rules.
- Causality: no new labels, scaling or fit. The ablations only delete terms from the parent model. Features at a callback use snapshots and trades already delivered; no online update or future data is added.
- Exposure both sides with `ORDER_SIZE=200`, effective size capped at remaining room in the ±100 band, at most `MAX_ORDERS=5`, `MAX_DEPTH=2`. `OVERSUB=True` deliberately permits outstanding replacements while the fill guard limits worst-case inventory; unwind remains IOC one tick through the touch. These mechanisms are controls, not new ideas.
- Controls: the unmodified HB1 source is the sole baseline. Taking, pulling, queue-aware step-back, inventory target/skew and additional signals remain disabled. Existing failures in the parent and the separate short-bias experiment are reasons not to add those mechanisms here.
- Prediction metrics and naive predictor: not rerun because no fit/horizon/label changes; existing parent fit evidence is referenced, not claimed as new independent validation.
- Reusable parts: parent `research/harness.py`, frozen forecast and exact runner records. All sweep outcomes and failures remain linked from this report.
- Known limitations: one public tape, fixed coefficients containing the earlier fit window, end-of-window markout, and replacement races around the penalty-free inventory boundary. A local improvement does not establish private-round performance or statistical significance.

## 3. Results after running

**Rejected on train; decision: `archive`.** None of the six deletions improved PnL by at least 1% on both predeclared train windows. No finalist advanced to a formal full-train run, validation was not opened, and the production `strategies/hybrid_market_maker.py` remains unchanged.

### Evidence and reproducibility

- Control and development source: [`baseline.py`](baseline.py) and [`strategy.py`](strategy.py), both SHA-256 `02e34839cabde43c5d5984b17df5c84852a47a79201d1c01a8bf8018313d951e`, byte-identical to parent HB1. The hypothesis is registered as [`r1-20261107-152300z-hybrid-ablation-r1`](../hypotheses/r1-20261107-152300z-hybrid-ablation/r1.json); the unused HB1 control candidate is [`r1-20261107-152300z-hybrid-ablation-HB1`](../configs/r1-20261107-152300z-hybrid-ablation-HB1.json).
- Exact measured variants, masks, attribution, input and source hashes, all 14 outcomes and the derived comparison: [`run_ablation.py`](research/run_ablation.py), [`dev-v1.meta.json`](research/ledger/dev-v1.meta.json), [`dev-v1.jsonl`](research/ledger/dev-v1.jsonl), [`dev-v1.summary.json`](research/ledger/dev-v1.summary.json).
- Command: `uv run python experiments/r1-20261107-152300z-hybrid-ablation/research/run_ablation.py --out experiments/r1-20261107-152300z-hybrid-ablation/research/ledger/dev-v1.jsonl --workers 8`.
- Locked dataset `362e8208…`; both windows are inside train. All 14 jobs completed on `simulator._engine_native`, Python 3.13.9, with the parent harness's competition settings. The HB1 totals reproduce its previously reported development-window results (219 236 and 117 003). There were no run errors.
- The development harness did not calculate sampled drawdown. Formal runner drawdown/risk comparison was therefore not available, but no variant passed the PnL gate needed to advance. Penalties, fills, volumes, inventory, 20-minute blocks and runtime are retained in the raw ledger rather than omitted or inferred.

### Measurements

| Variant | Train `[0,4800)` PnL / Δ | Train `[4800,7200)` PnL / Δ | Volume, first / second | Penalty, first / second | Gate |
| --- | ---: | ---: | ---: | ---: | --- |
| HB1 control | 219 236 / — | 117 003 / — | 874 046 / 456 155 | 50 / 0 | reference |
| no_dynamics | 212 685 / −2.99% | 115 886 / −0.95% | 884 358 / 460 297 | 50 / 0 | reject |
| no_micro | 223 052 / **+1.74%** | 115 600 / **−1.20%** | 907 726 / 471 357 | 50 / 0 | reject |
| no_queue | 192 812 / −12.05% | 101 303 / −13.42% | 1 010 566 / 527 489 | 50 / 0 | reject |
| no_slow | 217 220 / −0.92% | 116 692 / −0.27% | 878 708 / 461 071 | 50 / 0 | reject |
| core4 | 211 627 / −3.47% | 116 925 / −0.07% | 867 637 / 451 617 | 50 / 0 | reject |
| lean8 | 218 511 / −0.33% | 117 018 / +0.01% | 875 524 / 458 853 | 0 / 0 | reject |

The complete fills, ending inventory and block records are in the raw/summary JSON. No validation or formal candidate deltas are claimed.

### Interpretation and decision

- **Observed:** deleting queue terms caused the largest loss on both windows while increasing traded volume by roughly 16%. Queue information is not redundant with the separate queue-mm fair-value adjustment. Deleting dynamics, slow terms or most features also reduced PnL. `no_micro` helped the first window but reversed on the second, so it failed the required consistency check. `lean8` was nearly PnL-neutral, not an improvement.
- **Possible explanation, not independently tested:** weak forecast terms may provide useful regime-dependent quote timing rather than mere overfit noise. The mixed `no_micro` result is not evidence of a stable tradeoff and was not followed by another tuning round.
- **Decision:** `archive` under the pre-registered criterion. Nothing is promoted and no submission was made. The exact masks remain available as negative controls; the separate short-bias result is not used as justification for new exposure.
- **Limits:** this is one public tape with prior access; the first window includes the original model-fit interval. No new fit or prediction metric was performed. Differences between independently reset windows should not be summed into a continuous full-train result.
- **Next viable question, not attempted:** whether a separately registered, genuinely out-of-sample refit has a consistent execution benefit on new data. This experiment does not claim evidence for that refit and does not turn `lean8` into a winner.

### Progress attempts

| UTC / run / commit | Member / model / effort | What was tried | Result / lesson |
| --- | --- | --- | --- |
| 2026-11-07 15:23 / `acc12db` | Padias / `kimi` / `max` | Registered HB1 feature-group-removal hypothesis and chronological gate | No economic measurement at registration. |
| 2026-11-07 15:30 / `dev-v1` on `4f63464` | Padias / `kimi` / `max` | Six predeclared coefficient deletions versus byte-identical HB1 on two train windows | 14/14 native runs completed; all six variants failed the +1% two-window gate; archive. |
