import gzip
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC=importlib.util.spec_from_file_location('imported_replays',Path(__file__).with_name('imported_replays.py'))
module=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(module)


class BulkArchival(unittest.TestCase):
    def test_roundtrip_preserves_outcome_hash_and_small_analysis_ledgers(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);logs=root/'logs/experiments/attempt';logs.mkdir(parents=True)
            content=b'header\n'+b'row,1,2,3\n'*100
            for name in ('run.jsonl','events.csv','book_deltas.csv','trades.csv','fills.csv','pnl.csv'):
                (logs/name).write_bytes(content)
            expected=hashlib.sha256(content).hexdigest()
            outcome={'output_sha256':{name:expected for name in ('run.jsonl','events.csv','book_deltas.csv','trades.csv')}}
            receipt=module.archive_logs(root,'attempt',outcome)
            self.assertEqual(len(receipt),4)
            for item in receipt:
                self.assertFalse((root/item['original_path']).exists())
                with gzip.open(root/item['archive_path'],'rb') as stream:self.assertEqual(stream.read(),content)
                self.assertEqual(item['original_sha256'],expected)
                self.assertTrue(item['outcome_hash_verified'])
            self.assertEqual((logs/'fills.csv').read_bytes(),content)
            self.assertEqual((logs/'pnl.csv').read_bytes(),content)
            self.assertEqual(outcome['output_sha256']['trades.csv'],expected)

    def test_hash_mismatch_preserves_raw_evidence_and_refuses_archival(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);logs=root/'logs/experiments/attempt';logs.mkdir(parents=True)
            raw=logs/'run.jsonl';raw.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'changed before archival'):
                module.archive_logs(root,'attempt',{'output_sha256':{'run.jsonl':'0'*64}})
            self.assertEqual(raw.read_bytes(),b'changed')
            self.assertFalse(raw.with_name('run.jsonl.gz').exists())
