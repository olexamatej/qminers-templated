# DeepLOB-lite: development-prefix implementation and negative diagnostic

## Scope and result

This lane contains a working native `BaseStrategy`, a deterministic offline
PyTorch fitting/export helper, frozen weights, and lane-local tests. **No files
were submitted, published, pushed, or copied into shared `strategies/`**. No
final-segment backtest was run.

**Hypothesis → mechanism → result:** spatial patterns in the visible order
ladder and short temporal patterns could predict the 100 ms midprice direction;
two spatial convolutions and temporal 1/3/5-step Inception branches were fitted
causally. The resulting validation classifier did **not** beat the declared
no-signal controls on accuracy or return MSE. Only 74 train and 68 validation
examples survived the strict depth/history protocol. This is a negative,
small-sample diagnostic, not evidence of a robust signal or valid profit.
Depth, warm-up, and low-confidence fallbacks remain neutral and passive quotes
remain inventory-bounded.

## Artifacts

- `strategy_work/deeplob_lite.py` — one no-argument, official `BaseStrategy`;
  embedded weights and normalization; standard-library forward inference.
- `research/train_deeplob.py` — native-prefix collector, chronological split,
  train-only preprocessing/label threshold, PyTorch twin, fitting, diagnostics,
  and deterministic export.
- `tests/test_deeplob_lite.py` — loader, depth/neutrality, own-order filtering,
  aggregation, tensor layout, deterministic frozen export, optional Torch parity,
  horizon labeling/no-lookahead, train-only normalization, and native CSV latency.
- `research/artifacts/deeplob_lite_model.json` — frozen parameter artifact,
  fixed normalized 4×16×3 input, and expected native logits.
- `research/artifacts/metrics.json` — exact protocol, fit counts, losses, parity,
  validation confusion/per-class metrics, controls, and return diagnostics.
- `research/agent-result.md` — run manifest and acceptance handoff.

The deployable file is 106,163 bytes. It imports neither `torch` nor file/network
modules. Its frozen-input native inference returns exactly the same values on
repeated calls.

## Model, horizon, and native data

This is **DeepLOB-lite**, explicitly not an exact full-paper reproduction and
**not an LSTM implementation**. Its 2,211 trainable parameters are:

1. input NCHW layout `4 × 16 × 3` (channel, time, price level);
2. valid spatial `Conv2d(4→12, (1,2))`, ReLU;
3. valid spatial `Conv2d(12→12, (1,2))`, ReLU, then mean over price;
4. parallel `Conv2d(12→8)` temporal branches with kernels 1, 3, and 5,
   center-cropped to 12 common times, concatenated to 24 channels, ReLU;
5. valid temporal `Conv2d(24→12, (3,1))`, ReLU, mean over time;
6. `Linear(12→3)` for down/flat/up. There is no recurrent layer.

The three levels are a deliberate response to the **observed** official public
feed on the allowed prefix: the largest observed count was five distinct prices
on a side, and no snapshot had five on both. The initial ten-level architecture
therefore had zero usable observations. Three levels preserve a genuine spatial
ladder with two valid convolutions, without padding or inventing levels. If
fewer than three distinct occupied prices exist on either side, or the book is
crossed, history is cleared and the strategy is neutral.

Channels are current-mid-relative bid prices, current-mid-relative ask prices,
`log1p` aggregated bid quantity, and `log1p` aggregated ask quantity. Bids are
sorted price-descending and asks price-ascending from joint BBO level lists.
Equal-price order quantities are summed deterministically. Orders with
`owner == "user"` are excluded before depth checks and features.

Decision anchors and labels use **100 ms** (`100_000 µs`), fixed before fitting.
A label is the first valid mid at or after `decision_time + 100 ms`, with a
maximum additional delay of 100 ms. Missing depth cannot supply a midpoint.
Returns use native integer price units (0.01 display-price units for this data),
are clipped to [-4,+4] for three-class assignment, and use a threshold selected
from train only:

```
deadband = min(2, max(0.25, (2/3) * quantile(abs(train_return), 2/3)))
```

The fitted deadband is 0.25 native tick. Mean/scale for each of the four channels
are estimated on train examples only; normalized values clip to [-6,6].

## Chronological protocol

Source: `/home/metju/qminers-templated/data/development-prefix.csv`  
Source SHA-256: `adeba4cb98f6e577b56c579a0eee0d25ecc6a63bd0250d0a40f5c648b5bebd22`  
Native `Time` is seconds and parsed by the official iterator to microseconds;
operations are native Insert/Cancel, B/A, integer quantity/price, G/F lifespan.

| Use | Native data rows, inclusive | Labels |
|---|---:|---|
| Fit | 1–60,000 | Must resolve by row 60,000 |
| Validation only | 60,001–80,000 | Must resolve by row 80,000 |
| Withheld private final | 80,001–100,000 | Never replayed or used |

`itertools.islice(ExchangeSimulator.iter_backtest(...), 80_000)` prevents the
collector from reading a market event beyond row 80,000. The offline collector
uses native matching/public snapshots and private engine seams only to stop the
prefix without creating a sliced data file; deployable inference uses public
callbacks only. Validation history may span the row-60,000 boundary, but its
decision and label must both be after it. A train decision cannot use a label
across that boundary.

Collection results: 80,000 source rows; 1,232 valid-depth decision anchors; 159
anchors with 16 frames; 142 resolved examples; 17 unresolved past the label
deadline; 38,670 insufficient-depth snapshots. Splits yielded **74 train / 68
validation**. Train class counts down/flat/up are **5 / 66 / 3**. Validation
supports are **1 / 64 / 3**, so minority-class scores are especially unstable.
The last replayed development timestamp was 230,830,967 µs.

Fitting used seed 1729, deterministic CPU float64 operations, one Torch thread,
60 fixed epochs, batch size 128, AdamW (`lr=0.003`, `weight_decay=0.0001`), and
balanced class weights computed from train counts. There was no validation-based
checkpoint selection, PnL objective, or profitable-parameter tuning. The
confidence threshold was fixed at 0.40.

## Prediction evidence (development validation only)

The declared no-signal control predicts the constant train-majority class
(`flat`) and constant train-mean return. Return MSE uses unclipped realized
100 ms midpoint change in squared native ticks. The model return estimate uses
train-only class conditional means and predicted probabilities.

| Metric | DeepLOB-lite | No-signal control |
|---|---:|---:|
| Accuracy | **0.720588** | **0.941176** |
| Macro recall over present classes | 0.689236 | 0.333333 |
| Return MSE | **0.0640930** | **0.0265141** |

Model `p_up - p_down` Pearson correlation with realized horizon return is
0.205781. This does not rescue the worse classification/MSE results given the
sample sizes and imbalance.

Actual-label rows × predicted down/flat/up columns, model:

```
[[ 1,  0,  0],
 [13, 47,  4],
 [ 0,  2,  1]]
```

Control confusion:

```
[[ 0,  1,  0],
 [ 0, 64,  0],
 [ 0,  3,  0]]
```

| Class | Model support | Precision | Recall | Control precision | Control recall |
|---|---:|---:|---:|---:|---:|
| down | 1 | 0.071429 | 1.000000 | undefined | 0.000000 |
| flat | 64 | 0.959184 | 0.734375 | 0.941176 | 1.000000 |
| up | 3 | 0.200000 | 0.333333 | undefined | 0.000000 |

These are diagnostics, **not transaction-cost-blind profitability results**. No
valid-profit claim is made. Passive execution still depends on actual queue,
price, time, and fills.

## Native prediction and execution

After 16 valid frames, non-flat class confidence below 0.40 or a flat maximum is
neutral/cancels working quotes. Otherwise up joins the exogenous market best
bid; down joins the exogenous market best ask. If long inventory exists during
an up decision, a passive ask can reduce it; the symmetric rule applies when
short. Quotes are one-lot `LIMIT` orders, at most one working order per side,
with cancellation/re-quote handling and reserved-working-quantity checks. The
inventory cap is **8**, below the official 100. No immediate fill is assumed.

Native/PyTorch parity was checked before fitting on the same fixed input:
maximum absolute logit error **1.3877787807814457e-17**. Post-export parity is
**4.440892098500626e-16**, below 1e-5. Frozen canonical parameters SHA-256:

```
a037aa7b87f38fa63165384339b0358b58fc28779e95b254ad51ef7864eb85aa
```

The native tiny-CSV test posts a known high-confidence up prediction at
1.500000 s and verifies no accepted user order is visible at 1.504000 s; native
activation and own-order public visibility occur at 1.505000 s, exactly 5 ms
later. The quote rests at the best bid, produces zero fabricated fills, and uses
`LIMIT` quantity one.

## Reproduction and validation

Run from `/tmp/pi-deep-lane`. Native tests use the existing lane venv, unchanged:

```bash
/tmp/pi-deep-lane/.venv/bin/python -m unittest tests.test_deeplob_lite -v
```

Observed: **10 tests OK; 1 Torch-parity test intentionally skipped**. No Torch
was installed into the parent `.venv`, and `pyproject.toml` was not changed.

Offline parity-inclusive tests use an isolated uv environment:

```bash
PYTHONPATH=/tmp/pi-deep-lane /home/metju/.local/bin/uv run --no-project \
  --python /tmp/pi-deep-lane/.venv/bin/python \
  --index https://download.pytorch.org/whl/cpu \
  --index-strategy unsafe-best-match \
  --with 'torch==2.9.1+cpu' --with pydantic \
  python -m unittest tests.test_deeplob_lite -v
```

Observed with Torch 2.9.1+cpu: **10 tests OK**. The same command with
`python -u /tmp/pi-deep-lane/research/train_deeplob.py` deterministically
rebuilds the model/metrics and replaces only the marked frozen-model block in
the lane-owned strategy. Training output reports the parity, counts, metrics,
weights SHA, strategy path, and artifact path.

Parent-owned integration, full native-prefix strategy smoke, final-segment
selection, and national replay are intentionally not performed here.
