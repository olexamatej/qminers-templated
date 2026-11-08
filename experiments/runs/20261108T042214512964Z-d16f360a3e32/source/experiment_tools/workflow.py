"""Small conveniences over the immutable store; no Git or evaluation side effects."""

import importlib
import importlib.metadata
import sys
import tomllib

from .models import CandidateSpec
from .runner import git_state
from .store import checked_id, digest, json_bytes, publish, read_json


def doctor(store, dataset_id=None):
    checks = []

    def check(name, ok, detail):
        checks.append({'name': name, 'ok': ok, 'detail': detail})

    check('python', sys.version_info[:2] == (3, 13), sys.version.split()[0])
    try:
        from packaging.requirements import Requirement
        project = tomllib.loads((store.root / 'pyproject.toml').read_text())['project']
        for text in project['dependencies']:
            requirement = Requirement(text)
            try:
                version = importlib.metadata.version(requirement.name)
                module = {'scikit-learn': 'sklearn'}.get(requirement.name, requirement.name.replace('-', '_'))
                importlib.import_module(module)
                check(requirement.name, version in requirement.specifier, f'{version}; expected {requirement.specifier}')
            except Exception as error:
                check(requirement.name, False, str(error))
    except (ImportError, OSError, KeyError, ValueError) as error:
        check('dependencies', False, f'{error}; run uv sync --frozen')
    ids = [dataset_id] if dataset_id else [p.stem for p in sorted((store.base / 'datasets').glob('*.json'))]
    if not ids:
        check('dataset', False, 'No locked dataset; register one with dataset')
    for identifier in ids:
        try:
            dataset = store.dataset(identifier)
            cached = store.root / 'data/snapshots' / f'{dataset.id}.csv'
            check(f'dataset:{identifier}', digest(cached) == dataset.id, str(cached))
        except (OSError, ValueError, KeyError) as error:
            check(f'dataset:{identifier}', False, f'{error}; restore with cache')
    return {'ready': all(c['ok'] for c in checks), 'checks': checks, 'git': git_state(store.root)}


def scaffold(store, identifier, dataset_id, attribution, baseline=None):
    identifier = checked_id(identifier)
    dataset = store.dataset(dataset_id)
    candidate = CandidateSpec(candidate=f'{identifier}-C001', hypothesis_revision=f'{identifier}-r1',
                              dataset=dataset.id, strategy=f'experiments/{identifier}/strategy.py')
    baseline_text = 'TODO: baseline measured under identical conditions'
    if baseline:
        request = store.request(baseline)
        if request['final'] or request['segment']['name'] == 'test':
            raise ValueError('A final test cannot serve as a development baseline')
        store.completed(baseline)
        if request['dataset']['id'] != dataset.id:
            raise ValueError('Baseline uses another dataset')
        baseline_text = f'[baseline {baseline}](../runs/{baseline}/outcome.json)'
    report = (store.base / 'TEMPLATE.md').read_text().replace('<id>', identifier)
    report = report.replace('(WORKFLOW.cs.md)', '(../WORKFLOW.cs.md)')
    # Fill the header row only; the progress-table placeholders stay for each later attempt.
    report = report.replace('| <člen> / <model> / <effort> |',
                            f'| {attribution.member} / `{attribution.model}` / `{attribution.reasoning_effort}` |', 1)
    report = report.replace('<súbor, commit/hash a parametre; žiadny tichý výber podľa výsledku>', baseline_text)
    report = report.replace('<pôvod, kolo, sample/public/private, časový rozsah, čo sme už videli>',
                            f'[locked dataset](../datasets/{dataset.id}.json); {dataset.provenance}')
    strategy = (store.root / 'strategies/template_strategy.py').read_bytes()
    directory = store.base / identifier
    directory.mkdir(exist_ok=False)
    hypothesis = {'id': identifier, 'revision': 1, 'claim': '', 'rationale': '', 'success_criterion': ''}
    for name, content in {'README.md': report.encode(), 'strategy.py': strategy,
                          'hypothesis.json': json_bytes(hypothesis),
                          'candidate.json': json_bytes(candidate.model_dump())}.items():
        publish(directory / name, content)
    return {'directory': str(directory), 'registered': False,
            'next': ['Fill hypothesis.json (claim, rationale, success_criterion, based_on_runs=[<baseline run>]) '
                     'and the report; nothing was registered or run.',
                     f'Edit experiments/{identifier}/strategy.py; expose knobs as constructor keywords.',
                     f'python experiment.py try {identifier} --variant <name>:KEY=VALUE ... '
                     '(publishes, registers, runs five expanding folds inside train, compares, records).',
                     'Prefer idea when an existing measured run is the parent: it copies the frozen source.']}


def comparison_context(request, outcome):
    if request.get('evaluation'):
        plan = request['evaluation']
        # experiment.py is only the CLI dispatcher (the worker entry is one call into
        # evaluation.worker), so adding commands must not orphan every earlier run.
        execution_modules = {'experiment_tools/maker_value.py', 'build_native.py', 'experiment_tools/evaluation.py',
                             'experiment_tools/hb25.py', 'experiment_tools/hb25_history.py', 'experiment_tools/hb8.py', 'experiment_tools/yx_policy.py', 'experiment_tools/yx_models.py', 'experiment_tools/signal_observer.py', 'experiment_tools/tox.py', 'experiment_tools/cache.py', 'experiment_tools/time_splits.py',
                             'experiment_tools/execution_observer.py', 'experiment_tools/forecast_observer.py',
                             'experiment_tools/runner.py', 'experiment_tools/trade_prediction.py'}
        execution_source = {k: v for k, v in request['candidate']['source_sha256'].items()
                            if k.startswith('simulator/') or k in execution_modules}
        return {'protocol': plan['protocol'], 'dataset': request['dataset']['id'],
                'plan_sha256': plan['plan_sha256'], 'account_mode': request['account_mode'],
                'environment': request['environment'], 'backend': outcome['backend'],
                'execution_config': outcome['execution_config'], 'execution_source': execution_source}
    config = {k: v for k, v in outcome['execution_config'].items()
              if not k.endswith('_log_path') and k not in ('show_progress', 'progress_fd', 'min_log_level')}
    source = {k: v for k, v in request['candidate']['source_sha256'].items()
              if k.startswith('simulator/') or k == 'experiment_tools/runner.py'}
    return {'protocol': 'legacy-single-window-v1', 'dataset': request['dataset']['id'], 'segment': request['segment'],
            'account_mode': request['account_mode'], 'environment': request['environment'],
            'backend': outcome.get('backend', 'unrecorded'),
            'execution_config': config, 'execution_source': source,
            'measured_events': outcome['measured_events'], 'last_market_event_us': outcome['last_market_event_us']}


def compare(store, runs, baseline, paired_stats=True):
    identifiers = list(dict.fromkeys([baseline, *runs]))
    # Inspect requests before any result: this command never opens final/test outcomes.
    requests = {identifier: store.request(identifier) for identifier in identifiers}
    if any(r['final'] or r['segment']['name'] == 'test' for r in requests.values()):
        raise ValueError('Final/test runs are excluded from development comparisons')
    if any(r.get('evidence_origin') == 'remote-http-client-receipt-v1' for r in requests.values()):
        raise ValueError('Remote HTTP receipts lack original worker provenance; a verified comparison is unavailable')
    rows = []
    context = None
    for identifier, request in requests.items():
        outcome = read_json(store.run_dir(identifier) / 'outcome.json')
        if outcome['status'] != 'completed':
            raise ValueError(f'{identifier}: not completed; inspect list/history for failures')
        current = comparison_context(request, outcome)
        if context is None:
            context = current
            baseline_pnl = outcome['metrics']['pnl']
        different = [key for key in context.keys() | current.keys() if context.get(key) != current.get(key)]
        if different:
            raise ValueError(f'{identifier}: incompatible with baseline: {", ".join(different)}')
        row = {'run': identifier, 'candidate': request['candidate']['candidate'],
                     'params': request['candidate']['params'], 'metrics': outcome['metrics'],
                     'delta_pnl': outcome['metrics']['pnl'] - baseline_pnl,
                     'runtime_seconds': outcome['runtime_seconds'], 'actual_end_us': outcome.get('actual_end_us')}
        if request.get('evaluation'):
            if outcome['completed_folds'] != outcome['planned_folds'] or len(outcome['folds']) != outcome['planned_folds']:
                raise ValueError('Walk-forward evaluation is incomplete')
            if identifier == baseline:
                baseline_folds = outcome['folds']
            row['fit'] = request['evaluation']['fit']
            row['folds'] = [{'fold': f['fold'], 'pnl': f['metrics']['pnl'],
                             'delta_pnl': f['metrics']['pnl'] - b['metrics']['pnl']}
                            for f, b in zip(outcome['folds'], baseline_folds, strict=True)]
            if identifier != baseline and paired_stats:
                from .paired import paired
                try:
                    row['paired'] = paired(store, identifier, baseline, regimes=False)
                except (ValueError, OSError, KeyError) as error:
                    row['paired'] = {'error': str(error)}
        rows.append(row)
    return {'baseline': baseline, 'context': context, 'rows': rows}


def comparison_table(result):
    context = result['context']
    if 'plan_sha256' in context:
        lines = [f'Dataset {context["dataset"]}; {context["protocol"]}; train-only, reset account per fold.',
                 f'Baseline: {result["baseline"]}. Historical single-window PnL is not comparable.', '',
                 '| Candidate | Fit | Total PnL | Δ baseline | PnL/s | Worst fold | Penalty |',
                 '| --- | --- | ---: | ---: | ---: | ---: | ---: |']
        for row in result['rows']:
            m = row['metrics']
            lines.append(f'| {row["candidate"]} | {row["fit"]} | {m["pnl"]:g} | '
                         f'{row["delta_pnl"]:+g} | {m["pnl_per_second"]:.3f} | '
                         f'{m["worst_fold_pnl"]:g} | {m["breach_penalty"]:g} |')
        lines.append('')
        from .paired import summary_line
        for row in result['rows']:
            lines.append(row['candidate'] + ' · Paired fold deltas: ' +
                         ', '.join(f'{f["fold"]}: {f["delta_pnl"]:+g}' for f in row['folds']))
            stats = row.get('paired')
            if stats:
                lines.append('    paired blocks: ' + (summary_line(stats) if 'error' not in stats
                                                       else 'unavailable: ' + stats['error']))
        lines += ['', 'Paired blocks difference the saved 1 s PnL curves; |t| < 2 means the change is inside '
                  'the noise of this train sample. Details: python experiment.py paired <run> --baseline <run>.']
        return '\n'.join(lines)
    segment = context['segment']
    lines = [f'Dataset {context["dataset"]}; {segment["name"]} '
             f'[{segment["start_us"]}, {segment["end_us"]}) us; account: {context["account_mode"]}',
             f'Baseline: {result["baseline"]}. DD is sampled; fills count matched order IDs. No automatic selection.',
             '', '| Run | Candidate | PnL | Δ baseline | DD | Penalty | Fills | Volume | Inventory | abs q95 | Runtime s |',
             '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for row in result['rows']:
        metrics = row['metrics']
        cells = [row['run'], row['candidate'], f'{metrics["pnl"]:g}', f'{row["delta_pnl"]:+g}',
                 *(f'{metrics[key]:g}' for key in ('drawdown_sampled', 'breach_penalty', 'fills',
                                                  'traded_volume', 'inventory', 'abs_inventory_q95')),
                 f'{row["runtime_seconds"]:.3f}']
        lines.append('| ' + ' | '.join(cells) + ' |')
    return '\n'.join(lines)
