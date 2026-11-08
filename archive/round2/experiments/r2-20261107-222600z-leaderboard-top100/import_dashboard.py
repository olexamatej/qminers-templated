"""Publish the saved 100 + 6 replay receipts without running or uploading strategies.

Original worker evidence stays in this report. Dashboard records use the existing
partial HTTP receipt format because the complete worker source bundles and fold
curves were not exported. Preserve original evaluation attribution; Lukas owns the
separate continuous replay evidence.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess


REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
EXPERIMENT = REPORT.name


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    content = (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()
    if path.exists() and path.read_bytes() == content:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def main():
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hypothesis = dict(
        id=EXPERIMENT, revision=1, created_utc='2026-11-07T22:26:00+00:00',
        claim='Frozen runner top 100 and six new leaders: original five-fold evaluations with continuous full-tape audits.',
        rationale='User-requested publication of existing evidence; exact uploaded policies, no refitting or new measurements.',
        success_criterion='Publish every saved completed evaluation with matching source/data identity and separate full-tape PnL.',
        parent=None, change_reason=None, based_on_runs=[])
    save(ROOT / 'experiments/hypotheses' / EXPERIMENT / 'r1.json', hypothesis)
    audits = {}
    imported = existing = 0
    for batch in (REPORT, REPORT / 'new-top10-20261107T225006Z'):
        provenance = read(batch / 'provenance.json')
        verification = read(batch / 'verification.json')
        for selected in read(batch / 'selected.json'):
            job, run_id = selected['job'], selected['run']
            evidence = batch / 'runs' / job
            original = read(evidence / 'experiments/runs' / run_id / 'request.json')
            response = read(evidence / 'original-response.json')
            outcome = read(evidence / 'experiments/runs' / run_id / 'outcome.json')
            source = (evidence / 'strategy.py').read_bytes()
            digest = hashlib.sha256(source).hexdigest()
            assert digest == selected['source_sha256'] == original['candidate']['source_sha256']['strategy.py']
            assert response['run'] == run_id and response['outcome'] == outcome
            assert outcome['status'] == 'completed' and outcome['completed_folds'] == outcome['planned_folds'] == 5
            assert outcome['metrics'] == selected['metrics']
            assert original['dataset']['id'] == provenance['dataset_sha256']
            assert original['dataset'] == read(ROOT / 'experiments/datasets' / (provenance['dataset_sha256'] + '.json'))
            full = read(evidence / 'full/outcome.json')
            result = read(evidence / 'full/result.json')
            assert full['status'] == 'completed' and full['exit_code'] == 0
            assert full['source_sha256'] == digest and full['metrics'] == result
            assert full['events'] == original['dataset']['rows'] == provenance['events']
            for name in ('outcome.json', 'result.json', 'metadata.json', 'pnl.csv'):
                relative = f'runs/{job}/full/{name}'
                assert hashlib.sha256((batch / relative).read_bytes()).hexdigest() == verification['output_sha256'][relative]
            directory = ROOT / 'experiments/runs' / run_id
            if (directory / 'request.json').exists():
                receipt = read(directory / 'request.json')
                assert read(directory / 'outcome.json')['metrics'] == outcome['metrics']
                existing += 1
            else:
                label = re.sub('[^A-Za-z0-9_-]+', '-', selected['hypothesis'].split(':')[0]).strip('-')[:85]
                candidate = {**original['candidate'], 'candidate': f'{label}-{job[:10]}',
                             'hypothesis_revision': EXPERIMENT + '-r1', 'source_sha256': {'strategy.py': digest}}
                receipt = dict(
                    id=run_id, created_utc=original['created_utc'], candidate=candidate,
                    hypothesis={**hypothesis, 'claim': selected['hypothesis']},
                    dataset=original['dataset'], segment=original['segment'], parent=None, final=False,
                    attribution=original['attribution'], evaluation=original['evaluation'],
                    account_mode=original['account_mode'], environment={'remote_environment_not_exported': True},
                    evidence_origin='remote-http-client-receipt-v1', remote_job=job, local_source_commit=commit,
                    source_evidence=str(evidence.relative_to(ROOT)),
                    limitation='Imported client receipt from saved export. Original request/outcome retained in source_evidence; complete worker source bundle and fold curves are unavailable.')
                save(directory / 'request.json', receipt)
                save(directory / 'remote-response.json', response)
                save(directory / 'outcome.json', outcome)
                (directory / 'source').mkdir(exist_ok=True)
                (directory / 'source/strategy.py').write_bytes(source)
                imported += 1
            candidate = receipt['candidate']
            assert candidate['source_sha256'][candidate['strategy']] == digest
            assert candidate['params'] == original['candidate']['params'] and candidate['seed'] == original['candidate']['seed']
            experiment = receipt['hypothesis']['id']
            path = ROOT / 'experiments' / experiment / 'whole-dataset-results.json'
            if path not in audits:
                audits[path] = read(path) if path.exists() else {'provenance': 'Saved continuous native replays by LufyCZ / gpt-6.1-sol / high; see leaderboard-top100 report. Already-explored Round 2 development data, not holdout evidence.', 'results': {}}
            record = dict(
                dataset=candidate['dataset'], strategy_sha256=digest, params=candidate['params'], seed=candidate['seed'],
                pnl=result['pnl'], source=str((evidence / 'full/result.json').relative_to(ROOT)),
                attribution=provenance['attribution'])
            previous = audits[path]['results'].get(candidate['candidate'])
            if previous is None:
                audits[path]['results'][candidate['candidate']] = record
            else:
                assert all(previous[key] == record[key] for key in ('dataset', 'strategy_sha256', 'params', 'seed', 'pnl'))
                if previous.get('source') != record['source']:
                    corroboration = {key: record[key] for key in ('source', 'attribution')}
                    others = previous.setdefault('corroborating_replays', [])
                    if corroboration not in others:
                        others.append(corroboration)
    for path, audit in audits.items():
        save(path, audit)
    print(json.dumps(dict(imported=imported, reused=existing, full_tape_results=imported + existing)))


if __name__ == '__main__':
    main()
