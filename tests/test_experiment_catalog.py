"""Consumer checks for generated views, including the original campaign drift."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from experiment_tools.catalog import BEGIN, catalog

PROJECT = Path(__file__).resolve().parents[1]


class Catalog(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.identifier = 'r1-20261107-121500z-d01'
        self.report = self.root / 'experiments' / self.identifier / 'README.md'
        self.report.parent.mkdir(parents=True)
        self.report.write_text(f'# {self.identifier} — Původ dat\n\nPůvodní hypotéza.\n')
        self.index = self.root / 'experiments/README.md'
        self.index.write_text('# Experimenty\n\nRuční vysvětlení.\n')
        self.runtime = self.root / 'research/campaign/runtime.json'
        self.state = {'experiment_ids': {'D01': self.identifier},
                      'nodes': {'D01.prepare': {'state': 'planned'}}}
        self.save_state()

    def save_state(self):
        self.runtime.parent.mkdir(parents=True, exist_ok=True)
        self.runtime.write_text(json.dumps(self.state))

    def run_record(self, run='run-001', status='completed', final=False, pnl=12, attribution=None):
        directory = self.root / 'experiments/runs' / run
        directory.mkdir(parents=True)
        request = {'hypothesis': {'id': self.identifier}, 'final': final,
                   'segment': {'name': 'test' if final else 'train'},
                   'candidate': {'candidate': 'C001', 'dataset': 'a' * 64}}
        if attribution:
            request['attribution'] = attribution
        (directory / 'request.json').write_text(json.dumps(request))
        if final:
            (directory / 'outcome.json').write_text('DO NOT OPEN THIS RESERVED RESULT')
        elif status is not None:
            outcome = {'status': status}
            if status == 'completed':
                outcome['metrics'] = {'pnl': pnl, 'drawdown_sampled': 3, 'breach_penalty': 0}
            (directory / 'outcome.json').write_text(json.dumps(outcome))
        return directory

    def test_active_registry_drives_navigation_and_rejects_source_drift(self):
        import hashlib
        source = self.root / 'strategies/model.py'
        source.parent.mkdir()
        source.write_text('source version one\n')
        registry = {'schema_version':1,'models':[{'id':'incumbent','strategy':'strategies/model.py',
                    'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
                    'role':'baseline','purpose':'Compare new work against this frozen model.'}]}
        (source.parent/'active.json').write_text(json.dumps(registry))
        catalog(self.root,write=True)
        self.assertIn('[incumbent](../strategies/model.py)', self.index.read_text())
        self.assertEqual(catalog(self.root),[])
        stray = source.parent / 'forgotten-prototype.py'
        stray.write_text('unregistered prototype\n')
        with self.assertRaisesRegex(ValueError,'Non-active models'):
            catalog(self.root)
        stray.unlink()
        source.write_text('source version two\n')
        with self.assertRaisesRegex(ValueError,'identity changed'):
            catalog(self.root)

    def test_check_is_read_only_and_write_is_repeatable_preserving_prose(self):
        before = self.index.read_text(), self.report.read_text()
        self.assertEqual(len(catalog(self.root)), 2)
        self.assertEqual(before, (self.index.read_text(), self.report.read_text()))
        catalog(self.root, write=True)
        self.assertEqual(catalog(self.root), [])
        self.assertIn('Původní hypotéza.', self.report.read_text())
        self.assertIn('Ruční vysvětlení.', self.index.read_text())
        self.assertEqual(catalog(self.root, write=True), [])

    def test_original_774f77b_error_stale_report_disagrees_with_accepted_preparation(self):
        # Actual stale fields retained in campaign reports after 774f77b.
        self.report.write_text(self.report.read_text() +
            '\nplanned; not run. Implementace, přesné parametry a ověření budou připojeny před měřením.\n'
            '\nnot run / pending. Zdrojové request/outcome zůstanou v trackeru.\n')
        evidence = self.report.parent / 'verification.json'
        evidence.write_text('{}')
        catalog(self.root, write=True)
        self.state['nodes']['D01.prepare'] = {
            'state': 'done', 'evidence': str(evidence.relative_to(self.root))}
        self.save_state()
        stale = catalog(self.root)
        self.assertIn('experiments/README.md', stale)
        self.assertIn(str(self.report.relative_to(self.root)), stale)
        catalog(self.root, write=True)
        self.assertIn('[Hotovo](verification.json)', self.report.read_text())
        self.assertNotIn('planned; not run', self.report.read_text())
        self.assertNotIn('not run / pending', self.report.read_text())
        self.assertEqual(catalog(self.root), [])

    def test_all_attempts_are_visible_without_selecting_only_the_winner(self):
        self.run_record(pnl=-20)
        self.run_record('run-002', status='failed')
        self.run_record('run-003', status=None)
        self.run_record('reserved', final=True)
        catalog(self.root, write=True)
        text = self.report.read_text()
        for expected in ('run-001', '-20', 'run-002', 'Selhalo', 'run-003', 'Nedokončeno'):
            self.assertIn(expected, text)
        self.assertNotIn('reserved', text)
        self.assertIn('| 3 |', self.index.read_text())

    def test_new_outcome_invalidates_both_views(self):
        catalog(self.root, write=True)
        directory = self.run_record(status=None)
        catalog(self.root, write=True)
        (directory / 'outcome.json').write_text(json.dumps({'status': 'completed', 'metrics': {'pnl': 8}}))
        # The index count is unchanged, but the report's result must be refreshed.
        self.assertIn(str(self.report.relative_to(self.root)), catalog(self.root))
        catalog(self.root, write=True)
        self.assertIn('| 8 |', self.report.read_text())

    def test_missing_worker_output_is_not_presented_as_completed_measurement(self):
        self.state['nodes']['D01.measure'] = {
            'state': 'done', 'run': 'not-integrated',
            'evidence': 'experiments/runs/not-integrated/outcome.json'}
        self.save_state()
        catalog(self.root, write=True)
        self.assertIn('Čeká na převzetí důkazu', self.index.read_text())
        self.assertIn('Čeká na převzetí důkazu', self.report.read_text())

    def test_invalid_owners_states_and_missing_reports_are_rejected(self):
        other = self.root / 'research/other/runtime.json'
        other.parent.mkdir(parents=True)
        other.write_text(json.dumps(self.state))
        with self.assertRaisesRegex(ValueError, 'multiple campaign owners'):
            catalog(self.root)
        other.unlink()
        self.state['nodes']['D01.prepare']['state'] = 'invented'
        self.save_state()
        with self.assertRaisesRegex(ValueError, 'Unknown campaign state'):
            catalog(self.root)
        self.state['nodes']['D01.prepare']['state'] = 'planned'
        self.save_state()
        self.report.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing experiment reports'):
            catalog(self.root)

    def test_new_reports_are_discovered_without_a_manual_index_row(self):
        catalog(self.root, write=True)
        new = self.root / 'experiments/r1-20261107-130000z-new/README.md'
        new.parent.mkdir()
        new.write_text('# Nový pokus\n\nHypotéza.\n')
        self.assertIn('experiments/README.md', catalog(self.root))
        catalog(self.root, write=True)
        self.assertIn('Nový pokus', self.index.read_text())
        self.assertIn(BEGIN, new.read_text())

    def test_backfilled_and_recorded_attribution_reach_both_views(self):
        (self.root / 'experiments/attribution.json').write_text(json.dumps({self.identifier: [
            {'member': 'Ann', 'model': 'gpt-x', 'reasoning_effort': 'high', 'confidence': 'guess', 'source': 'commits'}]}))
        self.run_record(attribution={'member': 'Bob', 'model': 'claude-opus-5-5', 'reasoning_effort': 'max'})
        self.run_record('run-002')
        catalog(self.root, write=True)
        index, report = self.index.read_text(), self.report.read_text()
        self.assertIn('Ann · gpt-x · high (odhad); Bob · claude-opus-5-5 · max', index)
        self.assertIn('[attribution.json](../attribution.json): commits', report)
        self.assertIn('| C001 | Bob · claude-opus-5-5 · max |', report)
        self.assertIn('| C001 | — |', report)

    def test_manual_index_fragments_are_rejected(self):
        (self.report.parent / 'index-row.md').write_text('| planned | not run |\n')
        with self.assertRaisesRegex(ValueError, 'Remove obsolete index-row.md'):
            catalog(self.root)

    def test_cli_fails_on_stale_views_and_names_the_repair(self):
        command = [sys.executable, str(PROJECT / 'experiment.py'), '--root', str(self.root), 'catalog']
        result = subprocess.run([*command, '--check'], text=True, capture_output=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('catalog --write', result.stderr)
        result = subprocess.run([*command, '--write'], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run([*command, '--check'], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)


class RepositoryCatalog(unittest.TestCase):
    def test_checked_in_views_match_their_sources(self):
        self.assertEqual(catalog(PROJECT), [], 'Run python experiment.py catalog --write')


if __name__ == '__main__':
    unittest.main()
