# r0-20261107-120000z-deeplob-lite — Small spatial/temporal LOB predictor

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
| ID / round / author | r0-20261107-120000z-deeplob-lite / playground / coding agent |
| Branch | `experiments/r0-20261107-120000z-deeplob-lite` |
| State / decision | planned / pending; implementation delegated but not yet delivered |
| Created / updated | 2026-11-07T12:00:00Z |
| Parent and sources | DeepLOB architecture inspiration only, not a claimed exact paper reproduction; native individual-order public feed; no imported learned weights claimed to be valid for this anonymized instrument. |
| Baseline | Naive majority/last-label and zero-direction prediction; matched prediction-off passive execution and no-trade. |
| Experiment / promoted code | `strategy.py` on branch / none |

## 1. Hypothesis

If a small spatial-price-ladder convolution followed by temporal/Inception-inspired features detects a causal direction signal, it should outperform a naive classifier on a predeclared chronological validation split; passive prediction-guided quoting should then improve native PnL over prediction-off execution and no-trade without penalty.

- Target: next midpoint change at a fixed 50 ms forward horizon (negative/flat/positive 3 classes), computed using only observed midpoints at those timestamps; labels purged when their 50 ms horizon crosses a training boundary. Features are at the current public callback, so outbound orders cannot change flow before the 5 ms activation delay.
- Architecture: genuine small learned spatial convolution over bid/ask order **price levels**, followed by temporal convolution/Inception-like feature extraction. Not an MLP merely relabeled DeepLOB; no assertion of exact DeepLOB or LSTM reproduction. Target parameter ceiling 100000; exact architecture/count/seed recorded.
- Input: deterministic aggregate public volume at each price (not one order ID per price), 10 levels each side, normalized using training data only. Separate cumulative volumes by queue order only if the architecture uses them consistently. If there are insufficient distinct occupied price levels, do not invent market depth: neutral/no-trade fallback.
- Training data only on a disclosed prefix of bundled public sample, current local `data/development-prefix.csv` (100000 rows). No final sample segment needed to develop/validate the prototype; any existing full-tape prior access in the repository prevents a fresh holdout claim.
- Chronological training/validation and warmup from original-book prefixes are required. Scalers, architecture, balanced objective, epochs, patience and hyperparameter search capped/frozen before reporting validation. Weight normalization must come only from train rows and stable non-zero scales.
- Success: multi-class validation macro-F1/accuracy above majority and corresponding per-class recall/diagnostics; trading PnL delta positive against prediction-off and no-trade with zero penalty. A nonempty model with bad/biased direction classes or no fills is archived. If inference cannot reproduce offline PyTorch from identical feature tensors in pure standard Python (absolute diff at most 1e-5), integration fails before economic evaluation.
- Submission: single file, no-arg BaseStrategy, no file/network/torch dependency in inference, bounded state/work, explicit own-order and remaining-order filters. Pure offline helper scripts may import torch/numpy but can't be part of a valid standalone submission path.

## 2. Mechanism

**Proposed; no implementation accepted yet.**

- Observe only the current public book, exclude `owner='user'`, sorted bid descending / ask ascending, join levels into a causally consistent 10-level window, window normalization fit once from train data. No same-event future private fill can contribute to the signal that caused it.
- Embed weights, shapes, normalizers and feature configuration in the final frozen strategy; implement convolution kernel-index/padding equivalence explicitly, not by intuition. Empty/short/zero-variance input returns neutral. Confidence thresholds remain fixed (no validation sweep unless newly declared) and gates passive LIMIT orders; inventory from private fills exactly once, capped strictly below penalty zone, including pending/reserved orders.
- Passive quotation price, expected forward horizon, 100 ms refresh and stale-cancel handling are recorded from actual delivered code before run. Spread/queue/latency/native markout are simulated rather than interpreted away as prediction accuracy.
- Tests: insufficient depth neutrality, own order exclusion, repeated aggregation, no future-window labels/aligned scaler, no stale fills/can't cancel ledger errors, native action 5 ms delay, no-arg official file loader. PyTorch versus exported-reference forward uses the same small test tensor. Prediction score requires per-class accuracy/F1/confusion and class/sample counts, not a profitable-looking fabricated win rate.

## 3. Results after running

**not run. Worker produced no usable artifacts in its original runs; resumed work is not a valid result.**

| Dataset/run | Naive / no-trade | Prediction-off | DeepLOB-lite | Δ PnL | Penalty | Class metric / count | Runtime |
| --- | --- | --- | --- | --- | --- | --- | --- |
| chronological development validation | not run | not run | not run | — | — | not run | — |
| reserved final | not run | not run | not run | — | — | not run | — |

- Reproduction: code/model hashes, parameter count, offline train command, chronological samples/label purges, dependency lock/versions, exact native source snapshot, training/validation outputs and native execution summaries in `runs/<id>/`.
- Conclusion: **pending**. The architecture may not fit this instrument or sparse sample; neutral fallback must not be passed off as a trained prediction improvement. No final holdout or upload/publication authorization is inferred.
