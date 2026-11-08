import importlib.util
from pathlib import Path
import tempfile
import unittest

from experiment_tools.store import json_bytes, publish

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('alignment_replay', ROOT / 'research/experiment_alignment_20261107/replay.py')
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


class AlignmentReplay(unittest.TestCase):
    def test_freeze_preserves_bytes_and_never_overwrites_conflicting_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            name = replay.freeze_source(root, b'class Strategy: pass\n')
            self.assertEqual(replay.freeze_source(root, b'class Strategy: pass\n'), name)
            (root / name).write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'collision'):
                replay.freeze_source(root, b'class Strategy: pass\n')

    def test_recovery_prefers_original_snapshot_and_excludes_final_sources(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            original = b'original strategy'
            config = {'candidate': 'old', 'strategy': 'strategy.py',
                      'source_sha256': {'strategy.py': replay.content_hash(original)}}
            (root / 'strategy.py').write_bytes(b'changed')
            for name, final in [('a-final', True), ('b-train', False)]:
                directory = root / 'experiments/runs' / name
                publish(directory / 'request.json', json_bytes({'final': final,
                        'segment': {'name': 'test' if final else 'train'}, 'candidate': config}))
                publish(directory / 'source/strategy.py', original)
            content, origin = replay.original_source(root, config)
            self.assertEqual(content, original)
            self.assertIn('b-train', origin)
            (root / origin).unlink()
            with self.assertRaisesRegex(ValueError, 'Cannot recover'):
                replay.original_source(root, config)

    def test_resolved_settings_expose_dataclass_risk_and_inventory_constants(self):
        result = replay.effective_parameters(ROOT, 'strategies/archive/round1/signal_taker.py', {})
        self.assertEqual(result['resolved_strategy_settings']['dataclasses']['params']['max_position'], 60)
        result = replay.effective_parameters(ROOT, 'strategies/archive/round1/inventory_market_maker.py', {})
        self.assertEqual(result['resolved_strategy_settings']['class_constants']['LOT_SIZE'], 200)
        self.assertEqual(result['resolved_strategy_settings']['class_constants']['MAX_POSITION'], 100)

    def test_run_refuses_reserved_split_before_any_execution(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            publish(root / replay.CAMPAIGN / 'plan.json', json_bytes({
                'dataset': replay.DATASET, 'split': 'test', 'segment': {'start_us': 9600000000, 'end_us': 11999999026}}))
            with self.assertRaisesRegex(ValueError, 'Only locked Round 1 train'):
                replay.run(root, 8)
            self.assertFalse((root / replay.CAMPAIGN / 'replay-progress').exists())

    def test_existing_plan_and_results_are_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ('plan.json', 'results.json'):
                publish(root / replay.CAMPAIGN / name, json_bytes({'original': True}))
            with self.assertRaises(FileExistsError):
                replay.prepare(root)
            with self.assertRaises(FileExistsError):
                replay.run(root, 8)
