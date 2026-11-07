# Zx8 — winsorized fit target on original HB8 features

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
| ID / round | r2-20261107-212912z-zx8-winsor-target / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-212912z-zx8-winsor-target |
| Parent | Original HB8; [Zx7 rejection](../r2-20261107-211854z-zx7-flow-ewma/README.md) prevents inheriting normalization |
| Baseline | Frozen HB8 e1cfb6f5…c257 and raw-target Zx5 fit recipe as isolated ablation |

## 1. Hypothesis

Bounded offline targets reduce sensitivity to rare jumps, improving net IOC fill markout and trading. One policy/model intervention: clip raw fit label to[-4.5,+4.5] ticks before prefix-only demeaning. Original 25+105 features, no normalization, no Huber loss or sweep, U_MIX.5 and online/execution unchanged. The plan's Zx7 parent is replaced by the last supported original feature contract because normalization was rejected; raw refit is a rejected ablation control, not promotion.

Criterion locked before measurement: versus fixed HB8, >=1% total PnL, >=4/5 positive paired deltas, no greater penalty or worse worst fold; drawdown deterioration>5% is risk tradeoff. Same paired/risk gates versus raw fit, with minimum delta .01*abs(raw PnL). Additional mechanism gate: higher aggregate volume-weighted net IOC1s markout versus raw; each batch needs>=20 matured IOC matches and>=1000 matured IOC lots. Missing/insufficient fills=inconclusive. Budget four remote five-fold batches: fixed observer-off, fixed observer-on, raw fit, clipped fit. No optional variants. All attempts retained.

R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 locked train[67,3600000000)us; expanding5/.375, extra embargo0, whole-prefix feature history and activation+1s endpoint via Fold.training_mask. Prefix only transforms; strategy/account/online state reset each fold, market book reconstructed without callbacks. T1 not evaluated. Public tape exposed, no validation/test/submission.

## 2. What works and how

Proposed explicit hb8-winsor-v1: share complete Zx5 fit, preserve raw labels in cache, clip eligible y only at fit time, save clipped count, raw/fit means and training diagnostics on raw and clipped labels. Score observer retains unclipped labels/MSE/tails, never applies fit clipping to evaluation targets. No model fitted on changed units with old coefficients.

Evaluator-only ExecutionObserver extension reports signed net fill markout side*(last valid market-only mid at fill_time+1s - fill_price), event- and lot-weighted, by submission type IOC/LIMIT. LIMIT is not assumed passive. Include all same-timestamp market callbacks before maturing strictly after endpoint. No second spread subtraction. EOF incomplete labels excluded and counted, no fold carryover. Missing prices/mids explicitly unavailable. Original order/private digests remain; control batch includes five-fold off/on result/PnL verification; two additional frozen first-score-window diagnostic replays verify order/trade logs byte-for-byte. Synthetic native/reference order traces also verify instrumentation does not affect policy. This diagnostic addition does not itself claim alpha.

## 3. Actual results

**NEPOTVRDENÉ / not run.** Decision pending. Useful rejected mechanisms remain behind explicit recipes. Original HB8 stays parent unless the complete criterion passes.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T21:29:12.949410+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |

Premeasurement technical budget clarification: four five-fold economic batches plus two frozen first-score-window off/on full-log diagnostic replays on the identical score interval; no expanded market window or policy tuning.
