import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

spec = importlib.util.spec_from_file_location('ifj_client', Path(__file__).with_name('client.py'))
client = importlib.util.module_from_spec(spec)
spec.loader.exec_module(client)


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'research/ifj_astra_20261107/runner-records').mkdir(parents=True)
        (self.root / 'base.py').write_text('class Policy:\n    A = 1\n')
        self.spec = dict(name='unit', base='base.py', experiment='unit', params={})
        self.response = {'run': 'remote-run', 'outcome': {'status': 'completed', 'backend': 'simulator._engine_native',
                         'folds': [{'metrics': {'pnl': i}} for i in range(5)]}}
        for target, value in [('ROOT', self.root)]:
            p = patch.object(client, target, value); p.start(); self.addCleanup(p.stop)
        p = patch.object(client.time, 'sleep'); p.start(); self.addCleanup(p.stop)
        p = patch.object(client.subprocess, 'check_output', return_value='test-commit\n'); p.start(); self.addCleanup(p.stop)

    def receipt(self):
        return json.loads((self.root / 'research/ifj_astra_20261107/runner-records/client-ifj-unit/request.json').read_text())

    def test_only_one_named_constant_is_changed(self):
        self.assertEqual(client.generate('class P:\n    A = 1\n    B = 2\n', {'A': 3}), 'class P:\n    A = 3\n    B = 2\n')
        with self.assertRaises(ValueError):
            client.generate('class P:\n    A = 1\n', {'B': 3})

    def test_capacity_retries_preserve_receipt_and_never_store_capability(self):
        base = 'https://private.invalid/secret'
        errors = [urllib.error.HTTPError(base, code, 'busy', {}, None) for code in (409, 429)]
        with patch.object(client, 'call', side_effect=errors + [{'job': 'abc', 'poll': '/secret/jobs/abc'}, self.response]):
            client.run_one(base, self.spec, {})
        self.assertEqual([e['http_status'] for e in self.receipt()['transport_errors']], [409, 429])
        self.assertEqual(self.receipt()['job'], 'abc')
        all_json = ''.join(p.read_text() for p in self.root.rglob('*.json'))
        self.assertNotIn('secret', all_json)
        reported = json.loads((self.root / 'research/ifj_astra_20261107/runner-records/client-ifj-unit/reported_metrics.json').read_text())
        self.assertEqual(reported['wf']['aggregate_pnl'], 10)
        self.assertIsNone(reported['full_tape']['pnl'])
        with patch.object(client, 'call') as call:
            client.run_one(base, self.spec, {})
            call.assert_not_called()

    def test_ambiguous_post_is_not_resubmitted(self):
        with patch.object(client, 'call', side_effect=TimeoutError) as call:
            client.run_one('https://private.invalid/secret', self.spec, {})
            self.assertEqual(call.call_count, 1)
        self.assertTrue(self.receipt()['post_ambiguous'])
        with patch.object(client, 'call') as call:
            client.run_one('https://private.invalid/secret', self.spec, {})
            call.assert_not_called()

    def test_resume_accepted_job_only_polls(self):
        with patch.object(client, 'call', side_effect=[{'job': 'abc'}, KeyboardInterrupt]):
            with self.assertRaises(KeyboardInterrupt):
                client.run_one('https://private.invalid/secret', self.spec, {})
        with patch.object(client, 'call', return_value=self.response) as call:
            client.run_one('https://private.invalid/secret', self.spec, {})
            self.assertEqual(call.call_args.args[1], 'jobs/abc')
            self.assertEqual(call.call_count, 1)


if __name__ == '__main__':
    unittest.main()
