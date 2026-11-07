import copy
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from check_splits import read_times, validate


class SplitChecks(unittest.TestCase):
    def setUp(self):
        self.times = [0, 9, 10, 10, 19]
        self.manifest = {
            'schema_version': 1, 'purpose': 'development_only', 'final_evaluation': None,
            'dataset': {'exposure': 'already_explored', 'sha256': 'fixture', 'rows': 5,
                        'first_us': 0, 'last_us': 19},
            'blocks': [{'id': 'A', 'start_us': 0, 'end_us': 10, 'rows': 2},
                       {'id': 'B', 'start_us': 10, 'end_us': 20, 'rows': 3}],
            'walk_forward': [{'train': ['A'], 'validation': ['B']}],
        }

    def test_boundary_ties_stay_together_and_last_event_is_included(self):
        self.assertEqual(validate(self.manifest, self.times, 'fixture'), {'A': 2, 'B': 3})

    def test_translating_the_clock_preserves_assignment(self):
        for shift in (1, 900_000_000, 10**12):
            m = copy.deepcopy(self.manifest)
            for key in ('first_us', 'last_us'):
                m['dataset'][key] += shift
            for b in m['blocks']:
                b['start_us'] += shift
                b['end_us'] += shift
            self.assertEqual(validate(m, [t + shift for t in self.times], 'fixture'), {'A': 2, 'B': 3})

    def test_rejects_gap_overlap_or_dropped_endpoint(self):
        for index, field, value in ((1, 'start_us', 9), (1, 'start_us', 11), (1, 'end_us', 19)):
            with self.subTest(field=field, value=value):
                m = copy.deepcopy(self.manifest)
                m['blocks'][index][field] = value
                with self.assertRaises(ValueError):
                    validate(m, self.times, 'fixture')

    def test_rejects_contaminated_final(self):
        self.manifest['final_evaluation'] = ['B']
        with self.assertRaisesRegex(ValueError, 'unseen final'):
            validate(self.manifest, self.times, 'fixture')

    def test_rejects_reversed_and_reused_fold(self):
        for train, validation in ((['B'], ['A']), (['A'], ['A'])):
            self.manifest['walk_forward'] = [{'train': train, 'validation': validation}]
            with self.assertRaises(ValueError):
                validate(self.manifest, self.times, 'fixture')

    def test_rejects_changed_content_and_time_order(self):
        with self.assertRaisesRegex(ValueError, 'checksum'):
            validate(self.manifest, self.times, 'changed')
        with self.assertRaisesRegex(ValueError, 'timestamps decrease'):
            validate(self.manifest, [0, 10, 9, 10, 19], 'fixture')

    def test_reads_plain_and_gzip_with_engine_time_units(self):
        data = b'Time,Price\n0.000000,99\n0.000009,100\n0.000010,100\n0.000010,101\n0.000019,101\n'
        with tempfile.TemporaryDirectory() as directory:
            for name, content in (('fixture.csv', data), ('fixture.csv.gz', gzip.compress(data))):
                path = Path(directory) / name
                path.write_bytes(content)
                times, digest = read_times(path)
                self.assertEqual(times, self.times)
                self.assertEqual(digest, hashlib.sha256(content).hexdigest())

    def test_actual_sample_manifest(self):
        here = Path(__file__).resolve().parent
        manifest = json.loads((here / 'sample_splits.json').read_text())
        times, digest = read_times(here.parents[1] / manifest['dataset']['path'])
        self.assertEqual(validate(manifest, times, digest), {'A': 12970, 'B': 13552, 'C': 13580, 'D': 13656})


if __name__ == '__main__':
    unittest.main()
