"""Lane-local contract tests for the standalone DeepLOB-lite strategy."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from research.native_method_ports_20261107.original_sources.research.train_deeplob import (
    ObservationCollector,
    fit_normalization,
    fixed_normalized_input,
    partition_examples,
)
from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import StrategyContext

# The offline helper prepends its immutable archive to sys.path.  Explicitly
# load the frozen archived standalone file here so source recovered under a similar name
# cannot accidentally substitute untrained parameters for the tested artifact.
import importlib.util

ROOT = Path(__file__).resolve().parents[1]
STRATEGY_PATH = ROOT / "strategies" / "archive" / "round1" / "deeplob_lite.py"
_spec = importlib.util.spec_from_file_location("_test_deployed_deeplob", STRATEGY_PATH)
_deployed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_deployed)
DeepLOBLiteStrategy = _deployed.DeepLOBLiteStrategy
_METADATA = _deployed._METADATA
_MODEL = _deployed._MODEL
_market_l2 = _deployed._market_l2
_native_logits = _deployed._native_logits
ARTIFACT_PATH = ROOT / "research" / "native_method_ports_20261107" / "round1_training" / "deeplob_lite_model.json"


class RecordingContext:
    def __init__(self):
        self.orders = []
        self.cancelled = []
        self.timestamp_us = 0

    def submit_order(self, request):
        self.orders.append(request)
        return "test-%d" % len(self.orders)

    def cancel_order(self, order_id):
        self.cancelled.append(order_id)

    def modify_order(self, order_id, quantity):
        raise AssertionError("DeepLOB-lite does not modify orders")

    @property
    def now_us(self):
        return lambda: self.timestamp_us


def make_snapshot(timestamp=0, bid_prices=range(100, 90, -1),
                  ask_prices=range(102, 112), owner="market"):
    bids = []
    asks = []
    for index, price in enumerate(bid_prices):
        bids.append(BookOrderView("b%d" % index, Side.BUY, price, 10 + index, owner))
    for index, price in enumerate(ask_prices):
        asks.append(BookOrderView("a%d" % index, Side.SELL, price, 20 + index, owner))
    return OrderBookSnapshot(timestamp, bids, asks)


class DepthAndLoaderTests(unittest.TestCase):
    def setUp(self):
        self.strategy = DeepLOBLiteStrategy()
        self.context = RecordingContext()
        self.strategy._attach_context(StrategyContext(
            self.context.submit_order,
            self.context.cancel_order,
            self.context.modify_order,
            self.context.now_us,
        ))

    def test_dynamic_loader_no_args(self):
        loaded = load_strategy_from_file(STRATEGY_PATH)
        self.assertEqual(type(loaded).__name__, "DeepLOBLiteStrategy")

    def test_distinct_depth_is_required_on_both_sides(self):
        sparse_bids = [100] * 5 + [99] * 5
        self.strategy.on_order_book_change(make_snapshot(bid_prices=sparse_bids), [])
        self.assertEqual(self.context.orders, [])
        self.assertEqual(self.strategy.diagnostics()["last_action"], "insufficient_depth")
        self.assertEqual(self.strategy.diagnostics()["history_frames"], 0)

    def test_own_orders_are_excluded_and_quantities_aggregated(self):
        snapshot = make_snapshot()
        snapshot.bids.insert(0, BookOrderView("own-b", Side.BUY, 101, 999, "user"))
        snapshot.asks.insert(0, BookOrderView("own-a", Side.SELL, 100.5, 999, "user"))
        snapshot.bids.append(BookOrderView("b-extra", Side.BUY, 100, 7, "market"))
        levels = _market_l2(snapshot)
        self.assertIsNotNone(levels)
        bids, asks = levels
        self.assertEqual(bids[0], (100, 17))
        self.assertEqual(asks[0], (102, 20))
        self.assertEqual([price for price, _ in bids], [100, 99, 98])
        self.assertEqual([price for price, _ in asks], [102, 103, 104])


class ModelContractTests(unittest.TestCase):
    def test_frozen_export_and_expected_logits(self):
        artifact = json.loads(ARTIFACT_PATH.read_text())
        self.assertEqual(_MODEL, artifact["parameters"])
        self.assertEqual(_METADATA, artifact["metadata"])
        weights_sha256 = hashlib.sha256(json.dumps(
            _MODEL, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()).hexdigest()
        self.assertEqual(weights_sha256, _METADATA["weights_sha256"])
        parameter_count = sum(
            len(values) for name, values in _MODEL.items() if not name.startswith("normalization.")
        )
        self.assertEqual(parameter_count, 2211)
        self.assertLess(parameter_count, 100_000)
        actual = _native_logits(artifact["fixed_normalized_input"])
        expected = artifact["expected_native_logits"]
        self.assertEqual(len(actual), 3)
        for left, right in zip(actual, expected):
            self.assertAlmostEqual(left, right, delta=1e-12)
        self.assertEqual(actual, _native_logits(artifact["fixed_normalized_input"]))

    def test_history_input_is_channel_time_level(self):
        strategy = DeepLOBLiteStrategy()
        context = RecordingContext()
        strategy._attach_context(StrategyContext(
            context.submit_order, context.cancel_order,
            context.modify_order, context.now_us,
        ))
        for index in range(16):
            strategy.on_order_book_change(make_snapshot(timestamp=index * 100_000), [])
        raw_input = strategy._model_input()
        self.assertEqual(len(raw_input), 4)
        self.assertTrue(all(len(channel) == 16 for channel in raw_input))
        self.assertTrue(all(len(row) == 3 for channel in raw_input for row in channel))
        self.assertEqual(len(strategy._predict(raw_input)), 3)

    def test_torch_export_parity_when_torch_is_supplied_offline(self):
        try:
            import torch
        except ImportError:
            self.skipTest("native lane intentionally has no torch; run documented uv command")
        from research.native_method_ports_20261107.original_sources.research.train_deeplob import DeepLOBLiteTorch
        old_dtype = torch.get_default_dtype()
        torch.set_default_dtype(torch.float64)
        try:
            model = DeepLOBLiteTorch()
            state = model.state_dict()
            model.load_state_dict({
                name: torch.tensor(_MODEL[name]).reshape(tensor.shape)
                for name, tensor in state.items()
            })
            model.eval()
            sample = fixed_normalized_input()
            with torch.no_grad():
                expected = model(torch.tensor([sample]))[0].tolist()
            actual = _native_logits(sample)
            for left, right in zip(actual, expected):
                self.assertAlmostEqual(left, right, delta=1e-5)
        finally:
            torch.set_default_dtype(old_dtype)


class CausalityTests(unittest.TestCase):
    def test_round1_training_purges_timestamp_boundaries(self):
        from research.native_method_ports_20261107.train_round1_deeplob import partition, FIT_END, END
        fit = {'decision_timestamp_us': FIT_END - 200000, 'label_timestamp_us': FIT_END - 1}
        crossed = {'decision_timestamp_us': FIT_END - 100000, 'label_timestamp_us': FIT_END}
        diagnostic = {'decision_timestamp_us': FIT_END, 'label_timestamp_us': FIT_END + 100000}
        suffix = {'decision_timestamp_us': END - 100000, 'label_timestamp_us': END}
        self.assertEqual(partition([fit, crossed, diagnostic, suffix]), ([fit], [diagnostic]))

    def test_label_is_first_valid_mid_at_or_after_horizon(self):
        collector = ObservationCollector()
        for index in range(16):
            collector.on_order_book_change(make_snapshot(timestamp=index * 100_000), [])
        self.assertEqual(len(collector.pending), 1)
        self.assertEqual(collector.pending[0]["target_us"], 1_600_000)
        collector.on_order_book_change(make_snapshot(
            timestamp=1_590_000, ask_prices=range(110, 120)
        ), [])
        self.assertEqual(collector.examples, [])
        sparse = [100] * 3 + [99] * 3
        collector.on_order_book_change(make_snapshot(
            timestamp=1_600_000, bid_prices=sparse, ask_prices=sparse
        ), [])
        self.assertEqual(collector.examples, [])
        collector.on_order_book_change(make_snapshot(
            timestamp=1_610_000, ask_prices=range(103, 113)
        ), [])
        self.assertEqual(len(collector.examples), 1)
        example = collector.examples[0]
        self.assertEqual(example["decision_timestamp_us"], 1_500_000)
        self.assertEqual(example["label_timestamp_us"], 1_610_000)
        self.assertEqual(example["decision_mid"], 101.0)
        self.assertEqual(example["future_mid"], 101.5)
        self.assertEqual(example["return_ticks"], 0.5)

    def test_split_purges_cross_boundary_labels(self):
        included = {"decision_source_row": 59_990, "label_source_row": 60_000}
        leaked = {"decision_source_row": 59_999, "label_source_row": 60_001}
        validation = {"decision_source_row": 60_001, "label_source_row": 60_100}
        train, valid = partition_examples([included, leaked, validation])
        self.assertEqual(train, [included])
        self.assertEqual(valid, [validation])

    def test_normalizer_uses_train_examples_only(self):
        def example(value):
            return {"input": [
                [[float(value) for _ in range(3)] for _ in range(16)]
                for _ in range(4)
            ]}
        normalization = fit_normalization([example(0), example(2)])
        self.assertEqual(normalization, {"mean": [1.0] * 4, "scale": [1.0] * 4})


class NativeReplayTests(unittest.TestCase):
    def test_native_csv_order_latency_and_passive_quote(self):
        strategy = DeepLOBLiteStrategy()
        strategy._predict = lambda raw_input: (0.01, 0.01, 0.98)
        private_events = []
        own_visibility = []
        original_private = strategy.on_private_order_update
        original_public = strategy.on_order_book_change
        def record_private(event):
            private_events.append(event)
            original_private(event)
        def record_public(snapshot, trades):
            original_public(snapshot, trades)
            own_visibility.append((
                snapshot.timestamp_us,
                any(order.owner == "user" for order in snapshot.bids + snapshot.asks),
            ))
        strategy.on_private_order_update = record_private
        strategy.on_order_book_change = record_public
        simulator = ExchangeSimulator(strategy, SimulationConfig(
            order_accept_delay_ms=5,
            public_depth=20,
            max_position=100,
            max_potential_position=1000,
            position_breach_penalty_per_second=10_000.0,
            show_progress=False,
        ))
        rows = ["Time,Operation,OrderId,Side,Volume,Price,Lifespan"]
        order_number = 1
        for side, prices in (("B", range(100, 90, -1)), ("A", range(102, 112))):
            for price in prices:
                rows.append(f"0.000000,Insert,{order_number},{side},10,{price},G")
                order_number += 1
        for index in range(1, 16):
            rows.append(f"{index / 10:.6f},Insert,{order_number},B,1,90,G")
            order_number += 1
        rows.append(f"1.504000,Insert,{order_number},B,1,90,G")
        order_number += 1
        rows.append(f"1.505000,Insert,{order_number},B,1,90,G")
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "native-tiny.csv"
            csv_path.write_text("\n".join(rows) + "\n")
            result = simulator.run(csv_path)
        buy_events = [event for event in private_events if event.order_id == "u000000001"]
        self.assertTrue(buy_events)
        self.assertEqual(buy_events[0].timestamp_us, 1_505_000)
        self.assertEqual(buy_events[0].timestamp_us - 1_500_000, 5_000)
        self.assertFalse(dict(own_visibility)[1_504_000])
        self.assertTrue(dict(own_visibility)[1_505_000])
        order = simulator.book.get("u000000001")
        self.assertIsNotNone(order)
        self.assertEqual(order.price, 100)
        self.assertEqual(order.remaining_quantity, 1)
        self.assertEqual(result.traded_volume, 0)
        self.assertEqual(result.fills, 0)
        self.assertEqual(strategy.diagnostics()["position"], 0)
        self.assertEqual(strategy.diagnostics()["inventory_cap"], 8)


if __name__ == "__main__":
    unittest.main()
