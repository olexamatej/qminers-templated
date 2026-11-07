"""Offline fitting and export for DeepLOB-lite.

Fit/validation consume only native rows 1..80,000 of development-prefix.csv.
Rows 80,001..100,000 are not iterated.  The fixed protocol is declared here,
not selected from validation PnL.  Run with the lane root on PYTHONPATH and
PyTorch supplied through uv (see research/README.md); inference needs no torch.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import pprint
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulator.models import OrderBookSnapshot, Trade  # noqa: E402
from simulator.simulator import ExchangeSimulator, SimulationConfig  # noqa: E402
from simulator.strategy import BaseStrategy  # noqa: E402
from strategy_work.deeplob_lite import (  # noqa: E402
    _CHANNEL_COUNT,
    _HISTORY,
    _HORIZON_US,
    _LEVELS,
    _market_l2,
    _native_logits,
    _raw_frame,
)

try:
    import torch
    from torch import nn
    from torch.nn import functional as F
except ImportError:  # Native tests deliberately run in the torch-free lane venv.
    torch = None
    nn = None
    F = None


TRAIN_END_ROW = 60_000
VALIDATION_END_ROW = 80_000
SOURCE_ROW_COUNT = 100_000
LABEL_MAX_DELAY_US = _HORIZON_US
TICK_SIZE = 1.0
RETURN_CLIP_TICKS = 4.0
INITIAL_SEED = 1729
EPOCHS = 60
BATCH_SIZE = 128
LEARNING_RATE = 0.003
WEIGHT_DECAY = 0.0001
EXPECTED_DATA_SHA256 = "adeba4cb98f6e577b56c579a0eee0d25ecc6a63bd0250d0a40f5c648b5bebd22"


class ObservationCollector(BaseStrategy):
    """Reproduce strategy sampling while retaining only resolved causal labels."""

    def __init__(self):
        super().__init__()
        self.history = []
        self.next_decision_us = None
        self.pending = []
        self.examples = []
        self.source_row = 0
        self.decision_count = 0
        self.valid_decision_count = 0
        self.insufficient_depth_snapshots = 0
        self.past_deadline_count = 0

    def _label_pending(self, now, levels):
        current_mid = None
        if levels is not None:
            bids, asks = levels
            current_mid = (bids[0][0] + asks[0][0]) * 0.5
        still_pending = []
        for example in self.pending:
            if now > example["deadline_us"]:
                self.past_deadline_count += 1
                continue
            if now >= example["target_us"] and current_mid is not None:
                example["label_source_row"] = self.source_row
                example["label_timestamp_us"] = now
                example["future_mid"] = current_mid
                example["return_ticks"] = (
                    current_mid - example["decision_mid"]
                ) / TICK_SIZE
                self.examples.append(example)
                continue
            still_pending.append(example)
        self.pending = still_pending

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]):
        self.source_row += 1
        now = snapshot.timestamp_us
        levels = _market_l2(snapshot)
        self._label_pending(now, levels)
        if levels is None:
            self.insufficient_depth_snapshots += 1
            self.history = []
            self.next_decision_us = None
            return
        if self.next_decision_us is not None and now < self.next_decision_us:
            return
        self.next_decision_us = now + _HORIZON_US
        self.history.append(_raw_frame(levels))
        if len(self.history) > _HISTORY:
            del self.history[0]
        self.decision_count += 1
        if len(self.history) < _HISTORY:
            return
        self.valid_decision_count += 1
        bids, asks = levels
        self.pending.append({
            "decision_source_row": self.source_row,
            "decision_timestamp_us": now,
            "target_us": now + _HORIZON_US,
            "deadline_us": now + _HORIZON_US + LABEL_MAX_DELAY_US,
            "decision_mid": (bids[0][0] + asks[0][0]) * 0.5,
            "input": [
                [
                    [frame[channel][level] for level in range(_LEVELS)]
                    for frame in self.history
                ]
                for channel in range(_CHANNEL_COUNT)
            ],
        })


def collect_examples(csv_path):
    """Replay exactly the allowed prefix using the native matching/public feed."""
    collector = ObservationCollector()
    simulator = ExchangeSimulator(
        collector,
        SimulationConfig(
            order_accept_delay_ms=5,
            public_depth=20,
            max_position=100,
            max_potential_position=1000,
            position_breach_penalty_per_second=10_000.0,
            show_progress=False,
        ),
    )
    events = itertools.islice(
        ExchangeSimulator.iter_backtest(Path(csv_path)), VALIDATION_END_ROW
    )
    for event in events:
        simulator.current_ts_us = event.timestamp_us
        simulator._process_market_event(event)
        simulator._emit_public_snapshot()
    diagnostics = {
        "source_rows_replayed": collector.source_row,
        "decision_count": collector.decision_count,
        "history_length_decision_count": collector.valid_decision_count,
        "resolved_examples_all_prefix": len(collector.examples),
        "unresolved_examples": len(collector.pending),
        "past_label_deadline_count": collector.past_deadline_count,
        "insufficient_depth_snapshots": collector.insufficient_depth_snapshots,
        "last_replayed_timestamp_us": simulator.current_ts_us,
    }
    return collector.examples, diagnostics


def partition_examples(examples):
    """Chronological split with labels resolved no later than each boundary."""
    train = [
        item for item in examples
        if item["decision_source_row"] <= TRAIN_END_ROW
        and item["label_source_row"] <= TRAIN_END_ROW
    ]
    validation = [
        item for item in examples
        if TRAIN_END_ROW < item["decision_source_row"] <= VALIDATION_END_ROW
        and item["label_source_row"] <= VALIDATION_END_ROW
    ]
    return train, validation


def fit_normalization(train_examples):
    sums = [0.0] * _CHANNEL_COUNT
    squares = [0.0] * _CHANNEL_COUNT
    count = _HISTORY * _LEVELS * len(train_examples)
    if count == 0:
        raise ValueError("No train examples; preserve neutral fallback instead of fitting")
    for example in train_examples:
        for channel in range(_CHANNEL_COUNT):
            values = [value for row in example["input"][channel] for value in row]
            sums[channel] += sum(values)
            squares[channel] += sum(value * value for value in values)
    means = [value / count for value in sums]
    scales = [
        max(1e-6, math.sqrt(max(0.0, squares[channel] / count - means[channel] ** 2)))
        for channel in range(_CHANNEL_COUNT)
    ]
    return {"mean": means, "scale": scales}


def normalize_examples(examples, normalization):
    result = []
    for example in examples:
        channels = []
        for channel in range(_CHANNEL_COUNT):
            mean = normalization["mean"][channel]
            inverse_scale = 1.0 / normalization["scale"][channel]
            channels.append([
                [max(-6.0, min(6.0, (value - mean) * inverse_scale)) for value in row]
                for row in example["input"][channel]
            ])
        result.append(channels)
    return result


def quantile(values, probability):
    ordered = sorted(values)
    if not ordered:
        raise ValueError("quantile requires at least one value")
    index = max(0, min(len(ordered) - 1, math.ceil(probability * len(ordered)) - 1))
    return ordered[index]


def choose_label_threshold(train_examples):
    """Two-thirds of the train |return| 2/3-quantile, capped to two ticks."""
    absolute_returns = [abs(item["return_ticks"]) for item in train_examples]
    return min(2.0, max(0.25, (2.0 / 3.0) * quantile(absolute_returns, 2.0 / 3.0)))


def return_label(value, deadband):
    bounded = max(-RETURN_CLIP_TICKS, min(RETURN_CLIP_TICKS, value))
    if bounded < -deadband:
        return 0
    if bounded > deadband:
        return 2
    return 1


class DeepLOBLiteTorch(nn.Module if nn is not None else object):
    """PyTorch twin of _native_logits; explicitly no recurrent/LSTM layer."""

    def __init__(self):
        if nn is None:
            raise RuntimeError("Offline fitting requires uv --with torch")
        super().__init__()
        self.spatial1 = nn.Conv2d(4, 12, kernel_size=(1, 2))
        self.spatial2 = nn.Conv2d(12, 12, kernel_size=(1, 2))
        self.incept1 = nn.Conv2d(12, 8, kernel_size=(1, 1))
        self.incept3 = nn.Conv2d(12, 8, kernel_size=(3, 1))
        self.incept5 = nn.Conv2d(12, 8, kernel_size=(5, 1))
        self.temporal = nn.Conv2d(24, 12, kernel_size=(3, 1))
        self.head = nn.Linear(12, 3)

    def forward(self, x):
        x = F.relu(self.spatial1(x))
        x = F.relu(self.spatial2(x)).mean(dim=3, keepdim=True)
        branch1 = self.incept1(x)[:, :, 2:-2, :]
        branch3 = self.incept3(x)[:, :, 1:-1, :]
        branch5 = self.incept5(x)
        x = F.relu(torch.cat((branch1, branch3, branch5), dim=1))
        x = F.relu(self.temporal(x)).mean(dim=(2, 3))
        return self.head(x)


def export_parameters(model, normalization):
    exported = {}
    for name, tensor in model.state_dict().items():
        exported[name] = [float(value) for value in tensor.detach().cpu().reshape(-1).tolist()]
    exported["normalization.mean"] = [float(value) for value in normalization["mean"]]
    exported["normalization.scale"] = [float(value) for value in normalization["scale"]]
    return exported


def fixed_normalized_input():
    return [
        [
            [0.025 * ((channel + 1) * (time + 2) * (level + 3) % 41 - 20)
             for level in range(_LEVELS)]
            for time in range(_HISTORY)
        ]
        for channel in range(_CHANNEL_COUNT)
    ]


def parity(model, exported, normalized_input):
    model.eval()
    with torch.no_grad():
        reference = model(torch.tensor([normalized_input], dtype=torch.float64))[0].tolist()
    native = _native_logits(normalized_input, exported)
    error = max(abs(left - right) for left, right in zip(native, reference))
    return {"native": native, "torch": reference, "max_absolute_error": error}


def train_model(model, train_examples, labels, normalization):
    torch.set_num_threads(1)
    inputs = torch.tensor(normalize_examples(train_examples, normalization), dtype=torch.float64)
    targets = torch.tensor(labels, dtype=torch.long)
    counts = [targets.eq(index).sum().item() for index in range(3)]
    if min(counts) == 0:
        raise ValueError(f"Every class needs a train observation; counts={counts}")
    weights = torch.tensor(
        [len(labels) / (3.0 * count) for count in counts], dtype=torch.float64
    )
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=LEARNING_RATE, weight_decay=WEIGHT_DECAY
    )
    generator = torch.Generator().manual_seed(INITIAL_SEED + 1)
    losses = []
    model.train()
    for _epoch in range(EPOCHS):
        permutation = torch.randperm(len(labels), generator=generator)
        weighted_loss_sum = 0.0
        for start in range(0, len(labels), BATCH_SIZE):
            indices = permutation[start:start + BATCH_SIZE]
            optimizer.zero_grad(set_to_none=True)
            logits = model(inputs[indices])
            loss = F.cross_entropy(logits, targets[indices], weight=weights)
            loss.backward()
            optimizer.step()
            weighted_loss_sum += float(loss.detach()) * len(indices)
        losses.append(weighted_loss_sum / len(labels))
    return {"epoch_losses": losses, "class_counts": counts, "class_weights": weights.tolist()}


def probabilities(logits):
    largest = max(logits)
    exponentials = [math.exp(value - largest) for value in logits]
    denominator = sum(exponentials)
    return [value / denominator for value in exponentials]


def classification_metrics(true_labels, predicted_labels):
    confusion = [[0, 0, 0] for _ in range(3)]
    for actual, predicted in zip(true_labels, predicted_labels):
        confusion[actual][predicted] += 1
    per_class = []
    recalls = []
    for index, name in enumerate(("down", "flat", "up")):
        true_positive = confusion[index][index]
        support = sum(confusion[index])
        predicted_count = sum(row[index] for row in confusion)
        recall = true_positive / support if support else None
        precision = true_positive / predicted_count if predicted_count else None
        if recall is not None:
            recalls.append(recall)
        per_class.append({
            "class": name, "support": support, "precision": precision, "recall": recall,
        })
    return {
        "count": len(true_labels),
        "accuracy": sum(a == p for a, p in zip(true_labels, predicted_labels)) / len(true_labels),
        "macro_recall_over_present_classes": sum(recalls) / len(recalls),
        "confusion_actual_rows_predicted_columns_down_flat_up": confusion,
        "per_class": per_class,
    }


def pearson(left, right):
    if len(left) != len(right) or len(left) < 2:
        return None
    left_mean = sum(left) / len(left)
    right_mean = sum(right) / len(right)
    centered_left = [value - left_mean for value in left]
    centered_right = [value - right_mean for value in right]
    denominator = math.sqrt(
        sum(value * value for value in centered_left)
        * sum(value * value for value in centered_right)
    )
    if denominator == 0:
        return None
    return sum(a * b for a, b in zip(centered_left, centered_right)) / denominator


def evaluate(model, exported, validation_examples, normalization, deadband, train_examples):
    inputs = normalize_examples(validation_examples, normalization)
    all_probabilities = []
    last_logits = None
    for normalized in inputs:
        # Native scoring here independently checks every exported validation output.
        last_logits = _native_logits(normalized, exported)
        all_probabilities.append(probabilities(last_logits))
    actual = [return_label(item["return_ticks"], deadband) for item in validation_examples]
    predicted = [max(range(3), key=lambda index: values[index]) for values in all_probabilities]
    majority = max(range(3), key=lambda index: sum(
        return_label(item["return_ticks"], deadband) == index for item in train_examples
    ))
    control_predicted = [majority] * len(actual)
    returns = [item["return_ticks"] for item in validation_examples]
    train_by_class = {index: [] for index in range(3)}
    for item in train_examples:
        train_by_class[return_label(item["return_ticks"], deadband)].append(item["return_ticks"])
    class_return_means = [sum(values) / len(values) for values in train_by_class.values()]
    return_estimates = [
        sum(values[index] * class_return_means[index] for index in range(3))
        for values in all_probabilities
    ]
    train_return_mean = sum(item["return_ticks"] for item in train_examples) / len(train_examples)
    control_estimates = [train_return_mean] * len(returns)
    scores = [values[2] - values[0] for values in all_probabilities]
    return {
        "model": classification_metrics(actual, predicted),
        "declared_no_signal_control": {
            "description": "constant train-majority class and constant train-mean return",
            "majority_class_down_flat_up": majority,
            **classification_metrics(actual, control_predicted),
            "return_mse_native_ticks_squared": sum(
                (estimate - actual_return) ** 2
                for estimate, actual_return in zip(control_estimates, returns)
            ) / len(returns),
        },
        "horizon_return_regression": {
            "target": "unclipped midpoint change over the 100 ms causal horizon, in native ticks",
            "model_mse_native_ticks_squared": sum(
                (estimate - actual_return) ** 2
                for estimate, actual_return in zip(return_estimates, returns)
            ) / len(returns),
            "train_class_return_means_down_flat_up": class_return_means,
            "score_pearson_correlation_with_validation_return": pearson(scores, returns),
            "score_definition": "p_up - p_down",
        },
        "validation_native_scoring": True,
    }


def write_strategy(parameters, metadata, strategy_path):
    path = Path(strategy_path)
    source = path.read_text()
    begin = "# BEGIN FROZEN MODEL\n"
    end = "# END FROZEN MODEL"
    if source.count(begin) != 1 or source.count(end) != 1:
        raise ValueError("Unique frozen-model markers are required")
    body = (
        begin
        + "_MODEL = "
        + pprint.pformat(parameters, sort_dicts=True, width=110)
        + "\n_METADATA = "
        + pprint.pformat(metadata, sort_dicts=True, width=110)
        + "\n"
        + end
    )
    before, remainder = source.split(begin)
    _old_block, after = remainder.split(end)
    path.write_text(before + body + after)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "development-prefix.csv")
    parser.add_argument("--strategy", type=Path, default=ROOT / "strategy_work" / "deeplob_lite.py")
    parser.add_argument("--artifacts", type=Path, default=ROOT / "research" / "artifacts")
    args = parser.parse_args(argv)
    if torch is None:
        parser.error("run this offline helper with uv --with torch --with pydantic")
    args.artifacts.mkdir(parents=True, exist_ok=True)

    data_sha256 = hashlib.sha256(args.data.read_bytes()).hexdigest()
    if data_sha256 != EXPECTED_DATA_SHA256:
        raise ValueError(f"Unexpected development data SHA256: {data_sha256}")

    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    torch.set_default_dtype(torch.float64)
    torch.manual_seed(INITIAL_SEED)
    random.seed(INITIAL_SEED)
    model = DeepLOBLiteTorch()
    parameter_count = sum(parameter.numel() for parameter in model.parameters())
    if parameter_count != 2211:
        raise AssertionError(parameter_count)
    initial_normalization = {"mean": [0.0] * 4, "scale": [1.0] * 4}
    initial_export = export_parameters(model, initial_normalization)
    pretraining_parity = parity(model, initial_export, fixed_normalized_input())
    if pretraining_parity["max_absolute_error"] > 1e-5:
        raise AssertionError(f"Pre-training parity failed: {pretraining_parity}")
    print("PRE_TRAINING_PARITY", json.dumps(pretraining_parity), flush=True)

    examples, collection = collect_examples(args.data)
    train_examples, validation_examples = partition_examples(examples)
    if not train_examples or not validation_examples:
        raise ValueError(
            f"Insufficient chronological samples: train={len(train_examples)} "
            f"validation={len(validation_examples)}; keep documented neutral fallback"
        )
    normalization = fit_normalization(train_examples)
    deadband = choose_label_threshold(train_examples)
    train_labels = [return_label(item["return_ticks"], deadband) for item in train_examples]
    fitting = train_model(model, train_examples, train_labels, normalization)
    parameters = export_parameters(model, normalization)
    weights_sha256 = hashlib.sha256(json.dumps(
        parameters, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()).hexdigest()
    trained_parity = parity(model, parameters, fixed_normalized_input())
    if trained_parity["max_absolute_error"] > 1e-5:
        raise AssertionError(f"Export parity failed: {trained_parity}")

    metadata = {
        "name": "DeepLOB-lite",
        "status": "frozen; not an exact full DeepLOB paper reproduction",
        "architecture": "4x16x3 -> spatial valid conv 4-12(1x2) -> spatial valid conv 12-12(1x2) -> price mean -> temporal Inception 12-8 kernels 1/3/5 -> concat 24 -> temporal valid conv 24-12(3x1) -> time mean -> linear 12-3; ReLU, no LSTM",
        "parameter_count": parameter_count,
        "weights_sha256": weights_sha256,
        "horizon_ms": _HORIZON_US // 1000,
        "label_max_delay_ms": LABEL_MAX_DELAY_US // 1000,
        "history_frames": _HISTORY,
        "levels_per_side": _LEVELS,
        "channels": ["current-mid-relative bid prices", "current-mid-relative ask prices", "log1p aggregate bid quantities", "log1p aggregate ask quantities"],
        "price_unit": "native integer CSV/simulator unit (0.01 display-price units in this data)",
        "return_clip_ticks": RETURN_CLIP_TICKS,
        "train_deadband_ticks": deadband,
        "normalization": "train-only channel standard deviation, clipped to [-6,6]",
        "train_rows_inclusive": [1, TRAIN_END_ROW],
        "validation_rows_inclusive": [TRAIN_END_ROW + 1, VALIDATION_END_ROW],
        "withheld_private_rows_inclusive": [VALIDATION_END_ROW + 1, SOURCE_ROW_COUNT],
        "data_sha256": data_sha256,
        "training_seed": INITIAL_SEED,
        "epochs": EPOCHS,
        "confidence_threshold": 0.40,
        "profitability_claim": "none; prediction diagnostics are not transaction-cost-free PnL evidence",
    }
    metrics = {
        "protocol": metadata,
        "collection": collection,
        "fit_sample_counts": {
            "train": len(train_examples),
            "validation": len(validation_examples),
            "train_class_counts_down_flat_up": fitting["class_counts"],
        },
        "fitting": fitting,
        "pre_training_parity": pretraining_parity,
        "post_training_parity": trained_parity,
        "validation": evaluate(
            model, parameters, validation_examples, normalization, deadband, train_examples
        ),
        "caveat": "Prediction evidence only. Passive fills remain price/time/queue dependent; no valid-profit claim is made. The private final segment was not replayed.",
    }
    (args.artifacts / "deeplob_lite_model.json").write_text(json.dumps({
        "metadata": metadata, "parameters": parameters,
        "fixed_normalized_input": fixed_normalized_input(),
        "expected_native_logits": trained_parity["native"],
    }, indent=2, sort_keys=True) + "\n")
    (args.artifacts / "metrics.json").write_text(json.dumps(metrics, indent=2, sort_keys=True) + "\n")
    write_strategy(parameters, metadata, args.strategy)
    print("FIT_SAMPLE_COUNTS", json.dumps(metrics["fit_sample_counts"]), flush=True)
    print("VALIDATION", json.dumps(metrics["validation"]), flush=True)
    print("WEIGHTS_SHA256", weights_sha256, flush=True)
    print("STRATEGY", args.strategy, flush=True)
    print("ARTIFACT", args.artifacts / "deeplob_lite_model.json", flush=True)


if __name__ == "__main__":
    main()
