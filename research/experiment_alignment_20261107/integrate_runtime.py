"""Integrate verified alignment receipts into the existing campaign state."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'research/experiment_alignment_20261107'
RUNTIME = ROOT / 'research/round1_execution_20261107/runtime.json'


def main():
    results = json.loads((BASE / 'results.json').read_text())
    if not results['all_completed'] or results['comparison_error']:
        raise ValueError('The common replay cohort must complete before integration')
    state = json.loads(RUNTIME.read_text())
    if state.get('alignment_audit', {}).get('results'):
        raise ValueError('Alignment already integrated; do not replace campaign state')
    before = BASE / 'runtime-before-alignment-integration.json'
    with before.open('xb') as stream:
        stream.write(RUNTIME.read_bytes())
    by_report = {}
    for row in results['results']:
        for alias in row['aliases']:
            report = re.sub(r'-r\d+$', '', alias['hypothesis_revision'])
            by_report.setdefault(report, set()).add(row['run'])
    evidence = {}
    common = 'research/experiment_alignment_20261107/'
    for code, report in state['experiment_ids'].items():
        if report in by_report:
            evidence[code] = (common + 'results.json', sorted(by_report[report]))
    evidence['D04'] = (common + 'diagnostics-d04-native/d04-summary.json', [])
    for code in ('D07', 'S10', 'S12', 'S14', 'S15', 'S16'):
        evidence[code] = (common + f'diagnostics-results-v3/{code.lower()}.json', [])
    for code in ('R29', 'R30', 'R30M'):
        evidence[code] = (common + 'trading-diagnostics/index.json', [])
    risk = common + 'risk-checks/20261107T133411022787Z-a47cb2b24790/'
    evidence['R25'] = (risk + 'r25.json', [])
    evidence['R32'] = (risk + 'r32-v2.json', [])
    for code, (path, runs) in evidence.items():
        if not (ROOT / path).is_file():
            raise ValueError(f'Missing integrated evidence: {path}')
        for phase in ('measure', 'evaluate', 'integrate'):
            state['nodes'][f'{code}.{phase}'] = {
                'state': 'integrated' if phase == 'integrate' else 'done',
                'valid': True,
                'evidence': path if phase == 'measure' else common + 'REPORT.cs.md',
                'runs': runs,
                'verification': '2026-11-07 alignment: actual completed TRAIN receipts and source correspondence reviewed; descriptive reproduction, no new promotion or untouched holdout claim.'}
        if code in ('R25', 'R32'):
            state['nodes'][f'{code}.prepare'] = {
                'state': 'done', 'valid': True, 'evidence': risk + 'plan.json',
                'verification': 'Latency stresses preregistered before measurement; R32 explicitly retrospective reuse of already observed TRAIN outcomes.'}
    state['alignment_audit'] = {
        'results': common + 'results.json',
        'report': common + 'REPORT.cs.md',
        'previous_runtime': before.relative_to(ROOT).as_posix(),
        'scope': '25 frozen TRAIN configurations, 4 latency treatments, causal analytics, source/report archival; concurrent validation selection preserved.',
        'exposure_evidence': common + 'exposure-audit.json',
        'test_access': 'No new test run by alignment. Prior full-tape economic access independently confirmed from historical source/provenance; no untouched holdout claim.'}
    RUNTIME.write_text(json.dumps(state, indent=2) + '\n')


if __name__ == '__main__':
    main()
