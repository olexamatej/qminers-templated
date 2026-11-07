# DeepLOB-lite implementation result

## Implemented

A usable, trained DeepLOB-lite artifact now exists at
`/tmp/pi-deep-lane/strategy_work/deeplob_lite.py`. Frozen weights and train-only
normalization are embedded in that file; offline-only PyTorch fitting is in
`/tmp/pi-deep-lane/research/train_deeplob.py`. The standalone model artifact is
`/tmp/pi-deep-lane/research/artifacts/deeplob_lite_model.json` and detailed
metrics are in `/tmp/pi-deep-lane/research/artifacts/metrics.json`.

The strategy is a concrete no-argument `DeepLOBLiteStrategy(BaseStrategy)` with
standard-library-only inference, real spatial ladder convolutions, temporal
1/3/5 Inception branches, and no LSTM. It does not claim to reproduce the full
paper. Model input is channel × time × price level = 4 × 16 × 3. Exact trainable
parameter count is **2,211**. Three genuinely occupied distinct levels per side
are required; invalid or thin books clear history and produce neutral behavior.
Own orders are excluded before deterministic equal-price volume aggregation.

Decision and label horizon is **100 ms**, fixed before fitting. Labels use the
first valid mid at/after the target, allow at most 100 ms additional delay, clip
mid-return to [-4,+4] native ticks, and use a **train-only** deadband of **0.25**
native tick. Mean/scale normalization is fitted on train only.

The trained model does **not** establish a robust predictive signal. The
negative development diagnostic is preserved, not tuned away. Execution remains
passive one-lot quoting at the exogenous market touch, directional only above
predeclared confidence 0.40, with optional inventory-reducing passive exits and
an inventory cap of **8** (below official 100). There are no guaranteed-fill or
profitability assumptions.

## Evidence labels

- **[Observed development data]** All 80,000 allowed native rows produced zero
  ten-level joint-depth observations. Maximum observed side depth was five, but
  no snapshot had five on both sides; joint three-level snapshots numbered
  41,330. This motivated the three-level architecture rather than padding or
  inventing levels.
- **[Observed fit diagnostic]** 1,232 valid-depth decision anchors, 159 with a
  full 16-frame history, 142 resolved examples, 17 expired labels, and **74
  train / 68 validation** examples. Train class counts down/flat/up are
  **5/66/3**; validation supports are **1/64/3**.
- **[Observed negative result]** Validation accuracy **0.720588** versus
  train-majority no-signal control **0.941176**; return MSE **0.0640930178**
  versus train-mean control **0.0265140936**. Model macro recall is 0.689236;
  `p_up-p_down` correlation with horizon mid-return is 0.205781.
- **[Implemented and tested]** Official no-argument dynamic loading, insufficient
  depth neutrality, own-order exclusion and equal-price aggregation,
  channel/time/level layout, deterministic frozen inference, same-input Torch
  parity, horizon/no-lookahead labels, split purge, and train-only normalization.
- **[Observed native tiny CSV]** A quote sent at 1.500000 s is not active at
  1.504000 s; native acceptance and public own-order visibility occur at
  1.505000 s, exactly the configured **5 ms** later. A one-lot LIMIT bid rests
  passively with zero fabricated fills.
- **[Source behavior, verified in tests]** Own orders are present in the public
  feed but are filtered by `owner == "user"` for model features.
- **[Research caveat]** Metrics are development-only prediction diagnostics,
  not transaction-cost-blind profits. Parent integration/national replay and
  all withheld-final selection remain outside this run.

## Chronological split and non-leakage

The only fitting/validation source was
`/home/metju/qminers-templated/data/development-prefix.csv`, SHA-256
`adeba4cb98f6e577b56c579a0eee0d25ecc6a63bd0250d0a40f5c648b5bebd22`.

- Native rows **1–60,000**: train; labels cannot cross row 60,000.
- Native rows **60,001–80,000**: validation; labels cannot cross row 80,000.
- Native rows **80,001–100,000**: withheld final segment; **never replayed or
  used**.

The collector uses `islice(iter_backtest(...), 80_000)` to stop consumption at
row 80,000. Full details, including why validation history may span the train
boundary while its decision/label may not, are in `research/README.md`.

Training was deterministic float64 CPU with seed 1729, 60 fixed epochs,
batch 128, AdamW lr 0.003, weight decay 0.0001, and balanced class weights
computed from train counts. There was no validation checkpoint selection or
profit-based meta-selection.

## Model identity and output diagnostics

Frozen canonical parameters SHA-256:

```
a037aa7b87f38fa63165384339b0358b58fc28779e95b254ad51ef7864eb85aa
```

Same small fixed normalized input, native versus PyTorch maximum absolute logit
error:

- **before training:** `1.3877787807814457e-17`;
- **post-export frozen model:** `4.440892098500626e-16`.

Both are below 1e-5. Independent native recomputation of the exported expected
logits is exact (`0.0` maximum error) and repeated calls are equal.

Validation confusion, actual rows down/flat/up × predicted columns down/flat/up:

```
[[1, 0, 0],
 [13, 47, 4],
 [0, 2, 1]]
```

Model precision/recall/support:

```
down: 0.0714285714 / 1.0000000000 / 1
flat: 0.9591836735 / 0.7343750000 / 64
up:   0.2000000000 / 0.3333333333 / 3
```

The declared no-signal control is the constant train-majority class and
constant train-mean return, not a zero classifier with unknown labels.

## Manifest and SHA-256

```
95b2a6148e2d26c9f30241974271fe7dafe0b83414fa3f5a78696ed4e3145da7  /tmp/pi-deep-lane/strategy_work/deeplob_lite.py
9dc113196d8dc6e2ee617874ec64a929d9df251e95ded42e073f6ebe965c6afb  /tmp/pi-deep-lane/research/train_deeplob.py
c8324b1e03dd3f99a98dc8ddbcc788acb11af96c4604f0517c43a1111e842c85  /tmp/pi-deep-lane/tests/test_deeplob_lite.py
2817c9b1a1089161ebfe78a013c91a76fbf34c1e5fdbd07718b1bcc6d9ea62fa  /tmp/pi-deep-lane/research/README.md
6d66ac78acad4e0a5140964f5f80c0d50ccca50584c5cb9b936bc63959627a53  /tmp/pi-deep-lane/research/artifacts/deeplob_lite_model.json
d24ddfe4a41286c520bcba24a5f1665148e9b13d4934eef7e48d147d6f398cb5  /tmp/pi-deep-lane/research/artifacts/metrics.json
```

The deployable strategy is **106,163 bytes**, under the 1 MiB limit. AST import
inspection found only `math`, `simulator.models`, and `simulator.strategy`: no
Torch, file, or network dependency in inference.

## Commands run and results

From `/tmp/pi-deep-lane`:

```bash
/tmp/pi-deep-lane/.venv/bin/python -m unittest tests.test_deeplob_lite -v
```

Result: **10 tests OK; 1 Torch test intentionally skipped** because native lane
has no Torch dependency.

```bash
PYTHONPATH=/tmp/pi-deep-lane /home/metju/.local/bin/uv run --no-project \
  --python /tmp/pi-deep-lane/.venv/bin/python \
  --index https://download.pytorch.org/whl/cpu \
  --index-strategy unsafe-best-match \
  --with 'torch==2.9.1+cpu' --with pydantic \
  python -m unittest tests.test_deeplob_lite -v
```

Result: **10 tests OK**, including native/PyTorch parity with Torch 2.9.1+cpu.
The isolated uv invocation did not install Torch into parent `.venv` or modify
`pyproject.toml`.

The same uv command ending with
`python -u /tmp/pi-deep-lane/research/train_deeplob.py` completed deterministic
fitting/export, yielded the metrics/counts above, verified report horizon is
100 ms, rejected any later-row observation, and wrote the manifest artifacts.
The post-parity frozen model was loaded again through the official dynamic
loader/test suite before handoff.

## Open caveats and handoff

The small, imbalanced fit and validation losing to controls are substantive
negative evidence; promotion should not treat the artifact as a demonstrated
contribution. Low-confidence/neutral and thin-book behavior is deliberately
preserved. Full integrated native-prefix strategy smoke, national replay,
private final segment, and final selection are parent-owned and were not run.
No push, publish, upload, PR, `simulator.submit_strategy`, shared-file edit, or
commit was performed. Existing unrelated staged/unmerged source work was not
touched; this worker staged no files.

```acceptance-report
{
  "criteriaSatisfied": [
    {
      "id": "criterion-1",
      "status": "satisfied",
      "evidence": "Implemented the trained pure-native DeepLOB-lite, offline helper, frozen artifacts, tests, and report only in the lane-owned paths; withheld final rows and publication/submission were not used."
    },
    {
      "id": "criterion-2",
      "status": "satisfied",
      "evidence": "Ten tests pass in isolated Torch and native passes with the one Torch test skipped; exact hashes, 74/68 fit counts, parity, 100 ms native latency test, and negative validation metrics are recorded here and in artifacts/metrics.json."
    }
  ],
  "changedFiles": [
    "/tmp/pi-deep-lane/strategy_work/deeplob_lite.py",
    "/tmp/pi-deep-lane/research/train_deeplob.py",
    "/tmp/pi-deep-lane/tests/test_deeplob_lite.py",
    "/tmp/pi-deep-lane/research/README.md",
    "/tmp/pi-deep-lane/research/artifacts/deeplob_lite_model.json",
    "/tmp/pi-deep-lane/research/artifacts/metrics.json",
    "/tmp/pi-deep-lane/research/agent-result.md"
  ],
  "testsAddedOrUpdated": [
    "/tmp/pi-deep-lane/tests/test_deeplob_lite.py"
  ],
  "commandsRun": [
    {
      "command": "uv isolated Torch 2.9.1+cpu: python -u /tmp/pi-deep-lane/research/train_deeplob.py",
      "result": "passed",
      "summary": "Deterministic train-only fit and export; 74 train/68 validation; post-export parity 4.440892098500626e-16."
    },
    {
      "command": "/tmp/pi-deep-lane/.venv/bin/python -m unittest tests.test_deeplob_lite -v",
      "result": "passed",
      "summary": "10 tests OK, one intentionally skipped Torch-only parity test."
    },
    {
      "command": "PYTHONPATH=/tmp/pi-deep-lane uv isolated Torch 2.9.1+cpu: python -m unittest tests.test_deeplob_lite -v",
      "result": "passed",
      "summary": "All 10 tests OK including parity, loader, causal labels, own filtering, and native 5 ms CSV execution."
    },
    {
      "command": "Standalone frozen-artifact SHA, AST import, native expected-logit, and determinism check",
      "result": "passed",
      "summary": "2211 parameters; 106163 bytes; exact expected logits; canonical parameters SHA a037aa7b87f38fa63165384339b0358b58fc28779e95b254ad51ef7864eb85aa."
    }
  ],
  "validationOutput": [
    "Native: Ran 10 tests, OK (skipped=1).",
    "Isolated Torch: Ran 10 tests, OK.",
    "Model accuracy 0.720588 versus no-signal 0.941176; model MSE 0.0640930178 versus no-signal 0.0265140936; negative result retained.",
    "No observations from rows 80001–100000."
  ],
  "residualRisks": [
    "Only 74 train and 68 validation examples with severe class imbalance; the model underperforms controls on accuracy and MSE and is not a demonstrated useful signal.",
    "Parent-owned integrated national replay and full-prefix strategy smoke were intentionally not run in this worker.",
    "Withheld private final performance remains unknown and was not measured."
  ],
  "noStagedFiles": true,
  "diffSummary": "Lane-only trained 2211-parameter spatial-convolution/temporal-Inception strategy with embedded frozen weights, deterministic fitting/export artifacts, ten contract/causality/execution tests, and explicitly negative development diagnostics.",
  "reviewFindings": [
    "No implementation/test blockers found in owned files. Negative predictive performance is retained as evidence rather than presented as profitability."
  ],
  "manualNotes": "No git add, commit, push, publish, PR, or submission was performed. The authoritative handoff is /tmp/pi-deep-lane/research/agent-result.md. Pre-existing unrelated staged/unmerged source changes were left untouched; no files were staged by this worker."
}
```
