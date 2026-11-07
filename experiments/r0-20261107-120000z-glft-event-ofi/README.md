# r0-20261107-120000z-glft-event-ofi — Exposure-calibrated GLFT + L1 OFI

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
| ID / round / author | r0-20261107-120000z-glft-event-ofi / playground / coding agent |
| Branch | `experiments/r0-20261107-120000z-glft-event-ofi` |
| State / decision | planned / pending |
| Created / updated | 2026-11-07T12:00:00Z |
| Parent and sources | Native prototype `strategies/glft_ofi.py`, commit `92cadcf`; standard L1 OFI hypothesis [parent](../r0-20261107-114338z-l1-ofi/README.md); [lifecycle evidence](../r0-20261107-114016z-order-lifecycle/README.md); local [validation harness](../r0-20261107-114016z-validation-harness/harness.py). Original models in `/home/metju/my-quant/training/as_model.py` are a different simulator and are not Arena evidence. |
| Baseline | No-trade snapshot plus matched same-maker with OFI weight zero; all other settings identical. Existing starter trend follower is an auxiliary control only, not evidence of a clean maker baseline. |
| Experiment / promoted code | `strategy.py` on branch / none |

## 1. Hypothesis

If fill arrivals are fitted using **actual resting exposure**, and bounded public-book OFI shifts the reservation price, then the passive strategy should earn positive PnL versus no-trade on predeclared development validation windows, without inventory-penalty breaches. The signal should also outperform the explicitly matched OFI-off ablation when there are enough fills; otherwise signal benefit is inconclusive.

- Prediction: stochastic order-arrival intensity `A exp(-k*d)` from completed resting-order exposure/fill bins; microprice volatility per second; no future-midprice object-label prediction.
- Main change: causal MLE (`sum(exposure*intensity)=observed fills` jointly with weighted distance score) plus top-of-book public OFI, not the algebraic ask-sign error retained in the original research proposals.
- Fixed risk/calibration settings before formal split: `gamma=0.02`, rolling `60s`, inventory cap 20, three price levels, quantity 1/lot/order, initial `A=.15,k=1.5`, OFI half-life proxy multiplier `.9`, shift weight `.5`, requote `100ms`. These are risk/design settings, not calibrated statistical evidence. No terminal-liquidation or known-final-horizon assumption.
- Success: aggregate positive PnL delta over no-trade in both formally registrable validation windows, zero penalty, matched OFI-on − OFI-off delta positive where >=10 completed trades; fit must either identify or explicitly fall back to frozen defaults. Sparse/no-trade outcomes are archived, not promoted. Report PnL/SE, volume, fill counts, final inventory and abs q95; no claim that PnL SE proves significance. No parameter search after seeing validation.
- Data/protocol: existing local `data/sample.csv` derives from the organizer-bundled `sample.csv.gz`, complete provenance/hash to be recorded. Train 0–40%, validation 40–60% and 60–80% by event time, with non-empty original-book warmup and no trading during warmup. Recalibrate/reuse only train data before freezing the candidate; 80–100% is reserved and **not run** by this experiment. The existing shared harness and its split rules apply; isolated-window PnL is not a continuous-live evaluation. Public sample data already have prior aggregate exposure in this repository, so no unseen claim.
- An **earlier unregistered development smoke** already ran the prototype over an arbitrary first-100000-row prefix before the local experiment workflow was read. It produced GLFT 51 (70 fills), no-trade 0, starter trend −531. These are disclosed smoke results, not independent validation or a final holdout. The current registration starts a new formal measurement protocol rather than relabeling old results.

## 2. Mechanism

**Proposed; basic code paths tested, economic mechanism not yet validated by the formal split.**

For each event, use only market-owned public orders and aggregate where L2 features need levels. Ask OFI uses `+previous_queue` when the best ask moves up and `−current_queue` when it moves down. Trade flow stays a separate diagnostic; it is not added to book-event OFI. Own orders never contaminate features.

Private ACCEPTED starts a quote's exposure, each private/market update accrues elapsed seconds, and terminal CANCELED/FILLED/REJECTED stops exposure. Only actual private fills add arrivals. Exposure-correct Poisson NLL uses Newton `H^-1(-g)` with bounded exponent/step, finite/positive Hessian determinant and explicit unidentified fallback. Constant-distance data must remain unidentified. Correct private ledger, cancel/reject handling and private per-match quantities take priority over profit.

Risk follows a rolling-horizon finite-inventory approximation: `reservation=microprice − position*gamma*variance_rate*60 + clipped(OFI)`; spread includes `gamma*variance*60 + (2/gamma)*log(1+gamma/k)`. Three passive one-lot LIMIT levels, desired-order cancellation before replacement, and position plus same-side working quantity checked against cap 20. Actual cash/inventory are native per-match results; no assumed spread capture, fabricated fees or terminal liquidation.

Verification already available: `/home/metju/qminers-templated/tests/test_glft_ofi.py`, 11 method tests plus 3 pre-existing upload control tests passing on the prototype, including a real native replay with 10 lots of queue priority ahead and one actual sell at 102. Formal harness runs and controlled ablation are not run yet.

## 3. Results after running

**not run under the formal split.** Only the intentional unregistered prefix smoke disclosed above exists; it does not satisfy this criterion.

| Window/run | No-trade | Matched OFI-off | Candidate | Δ candidate−no-trade | Δ OFI | Penalty | Fills / inventory |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 40–60% | not run | not run | not run | — | — | — | — |
| 60–80% | not run | not run | not run | — | — | — | — |
| reserved 80–100% | not run | not run | not run | — | — | — | — |

- Reproduction: immutable `runs/<id>/` source/data hashes, exact command, settings, runtime and original result files required for candidate and each baseline.
- Conclusion: **pending**. Do not promote based on the unregistered prefix or on higher PnL with a materially different execution/risk policy.
- Limitations: low event/fill counts, nonstationary intensity and unknown sample provenance can make the fit useless; fixed gamma/cap are not learned from evidence; OFI ablation is essential. Do not open reserved final during development/selection.
