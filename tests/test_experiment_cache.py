"""Cache reuse, source invalidation, corruption recovery and concurrent writers."""
import multiprocessing
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiment_tools.cache import materialize


def contender(root, started, release, ready, done, key):
    os.environ['QMINERS_CACHE_DIR'] = root
    os.environ.pop('QMINERS_CACHE', None)
    ready.set()
    def build(target):
        with (Path(root) / 'builds.txt').open('a') as stream:
            stream.write(key + '\n')
        if key == 'same':
            started.set()
            if not release.wait(10):
                raise RuntimeError('Test did not release producer')
        (target / 'result').write_text(key)
    materialize('test', {'key': key}, build, fallback=Path(root) / 'unused')
    done.set()


class ArtifactCache(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.env = patch.dict(os.environ, {'QMINERS_CACHE_DIR': str(self.root), 'QMINERS_CACHE': '1'})
        self.env.start()
        self.addCleanup(self.env.stop)

    def get(self, inputs, build):
        return materialize('test', inputs, build, fallback=self.root / 'private')

    def test_reuse_invalidation_and_corruption_recovery(self):
        calls = []
        def build(target):
            calls.append(1)
            (target / 'result').write_text('expected')
        path, receipt = self.get({'data': 'a', 'cutoff': 100}, build)
        self.assertEqual(receipt['status'], 'miss')
        reused, receipt = self.get({'data': 'a', 'cutoff': 100}, build)
        self.assertEqual(receipt['status'], 'hit')
        self.assertEqual(reused, path)
        for inputs in ({'data': 'b', 'cutoff': 100}, {'data': 'a', 'cutoff': 200}):
            other, receipt = self.get(inputs, build)
            self.assertNotEqual(other, path)
            self.assertEqual(receipt['status'], 'miss')
        (path / 'result').write_text('damaged')
        repaired, receipt = self.get({'data': 'a', 'cutoff': 100}, build)
        self.assertEqual(receipt['status'], 'miss')
        self.assertEqual((repaired / 'result').read_text(), 'expected')
        self.assertEqual(len(calls), 4)

    def test_failed_writer_does_not_publish_partial_artifacts(self):
        def fail(target):
            (target / 'result').write_text('partial')
            raise RuntimeError('interrupted build')
        with self.assertRaisesRegex(RuntimeError, 'interrupted'):
            self.get({'data': 'a'}, fail)
        path, receipt = self.get({'data': 'a'}, lambda p: (p / 'result').write_text('complete'))
        self.assertEqual(receipt['status'], 'miss')
        self.assertEqual((path / 'result').read_text(), 'complete')
        self.assertEqual(list(path.parent.glob('.*-*')), [])

    def test_disable_uses_private_artifacts(self):
        with patch.dict(os.environ, {'QMINERS_CACHE': '0'}):
            path, receipt = self.get({}, lambda p: (p / 'result').write_text('private'))
        self.assertEqual(path, self.root / 'private')
        self.assertEqual(receipt['status'], 'disabled')
        self.assertFalse((self.root / 'test').exists())

    def test_same_key_waits_for_complete_writer_and_other_keys_can_finish(self):
        ctx = multiprocessing.get_context('fork')
        started, release = ctx.Event(), ctx.Event()
        processes = []
        try:
            events = []
            for key in ('same', 'same', 'other'):
                ready, done = ctx.Event(), ctx.Event()
                process = ctx.Process(target=contender,
                    args=(str(self.root), started, release, ready, done, key))
                process.start(); processes.append(process); events.append((ready, done))
                self.assertTrue(ready.wait(5))
                if len(processes) == 1:
                    self.assertTrue(started.wait(5))
            self.assertTrue(events[2][1].wait(5), 'An unrelated key was blocked')
            self.assertFalse(events[1][1].wait(.1), 'Reader saw an incomplete entry')
            release.set()
            for process in processes:
                process.join(5)
                self.assertEqual(process.exitcode, 0)
            self.assertEqual(sorted((self.root / 'builds.txt').read_text().splitlines()), ['other', 'same'])
        finally:
            release.set()
            for process in processes:
                if process.is_alive(): process.terminate()
                process.join()

    def test_process_death_releases_lock_and_retry_recovers(self):
        ctx = multiprocessing.get_context('fork')
        started, release, ready, done = (ctx.Event() for _ in range(4))
        process = ctx.Process(target=contender,
            args=(str(self.root), started, release, ready, done, 'same'))
        process.start()
        try:
            self.assertTrue(started.wait(5))
            process.kill(); process.join(5)
            path, receipt = self.get({'key': 'same'}, lambda p: (p / 'result').write_text('recovered'))
            self.assertEqual(receipt['status'], 'miss')
            self.assertEqual((path / 'result').read_text(), 'recovered')
            self.assertEqual(list(path.parent.glob('.*-*')), [])
        finally:
            if process.is_alive(): process.kill()
            process.join()


class TrainingCacheContract(unittest.TestCase):
    def test_policy_changes_share_preparation_and_fits_but_cutoff_changes_do_not(self):
        import test_experiments as fixtures
        from test_evaluation import Evaluation
        from experiment_tools.evaluation import EvaluationSpec, make_plan, worker
        from experiment_tools.hb25 import FEATURES
        from experiment_tools.runner import environment
        from experiment_tools.store import json_bytes, publish, read_json
        from simulator.simulator import ExchangeSimulator
        from simulator.strategy import BaseStrategy
        fixture = Evaluation()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.ready()
        class Strategy(BaseStrategy):
            FEATS = FEATURES
            COEF2 = None
        prepares, fits = [], []
        def prepare(data, target, end_us, *, all_trades=False):
            self.assertFalse(all_trades)
            prepares.append(end_us)
            (target / 'features.npy').write_text('extraction fixture')
        def fit(fold, cache, target):
            fits.append(fold.to_dict())
            publish(target / 'fit.json', json_bytes({'coef': [0.] * 25, 'intercept': 0., 'fold': fold.to_dict()}))
        def attempt(name, params, count=5):
            directory = fixture.root / name
            candidate = fixture.candidate.model_dump()
            candidate['params'] = params
            request = {'id': name, 'candidate': candidate, 'dataset': fixture.dataset.model_dump(),
                       'environment': environment(), 'expected_backend': ExchangeSimulator.__module__,
                       'evaluation': {'fit': 'hb25-ols-v1', 'requested_spec': EvaluationSpec(folds=count).model_dump(),
                            'folds': [f.to_dict() for f in
                            make_plan(fixture.dataset, EvaluationSpec(folds=count))]}}
            publish(directory / 'request.json', json_bytes(request))
            worker(directory / 'request.json', fixture.tape, fixture.root / 'logs' / name)
            return {**read_json(directory / 'evaluation_result.json'), 'performance': read_json(directory / 'performance.json')}
        with patch.dict(os.environ, {'QMINERS_CACHE_DIR': str(fixture.root / 'cache'), 'QMINERS_CACHE': '1', 'QMINERS_FOLD_JOBS': '1'}), \
                patch('experiment_tools.runner.prepare_backend', return_value={'status': 'hit', 'key': 'native'}), \
                patch('simulator.main.load_strategy_from_file', side_effect=lambda *a, **k: Strategy()), \
                patch('experiment_tools.hb25.prepare', side_effect=prepare), \
                patch('experiment_tools.hb25.fit', side_effect=fit):
            one = attempt('first', {})
            two = attempt('second', {'EDGE': .3})
            self.assertEqual(len(prepares), 1)
            self.assertEqual(len(fits), 5)
            self.assertEqual(one['folds'], two['folds'])
            self.assertEqual(two['performance']['cache']['training']['status'], 'hit')
            self.assertTrue(all(r['status'] == 'hit' for r in two['performance']['cache']['fits']))
            attempt('new-cutoff', {}, count=2)
            self.assertEqual(len(prepares), 2)
            self.assertEqual(len(fits), 7)


if __name__ == '__main__':
    unittest.main()
