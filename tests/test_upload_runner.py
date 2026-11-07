"""HTTP trust boundaries; strategy execution belongs to the existing evaluator tests."""
import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('upload_service', Path(__file__).parents[1] / 'runner/service.py')
service = importlib.util.module_from_spec(spec)
spec.loader.exec_module(service)


class UploadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.server = service.Server(('127.0.0.1', 0), root, root, root, 'a' * 64)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}/'
        self.headers = {'X-Member': 'test', 'X-Model': 'none', 'X-Reasoning-Effort': 'none',
                        'X-Hypothesis': 'Smoke test only'}

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.tmp.cleanup()

    def request(self, path, data=None, headers=None):
        try:
            response = urlopen(Request(self.base + path, data=data, headers=headers or {}))
        except HTTPError as error:
            response = error
        return response.status, json.load(response)

    def test_auth_validation_busy_and_poll(self):
        prefix = 'a' * 64 + '/'
        self.assertEqual(self.request('wrong/health')[0], 404)
        self.assertEqual(self.request(prefix + 'health')[1]['folds'], 5)
        self.assertEqual(self.request(prefix + 'jobs', b'pass')[0], 400)
        self.assertEqual(self.request(prefix + 'jobs', b'broken python!', self.headers)[0], 400)
        self.assertEqual(self.request(prefix + 'jobs', b'x' * (service.MAX_UPLOAD + 1), self.headers)[0], 413)
        self.server.busy.acquire()
        self.assertEqual(self.request(prefix + 'jobs', b'pass', self.headers)[0], 409)
        self.server.busy.release()
        with patch.object(self.server, 'execute') as execute:
            code, result = self.request(prefix + 'jobs', b'pass', self.headers)
            self.assertEqual(code, 202)
            self.assertEqual(self.request(result['poll'].lstrip('/'))[1]['outcome']['status'], 'running')
            self.assertTrue(execute.called)
            self.server.busy.release()
        self.assertEqual(self.request(prefix + 'jobs/../../etc/passwd')[0], 404)

    def test_sandbox_excludes_credentials_and_secret(self):
        command = service.sandbox_command(Path('/runtime'), Path('/jobs/example'))
        self.assertIn('--unshare-all', command)
        self.assertIn('--clearenv', command)
        self.assertNotIn('/home', command)
        self.assertNotIn('--ro-bind / /', ' '.join(command))


if __name__ == '__main__':
    unittest.main()
