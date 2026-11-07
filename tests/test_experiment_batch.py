"""Batch consumers retain independent outcomes and respect concurrency limits."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import threading
import unittest
from unittest.mock import patch

from experiment_tools.batch import run_batch
import test_experiments as fixtures
import test_evaluation


class Batch(unittest.TestCase):
    setUp = fixtures.Experiments.setUp
    register = fixtures.Experiments.register
    ready = test_evaluation.Evaluation.ready

    def test_real_evaluations_are_isolated_and_failure_does_not_hide_successes(self):
        self.ready()
        result = run_batch(self.store, configs=[self.config, self.root / 'missing.json', self.config],
                           attribution=fixtures.ATTRIBUTION, workers=2)
        self.assertEqual((result['completed'], result['failed']), (2, 1), result)
        one, failed, two = result['runs']
        self.assertEqual(failed['error']['type'], 'FileNotFoundError')
        self.assertNotEqual(one['run'], two['run'])
        self.assertEqual(one['outcome']['metrics'], two['outcome']['metrics'])
        self.assertEqual(one['outcome']['completed_folds'], 5)
        self.assertEqual(two['outcome']['completed_folds'], 5)
        self.assertEqual(one['outcome']['performance']['fold_workers'], 1)
        self.assertEqual(two['outcome']['performance']['fold_workers'], 1)
        self.assertFalse((self.store.base / 'final').exists())

    def test_cli_preserves_failure_exit_status_and_all_results(self):
        import json, subprocess, sys
        self.ready()
        process = subprocess.run([sys.executable, str(fixtures.PROJECT / 'experiment.py'),
            '--root', str(self.root), 'batch', '--config', str(self.config), str(self.root / 'missing.json'),
            '--workers', '2', '--member', 'tester', '--model', 'none', '--effort', 'none'],
            capture_output=True, text=True)
        self.assertEqual(process.returncode, 1, process.stderr)
        result = json.loads(process.stdout)
        self.assertEqual((result['completed'], result['failed']), (1, 1), result)

    def test_workers_bound_live_evaluations(self):
        active = maximum = 0
        lock, both_started, release = threading.Lock(), threading.Event(), threading.Event()
        def evaluation(*args, **kwargs):
            nonlocal active, maximum
            with lock:
                active += 1
                maximum = max(maximum, active)
                if active == 2: both_started.set()
            if not release.wait(5): raise RuntimeError('Batch was not released')
            with lock: active -= 1
            return str(kwargs['config'])
        with patch('experiment_tools.batch.run_evaluation', side_effect=evaluation), \
                patch('experiment_tools.batch.read_json', return_value={'status': 'completed'}), \
                ThreadPoolExecutor(max_workers=1) as outer:
            future = outer.submit(run_batch, self.store, configs=[Path(str(i)) for i in range(6)],
                                  attribution=fixtures.ATTRIBUTION, workers=2)
            try:
                self.assertTrue(both_started.wait(5))
                with lock: self.assertEqual(active, 2)
            finally:
                release.set()
            self.assertEqual(future.result()['completed'], 6)
        self.assertEqual(maximum, 2)

    def test_invalid_batch_limits_do_not_start_work(self):
        for workers in (0, 33):
            with self.assertRaises(ValueError):
                run_batch(self.store, configs=[Path('unused')], attribution=fixtures.ATTRIBUTION, workers=workers)
        with self.assertRaises(ValueError):
            run_batch(self.store, configs=[], attribution=fixtures.ATTRIBUTION)


if __name__ == '__main__':
    unittest.main()
