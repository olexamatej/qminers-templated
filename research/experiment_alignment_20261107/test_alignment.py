from pathlib import Path
import hashlib
import json
import re
import unittest
from urllib.parse import unquote


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
MANIFEST_SHA256 = '175441cd6d01050bcd6618f60e103820fb78d9eef16afb22d83a42549ffdf448'
HEADINGS = ['Hypotéza', 'Mechanismus', 'Podmínky a metriky',
            'Výsledky a závěr', 'Historie a důkazy']


def read_json(path):
    return json.loads(path.read_text())


class AlignmentReports(unittest.TestCase):
    def test_all_original_reports_have_exact_archives(self):
        audit = read_json(HERE / 'report-audit.json')
        self.assertEqual(len(audit['reports']), 39)
        for record in audit['reports']:
            with self.subTest(report=record['report']):
                report = ROOT / record['report']
                archive = report.parent / 'archive/20261107-before-alignment.md'
                self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(),
                                 record['sha256'])

    def test_uniform_reports_and_local_links(self):
        audit = read_json(HERE / 'report-audit.json')
        reports = sorted((ROOT / 'experiments').glob('*/README.md'))
        self.assertEqual(len(reports), 40)
        for report in reports:
            with self.subTest(report=str(report)):
                text = report.read_text()
                prose = re.sub(r'<!-- experiment-catalog:begin -->.*?'
                               r'<!-- experiment-catalog:end -->', '', text,
                               flags=re.S)
                self.assertEqual(re.findall(r'^## (.*)$', prose, re.M), HEADINGS)
                for target in re.findall(r'\[[^\]]*\]\(([^\s)]+)\)', text):
                    target = unquote(target.split('#', 1)[0])
                    if not target or '://' in target or target.startswith('mailto:'):
                        continue
                    destination = report.parent / target
                    if destination.resolve() == (HERE / 'results.json').resolve():
                        if not destination.exists():
                            continue
                    self.assertTrue(destination.exists(), (str(report), target))

    def test_dataset_manifest_unchanged_from_pre_alignment_head(self):
        manifest = ROOT / 'experiments/datasets' / (DATASET + '.json')
        self.assertEqual(hashlib.sha256(manifest.read_bytes()).hexdigest(),
                         MANIFEST_SHA256)

    def test_frozen_native_payload_matches_all_plan_candidates(self):
        import tarfile
        manifest = read_json(HERE / 'native-artifacts.json')
        archive = HERE / manifest['archive']
        self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(),
                         manifest['sha256'])
        with tarfile.open(archive, 'r:gz') as bundle:
            files = {member.name: member for member in bundle.getmembers()
                     if member.isfile()}
            self.assertEqual(set(files), set(manifest['files']))
            for name, expected in manifest['files'].items():
                content = bundle.extractfile(files[name]).read()
                self.assertEqual(hashlib.sha256(content).hexdigest(), expected)
        plan = read_json(HERE / 'plan.json')
        for candidate in plan['candidates']:
            for name, expected in manifest['files'].items():
                with self.subTest(candidate=candidate['candidate'], file=name):
                    self.assertEqual(candidate['source_sha256'][name], expected)

    def test_legacy_inventory_paths_and_limits(self):
        inventory = read_json(HERE / 'legacy-reports.json')
        self.assertGreater(len(inventory['reports']), 0)
        for report in inventory['reports']:
            with self.subTest(report=report['path']):
                self.assertTrue((ROOT / report['path']).is_file())
                self.assertTrue(report['dataset'])
                self.assertTrue(report['exposure'])
                self.assertTrue(report['limitations'])


class AlignmentResults(unittest.TestCase):
    def setUp(self):
        if not (HERE / 'results.json').exists():
            self.skipTest('New alignment results.json has not been produced yet')
        self.results = read_json(HERE / 'results.json')


    def test_all_plan_candidates_and_aliases_resolved(self):
        plan = read_json(HERE / 'plan.json')
        expected = {entry['candidate']: entry for entry in plan['candidates']}
        actual = {entry['candidate']: entry for entry in self.results['results']}
        self.assertEqual(len(expected), plan['candidate_count'])
        self.assertEqual(len(actual), len(self.results['results']))
        self.assertEqual(set(actual), set(expected))
        labels = [alias['label'] for entry in expected.values()
                  for alias in entry['aliases']]
        self.assertEqual(len(labels), plan['input_count'])
        self.assertEqual(len(labels), len(set(labels)))
        for candidate, row in actual.items():
            with self.subTest(candidate=candidate):
                if row['status'] == 'orchestration-failed':
                    self.assertTrue(row['error']['message'])
                    continue
                self.assertEqual(row['aliases'], expected[candidate]['aliases'])
                self.assertEqual(row['params'], expected[candidate]['params'])
                self.assertEqual(row['effective_params'],
                                 expected[candidate]['effective_params'])
                self.assertTrue(row['run'])

    def test_common_context_metrics_and_closed_reserves(self):
        plan = read_json(HERE / 'plan.json')
        self.assertEqual(plan['dataset'], DATASET)
        self.assertEqual(plan['split'], 'train')
        self.assertEqual(plan['segment']['name'], 'train')
        self.assertEqual((plan['segment']['start_us'], plan['segment']['end_us']),
                         (8661, 7200000000))
        self.assertEqual(self.results['dataset'], DATASET)
        self.assertEqual(self.results['split'], 'train')
        source_maps = []
        completed = 0
        keys = {'pnl', 'cash', 'inventory', 'breach_penalty', 'terminal_markout',
                'drawdown_sampled', 'fills', 'own_fill_events', 'traded_volume',
                'abs_inventory_q50', 'abs_inventory_q95', 'closed_position_cycles'}
        for row in self.results['results']:
            with self.subTest(candidate=row['candidate']):
                if 'run' not in row:
                    self.assertEqual(row['status'], 'orchestration-failed')
                    continue
                directory = ROOT / 'experiments/runs' / row['run']
                request = read_json(directory / 'request.json')
                self.assertFalse(request['final'])
                self.assertEqual(request['segment'], plan['segment'])
                self.assertEqual(request['dataset']['id'], DATASET)
                self.assertEqual(request['environment'], plan['environment'])
                self.assertEqual(request['expected_backend'], 'simulator._engine_native')
                self.assertEqual(request['account_mode'],
                                 'flat-cold-start-market-history-eof-drain-v1')
                source_maps.append({name: digest for name, digest in
                                    request['candidate']['source_sha256'].items()
                                    if not name.startswith('research/experiment_alignment_20261107/source/')})
                outcome = read_json(directory / 'outcome.json')
                self.assertEqual(outcome, row['outcome'])
                self.assertEqual(outcome['status'], row['status'])
                if row['status'] != 'completed':
                    self.assertTrue(outcome.get('error') or outcome.get('exit_code')
                                    or outcome.get('failure'))
                    continue
                completed += 1
                self.assertEqual(outcome['backend'], 'simulator._engine_native')
                self.assertEqual(outcome['exit_code'], 0)
                self.assertEqual(outcome['measured_events'], 2646627)
                self.assertTrue(keys <= set(outcome['metrics']))
                config = outcome['execution_config']
                expected_config = {'order_accept_delay_ms': 5, 'public_depth': 20,
                                   'max_position': 100, 'max_potential_position': 1000,
                                   'position_breach_penalty_per_second': 10000}
                for key, value in expected_config.items():
                    self.assertEqual(config[key], value, key)
                metrics = outcome['metrics']
                self.assertEqual(metrics['cash'] + metrics['terminal_markout']
                                 - metrics['breach_penalty'], metrics['pnl'])
                expected_ratio = (metrics['pnl'] / metrics['traded_volume']
                                  if metrics['traded_volume'] else None)
                self.assertEqual(row['pnl_per_traded_lot'], expected_ratio)
        self.assertGreater(completed, 0)
        for source_map in source_maps[1:]:
            self.assertEqual(source_map, source_maps[0])
        if self.results['all_completed']:
            self.assertEqual(completed, len(self.results['results']))
            self.assertIsNone(self.results['comparison_error'])
            self.assertIsNotNone(self.results['comparison'])


if __name__ == '__main__':
    unittest.main()
