import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from submit_strategy import API_URL, submit_strategy


class SubmitStrategyTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'strategy.py'
        self.source = '# Strategy with UTF-8: π\n'.encode()
        self.path.write_bytes(self.source)
        self.upload = {
            'uploadUrl': 'https://storage.example/strategy.py?signature=secret',
            'strategyFilePath': 'uploads/team/submission/strategy.py',
        }

    @patch('submit_strategy.urlopen')
    def test_uploads_exact_bytes_then_submits(self, open_url):
        open_url.side_effect = [
            io.BytesIO(json.dumps(self.upload).encode()),
            io.BytesIO(),
            io.BytesIO(b'{"id": "evaluation-id"}'),
        ]
        self.assertEqual(submit_strategy(self.path, 'test-token'), {'id': 'evaluation-id'})
        requests = [call.args[0] for call in open_url.call_args_list]
        self.assertEqual([r.method for r in requests], ['POST', 'PUT', 'POST'])
        self.assertEqual(requests[0].full_url, API_URL + 'upload-url')
        self.assertEqual(json.loads(requests[0].data), {'fileSize': len(self.source)})
        self.assertEqual(requests[1].full_url, self.upload['uploadUrl'])
        self.assertEqual(requests[1].data, self.source)
        self.assertEqual(requests[1].get_header('Content-length'), str(len(self.source)))
        self.assertIsNone(requests[1].get_header('Authorization'))
        self.assertEqual(requests[2].full_url, API_URL)
        self.assertEqual(json.loads(requests[2].data), {'strategyFilePath': self.upload['strategyFilePath']})
        for request in (requests[0], requests[2]):
            self.assertEqual(request.get_header('Authorization'), 'Bearer test-token')

    @patch('submit_strategy.urlopen')
    def test_failed_upload_does_not_queue_evaluation(self, open_url):
        open_url.side_effect = [
            io.BytesIO(json.dumps(self.upload).encode()),
            HTTPError(self.upload['uploadUrl'], 403, 'Forbidden', {}, None),
        ]
        with self.assertRaises(HTTPError):
            submit_strategy(self.path, 'test-token')
        self.assertEqual(open_url.call_count, 2)

    @patch('submit_strategy.urlopen')
    def test_rejects_invalid_input_before_network(self, open_url):
        for filename, source, token in [('file.txt', b'x', 'token'), ('empty.py', b'', 'token'), ('ok.py', b'x', ' ')]:
            with self.subTest(filename=filename):
                path = self.path.parent / filename
                path.write_bytes(source)
                with self.assertRaises(ValueError):
                    submit_strategy(path, token)
        open_url.assert_not_called()


if __name__ == '__main__':
    unittest.main()
