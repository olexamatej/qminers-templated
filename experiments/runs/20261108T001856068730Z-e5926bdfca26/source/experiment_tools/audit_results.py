"""Read-only inventory of development evidence across explicitly supplied checkouts.

Run: python -m experiment_tools.audit_results --root PATH [--root PATH ...]
     --dataset SHA256 --output FILE.json
Manual files are retained as evidence, never promoted into verified cohorts.
"""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from .reporting import score_context, full_tape_cell
from .workflow import comparison_context


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())


def inventory(roots, dataset):
    central, manual, reports, errors, excluded = {}, {}, set(), [], 0
    for root in map(Path, roots):
        reports.update(p.parent.name for p in (root / 'experiments').glob('r2-*/README.md'))
        for path in sorted((root / 'experiments/runs').glob('*/request.json')):
            try:
                raw = path.read_bytes()
                request = json.loads(raw)
                if request.get('final') or request.get('segment', {}).get('name') == 'test':
                    excluded += 1
                    continue
                candidate = request['candidate']
                if candidate.get('dataset') != dataset:
                    continue
                outcome_path = path.with_name('outcome.json')
                outcome_raw = outcome_path.read_bytes() if outcome_path.exists() else b'{}'
                key = (path.parent.name, digest(raw), digest(outcome_raw))
                if key in central:
                    central[key]['copies'] += 1
                    continue
                outcome = json.loads(outcome_raw)
                context = score_context(request, outcome)
                cohort, reason = None, None
                if request.get('evidence_origin') == 'remote-http-client-receipt-v1':
                    reason = 'remote receipt lacks original worker provenance'
                elif outcome.get('status') != 'completed' or context['issues']:
                    reason = 'unfinished or inconsistent score'
                else:
                    try:
                        comparable = comparison_context(request, outcome)
                        required = ['execution_source', 'environment', 'backend', 'execution_config', 'account_mode']
                        if request.get('evaluation'):
                            required.append('plan_sha256')
                        for field in required:
                            if not comparable.get(field) or comparable[field] in ('unknown', 'unrecorded'):
                                raise KeyError(field)
                        comparable.update(fit=context['fit'], model_available_us=request.get('evaluation', {}).get('model_available_us'))
                        cohort = fingerprint(comparable)
                    except (KeyError, TypeError) as error:
                        reason = f'missing comparison evidence: {error}'
                central[key] = {
                    'run': path.parent.name, 'path': str(path.parent), 'copies': 1,
                    'request_sha256': digest(raw), 'outcome_sha256': digest(outcome_raw),
                    'experiment': request['hypothesis']['id'], 'candidate': candidate['candidate'],
                    'strategy': candidate.get('strategy'), 'params': candidate.get('params'),
                    'status': outcome.get('status', 'unfinished'), 'metrics': outcome.get('metrics', {}),
                    'context': context, 'cohort': cohort, 'comparison_gap': reason,
                    'fold_pnl': [f.get('metrics', f).get('pnl') for f in outcome.get('folds', [])],
                    'full_tape_observation': full_tape_cell(request, outcome),
                }
            except (OSError, ValueError, KeyError, TypeError) as error:
                errors.append({'path': str(path), 'error': str(error)})
        # Only known development sweep locations; never crawl reserved run trees.
        for pattern in ('r2-*/results/*.jsonl', 'r2-*/sweep/*.jsonl', 'r2-*/results.jsonl'):
            for path in sorted((root / 'experiments').glob(pattern)):
                if any(word in path.name.lower() for word in ('final', 'test')):
                    continue
                try:
                    raw = path.read_bytes()
                    sha = digest(raw)
                    if sha in manual:
                        manual[sha]['copies'] += 1
                        continue
                    records = []
                    for line_number, line in enumerate(raw.splitlines(), 1):
                        if not line.strip():
                            continue
                        try:
                            records.append(json.loads(line))
                        except ValueError as error:
                            errors.append({'path': str(path), 'line': line_number, 'error': str(error)})
                    manual[sha] = {'path': str(path), 'sha256': sha, 'copies': 1, 'records': records,
                                   'comparison_gap': 'manual evidence: consult source report; no automatic cohort'}
                except OSError as error:
                    errors.append({'path': str(path), 'error': str(error)})
    counts = Counter(r['run'] for r in central.values())
    for record in central.values():
        if counts[record['run']] > 1:
            record.update(cohort=None, comparison_gap='conflicting snapshots of same run ID')
    rows = list(central.values())
    manual_ids = {r.get('run_id') for f in manual.values() for r in f['records'] if isinstance(r, dict)} - {None}
    return {
        'schema_version': 1, 'captured_utc': datetime.now(timezone.utc).isoformat(),
        'dataset': dataset, 'roots': list(map(str, roots)),
        'coverage': {'central_run_ids': len(counts), 'central_versions': len(rows),
                     'manual_files_by_content': len(manual),
                     'manual_rows_in_file_snapshots': sum(len(f['records']) for f in manual.values()),
                     'manual_run_ids_also_central': len(manual_ids & counts.keys()),
                     'registered_r2_reports': len(reports), 'reserved_request_copies_skipped': excluded,
                     'protocol_counts': dict(Counter(r['context']['protocol'] for r in rows)),
                     'comparable_rows': sum(r['cohort'] is not None for r in rows)},
        'limitations': ['Local worktrees only; no claim that inaccessible remote jobs were inspected.',
                       'Live files are captured individually, not in an atomic global snapshot.',
                       'Manual rows and central runs overlap; do not add their counts.',
                       'Multiple versions of a live manual file may overlap; content identity is not trial identity.',
                       'A cohort identifies matching recorded conditions, not independence or absence of selection bias.'],
        'central': rows, 'manual': list(manual.values()), 'reports': sorted(reports), 'errors': errors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, action='append', required=True)
    parser.add_argument('--dataset', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = inventory(args.root, args.dataset)
    # Each audit is a new artifact; never replace an earlier captured audit.
    with args.output.open('x') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({'output': str(args.output), **result['coverage'], 'errors': len(result['errors'])}))


if __name__ == '__main__':
    main()
