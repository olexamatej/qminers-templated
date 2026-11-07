# Zx11 — seven online tail-calibration buckets

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T221024249272Z-6b9b043aabd7](../runs/20261107T221024249272Z-6b9b043aabd7/outcome.json) | r2-20261107-220727z-zx11-tail-buckets-Zx11-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T221044117454Z-7c52e55eac2f](../runs/20261107T221044117454Z-7c52e55eac2f/outcome.json) | r2-20261107-220727z-zx11-tail-buckets-Zx11-buckets | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 10017 | 42094 | 250 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2003.4 | 267.12 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11213.0; F2: -26440.0; F3: -9548.0; F4: 13962.0; F5: 20830.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-220727z-zx11-tail-buckets / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Branch | experiments/r2-20261107-220727z-zx11-tail-buckets |
| Parent | Original HB8; Zx10 saturation rejected in all five folds |
| Baseline | Frozen HB8 e1cfb6f5…c257, fresh compatible remote control |

## 1. Hypothesis

Replace only the scalar take calibration with a signed piecewise estimate after sufficient causal support. Keep fixed original experts/features, raw passive shift, all sizing/risk, and take hurdle0.9. No parameter sweep or composition. Original source “Quantitative Strategy Architecture”/gpt-plan.md was not found in the user-suggested wiki; user explicitly authorized own definitions. The following seven buckets are this experiment's design, not recovered source facts; no missing reading list is invented.

Bounds in prediction ticks: (-inf,-1.5),[-1.5,-.9),[-.9,-.3),[-.3,.3),[.3,.9),[.9,1.5),[1.5,inf). Sample the first valid spread1 callback at least50ms after the preceding sample. Label is last valid market-only mid at t+1s minus mid(t), matured strictly after endpoint to include all same-timestamp rows; no activation offset is claimed for this target. No offline fit, no future initialization. Each bucket starts with an analytic zero-move prior of20 pseudo-observations; this is a conservative fixed prior, not an estimate from Round2. On each matured label increment n and update mean +=clip(label-mean,-4,+4)/(20+n). Retain raw label count/sum/squared-error diagnostics; innovation clipping does not rewrite evaluation labels.

Until n>=30 use the original scalar calibration exactly. Thereafter use ratio=max(0,min(1,sign(pred)*bucket_mean/abs(pred))), zero at pred0. This cannot reverse direction or amplify raw forecast. The existing CAL_RMIN=.3 and take hurdle .9 remain unchanged. Original scalar state keeps updating to supply sparse-bin fallback. Bucket state resets each fold. Counts/means and fallback/active uses are exposed through existing strategy stats, with300s progress snapshots and EOF pending-label counts.

Acceptance: aggregate PnL>=+1%, >=4/5 positive paired deltas, no higher penalty or lower worst fold; drawdown deterioration>5% is risk tradeoff. Mechanism also needs higher net IOC1s VW fill markout with>=20 matured matches/>=1000 lots per batch. Inadequate support means inconclusive. Budget two remote5-fold batches, no variants. The1000lot requirement is sample sufficiency, not statistical independence.

R2 SHA88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 train[67,3600000000)us, expanding5/.375, fixed original availability67us, embargo0. Fresh accounts/features/online state; prefix reconstructs market/FIFO without strategy callbacks. Public data exposed; T1 not evaluated. No validation/test, active changes or submission.

## 2. What works and how

Proposed PIECEWISE_CAL flag, exact original scalar fallback and original behavior when disabled. Test bin boundaries, warmup/fallback, strict maturity and same-timestamp labels, clipped innovations, sparse-bin behavior, reset/EOF, and disabled native order/trade replay equality. Existing unchanged evaluator observers measure fill markout and final strategy stats; no new evaluator feature or unregistered CLI flag.

## 3. Actual results

**Archive: registered take-quality and risk/consistency gates failed.** Registration was merged to main before implementation branch and measurement.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T22:07:27.291118+00:00 | LufyCZ / gpt-6-astra / xhigh | Preregistration | not run |

### Complete remote evidence

[Both complete five-fold runs](remote-runs.json), [comparison](compare.json), [remote provenance](remote-provenance.json). Exactly two economic batches, no failures/retries/sweeps. The unchanged observers were already verified in Zx10; all five fresh baseline result.json/pnl.csv files match that control despite the concurrent addition of another explicit fit recipe. No incompatible historical control was used for the comparison.

| Fold | Original PnL | Buckets PnL | Delta |
| --- | ---: | ---: | ---: |
| 1 | 11353.00 | 11213.00 | -140.00 |
| 2 | -25763.00 | -26440.00 | -677.00 |
| 3 | -8962.77 | -9548.00 | -585.23 |
| 4 | 11867.00 | 13962.00 | +2095.00 |
| 5 | 20830.00 | 20830.00 | +0.00 |

Aggregate10017 vs9324.23 (+7.43%), penalty250 vs437.77, worst fold-26440 vs-25763; max sampled fold drawdown42094 vs41813 (+0.67%). Only1/5 positive deltas,3 negative and1 equal. Net IOC1s VW markout drops0.935122->0.866054 tick (18003/16473 matured lots,306/266 matches). Adequate aggregate take counts; mechanism quality gate fails.

| Fold | Counts, bins0–6 | Final robust means, ticks | Active/fallback callbacks | EOF pending labels |
| --- | --- | --- | ---: | ---: |
| 1 | [42, 255, 1924, 3759, 1634, 92, 30] | [0.9841, -0.3955, -0.388, -0.0386, 0.3464, 0.8375, 0.8387] | 157610/5874 | 18 |
| 2 | [71, 171, 1550, 3417, 1483, 128, 28] | [-0.8744, -0.8563, -0.4031, -0.0172, 0.4402, 0.7222, 0.4619] | 157938/6484 | 18 |
| 3 | [63, 235, 1895, 3693, 1558, 147, 31] | [-0.1783, -0.5573, -0.292, -0.0154, 0.4114, 1.0505, 1.1553] | 158955/5691 | 19 |
| 4 | [21, 142, 1830, 4059, 1694, 179, 62] | [0.1098, -1.2134, -0.3338, -0.002, 0.4106, 0.6835, 0.9027] | 159619/5130 | 19 |
| 5 | [29, 157, 1827, 3879, 1841, 182, 80] | [0.2449, -0.7571, -0.3862, 0.0644, 0.4354, 0.5792, 0.22] | 159107/4779 | 19 |

Some extreme bins remain below30 even at EOF and correctly retain scalar fallback. Callback counts are not independent observations or executed orders.300s calibration history/raw prequential label error stays in each runner execution sidecar through strategy_stats; it is not duplicated here. All state and pending labels reset per fold.

Archive the mechanism; lower penalty and higher aggregate alone do not satisfy the predefined worst-fold,4/5 and net-take-markout gates. No sweep. Original HB8 remains the independent parent for Zx12 causal drift hurdle.

Checks:3 bucket tests native and3 Python reference, including disabled full order/trade replay equality; evaluator21. An initial extra check of a concurrently merged pytest-based fit adapter could not import pytest in the shared environment. Its failure log is preserved; an isolated uv pytest overlay then passed5 tests with2 existing opt-in tests skipped. No economic batch was repeated or selected after that tooling issue. New code does not invoke that adapter.

Batch wall times: hb8=18.28s, buckets=18.42s. No independent-market/private-profit claim, no active change or submission. T1 not evaluated.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07T22:12:36.118701+00:00 | LufyCZ / gpt-6-astra / xhigh | Two complete remote batches | Archive; take quality and worst-fold/consistency gates failed |
