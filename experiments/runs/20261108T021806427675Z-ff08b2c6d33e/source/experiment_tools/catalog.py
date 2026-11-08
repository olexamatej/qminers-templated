"""Generate research views from campaign state and saved development runs."""

import json
import os.path
from pathlib import Path
import re

from .models import Attribution, BackfilledAttribution
from .reporting import context_cells, full_tape_cell, fold_scores_cell

BEGIN = '<!-- experiment-catalog:begin -->'
END = '<!-- experiment-catalog:end -->'
PHASES = (('prepare', 'Příprava'), ('measure', 'Měření'),
          ('evaluate', 'Vyhodnocení'), ('integrate', 'Začlenění'))
STATES = {'planned': 'Čeká', 'running': 'Běží', 'done': 'Hotovo',
          'integrated': 'Začleněno', 'blocked': 'Blokováno', 'failed': 'Selhalo',
          'skipped': 'Vynecháno', 'queued': 'Ve frontě', 'preparing': 'Připravuje se'}
# These were live status fields in the original campaign templates.
OLD_STATUS = re.compile(r'^planned; not run\..*$|^not run / pending\..*$|'
                        r'^\| Stav / rozhodn(?:utí|utie) \|.*$', re.MULTILINE)


def read(path):
    return json.loads(path.read_text())


def cell(value):
    return str(value).replace('|', '&#124;').replace('\n', ' ').replace('<', '&lt;')


def link(path, label, parent):
    return f'[{cell(label)}]({os.path.relpath(path, parent)})'


def block(text, generated, begin=BEGIN, end=END):
    if begin in text or end in text:
        if text.count(begin) != 1 or text.count(end) != 1 or text.index(begin) > text.index(end):
            raise ValueError('Invalid catalog markers')
        start, stop = text.index(begin), text.index(end) + len(end)
        return text[:start] + generated + text[stop:]
    heading, newline, rest = text.partition('\n')
    return heading + newline + '\n' + generated + '\n' + rest


def active_models(root, parent):
    """One manifest owns the shortlist; generated navigation checks its source identity."""
    from .store import digest, relative_file
    path = root / 'strategies/active.json'
    if not path.exists():
        return None
    manifest = read(path)
    if manifest['schema_version'] != 1:
        raise ValueError('Unsupported active model registry version')
    allowed = {root / model['strategy'] for model in manifest['models']}
    allowed.add(root / 'strategies/template_strategy.py')
    unexpected = set((root / 'strategies').glob('*.py')) - allowed
    if unexpected:
        raise ValueError('Non-active models in strategies/: ' + ', '.join(sorted(p.name for p in unexpected)) +
                         '; keep candidates in experiments/ and archived models in strategies/archive/')
    lines = ['<!-- active-models:begin -->', '## Aktivní modely', '',
             'Generováno z `strategies/active.json`; modely jsou reference, nikoli nové tvrzení o vítězi.', '',
             '| Model | Role | Použití |', '| --- | --- | --- |']
    seen = set()
    for model in manifest['models']:
        source = relative_file(root, model['strategy'])
        if model['id'] in seen or digest(source) != model['sha256']:
            raise ValueError(f'Active model identity changed: {model["id"]}; review its registry entry')
        seen.add(model['id'])
        lines.append('| ' + ' | '.join((link(source, model['id'], parent), cell(model['role']),
                                        cell(model['purpose']))) + ' |')
    lines.append('<!-- active-models:end -->')
    return '\n'.join(lines)


def runs_by_experiment(root):
    result = {}
    for directory in sorted((root / 'experiments/runs').glob('*')):
        if not directory.is_dir():
            continue
        request = read(directory / 'request.json')
        identifier = request['hypothesis']['id']
        # Never read a reserved final result while building a development view.
        if request['final'] or request['segment']['name'] == 'test':
            continue
        path = directory / 'outcome.json'
        outcome = read(path) if path.exists() else {'status': 'unfinished'}
        result.setdefault(identifier, []).append((directory, request, outcome))
    return result


def attributions(root, runs):
    """Per experiment: backfilled entries, then every distinct attribution its runs recorded."""
    path = root / 'experiments/attribution.json'
    backfill = read(path) if path.exists() else {}
    result = {identifier: [BackfilledAttribution.model_validate(e) for e in entries]
              for identifier, entries in backfill.items()}
    for identifier, experiment_runs in runs.items():
        for _, request, _ in experiment_runs:
            if request.get('attribution'):
                result.setdefault(identifier, []).append(Attribution.model_validate(request['attribution']))
    return result


def who(attribution):
    label = f'{attribution.member} · {attribution.model} · {attribution.reasoning_effort}'
    return label + (' (odhad)' if getattr(attribution, 'confidence', None) == 'guess' else '')


def who_cell(entries):
    return cell('; '.join(dict.fromkeys(who(e) for e in entries)) or 'neuvedeno')


def campaigns(root):
    result = {}
    for path in sorted((root / 'research').glob('*/runtime.json')):
        runtime = read(path)
        for code, identifier in runtime['experiment_ids'].items():
            if identifier in result:
                raise ValueError(f'{identifier}: multiple campaign owners')
            result[identifier] = (path, code, runtime['nodes'])
    return result


def phase_cell(root, node, parent):
    state = node.get('state', 'planned')
    if state not in STATES:
        raise ValueError(f'Unknown campaign state {state!r}')
    label = STATES[state]
    if state in ('done', 'integrated') and node.get('valid') is False:
        label = 'Dokončeno bez platného výsledku'
    if state in ('done', 'integrated') and node.get('run'):
        directory = root / 'experiments/runs' / node['run']
        if not all((directory / name).is_file() for name in ('request.json', 'outcome.json')):
            return 'Čeká na převzetí důkazu'
    evidence = node.get('evidence')
    if evidence:
        # Earlier inherited handoffs use "commit:path; explanation".
        name = evidence.split(';', 1)[0]
        name = re.sub(r'^[0-9a-f]{7,40}:', '', name)
        path = root / name
        if path.is_file():
            return link(path, label, parent)
        if state in ('done', 'integrated'):
            return 'Čeká na převzetí důkazu'
    if state in ('done', 'integrated'):
        raise ValueError('Completed campaign phase needs evidence')
    return label


def render_report(root, report, campaign, runs, attributed):
    lines = [BEGIN, '## Aktuální stav a uložené běhy', '',
             'Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.', '',
             f'Kdo / model / reasoning effort: {who_cell(attributed)}.']
    backfilled = [e for e in attributed if isinstance(e, BackfilledAttribution)]
    if backfilled:
        sources = '; '.join(dict.fromkeys(e.source for e in backfilled))
        lines[-1] += (f' Zpětně doplněno v {link(root / "experiments/attribution.json", "attribution.json", report.parent)}'
                      f': {cell(sources)}.')
    lines.append('')
    if campaign:
        path, code, nodes = campaign
        lines += [f'Stav práce přebíráme z {link(path, "evidence kampaně", report.parent)}.', '',
                  '| Fáze | Stav |', '| --- | --- |']
        for phase, title in PHASES:
            lines.append(f'| {title} | {phase_cell(root, nodes.get(f"{code}.{phase}", {}), report.parent)} |')
        lines += ['', 'Hotová příprava ani začlenění neznamenají prokázanou ziskovost.', '']
    else:
        lines += ['Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.', '']
    if runs:
        lines += ['| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |',
                  '| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |']
        for directory, request, outcome in runs:
            metrics = (outcome.get('metrics') or {}) if outcome['status'] == 'completed' else {}
            status = {'completed': 'Dokončeno', 'failed': 'Selhalo', 'unfinished': 'Nedokončeno'}.get(
                outcome['status'], outcome['status'])
            target = directory / ('outcome.json' if (directory / 'outcome.json').exists() else 'request.json')
            recorded = [Attribution.model_validate(request['attribution'])] if request.get('attribution') else []
            values = [link(target, directory.name, report.parent), cell(request['candidate']['candidate']),
                      who_cell(recorded) if recorded else '—',
                      cell(request['candidate']['dataset'][:8] + ' / ' + request['segment']['name']), status]
            values += [f'{metrics[key]:g}' if key in metrics else '—'
                       for key in ('pnl', 'drawdown_sampled', 'breach_penalty')]
            values += [cell(value) for value in context_cells(request, outcome)]
            values += [cell(full_tape_cell(request, outcome)), cell(fold_scores_cell(request, outcome))]
            lines.append('| ' + ' | '.join(values) + ' |')
    else:
        lines += ['V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. '
                  'Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.']
    lines += ['', 'Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. '
              'Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. '
              'PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. '
              'Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. '
              'Čísla z různých podmínek nejsou automaticky srovnatelná.', END]
    return '\n'.join(lines)


def catalog(root, write=False):
    root = Path(root)
    ownership, runs = campaigns(root), runs_by_experiment(root)
    attributed = attributions(root, runs)
    reports = sorted((root / 'experiments').glob('*/README.md'))
    fragments = list((root / 'experiments').glob('*/index-row.md'))
    if fragments:
        raise ValueError('Remove obsolete index-row.md files; run python experiment.py catalog --write')
    # Archived rounds (tools/archive_round.py) keep their reports but leave the live index.
    archived = {p.parent.name for p in root.glob('archive/*/experiments/*/README.md')}
    known = {p.parent.name for p in reports} | archived
    missing = (set(ownership) | set(runs) | set(attributed)) - known
    if missing:
        raise ValueError(f'Missing experiment reports: {", ".join(sorted(missing))}')
    index = root / 'experiments/README.md'
    lines = [BEGIN, '## Přehled experimentů', '',
             'Generováno z evidence kampaní a uložených běhů. '
             'Odkaz na report obsahuje všechny dostupné vývojové běhy a jejich výsledky.', '',
             '| Report | Příprava | Měření | Vyhodnocení | Začlenění | Kdo / model / effort | Běhy runneru |',
             '| --- | --- | --- | --- | --- | --- | ---: |']
    updates = {}
    for report in reports:
        identifier = report.parent.name
        original = report.read_text()
        title = original.splitlines()[0].lstrip('# ').split(' — ', 1)[-1]
        campaign = ownership.get(identifier)
        experiment_runs = runs.get(identifier, [])
        if campaign:
            _, code, nodes = campaign
            title = f'{code}: {title}'
            phases = [phase_cell(root, nodes.get(f'{code}.{phase}', {}), index.parent) for phase, _ in PHASES]
        else:
            phases = ['Mimo kampaň', 'Viz report', 'Viz report', 'Viz report']
        entries = attributed.get(identifier, [])
        lines.append('| ' + ' | '.join([link(report, title, index.parent), *phases, who_cell(entries),
                                        str(len(experiment_runs))]) + ' |')
        generated = render_report(root, report, campaign, experiment_runs, entries)
        # Remove the obsolete live status fields, not historical results or claims.
        cleaned = OLD_STATUS.sub('', original)
        updates[report] = block(cleaned, generated).rstrip() + '\n'
    lines += [END]
    updates[index] = block(index.read_text(), '\n'.join(lines))
    active = active_models(root, index.parent)
    if active:
        updates[index] = block(updates[index], active, '<!-- active-models:begin -->', '<!-- active-models:end -->')
    stale = [str(path.relative_to(root)) for path, text in updates.items() if path.read_text() != text]
    if write:
        for path, text in updates.items():
            if str(path.relative_to(root)) in stale:
                path.write_text(text)
    return stale
