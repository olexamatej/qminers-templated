# r1-20261107-152300z-hybrid-ablation — Subtractive ablation of the HB1 forecast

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
| ID / round | r1-20261107-152300z-hybrid-ablation / Round 1 |
| Member / model / reasoning effort | Padias / `kimi` / `max` (from live `PI_MODEL` / `PI_REASONING_LEVEL`) |
| Branch | `experiments/r1-20261107-152300z-hybrid-ablation` |
| Created / updated | 2026-11-07 15:23 UTC |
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

Not run. Registration, hypothesis and candidate/source hashes are prerequisites for measurement.

### Progress attempts

| UTC / run / commit | Member / model / effort | What was tried | Result / lesson |
| --- | --- | --- | --- |
| 2026-11-07 15:23 / not run | Padias / `kimi` / `max` | Registered HB1 feature-group-removal hypothesis and chronological gate | No economic measurement yet. |
