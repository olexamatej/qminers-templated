"""Local, read-only Dash application. All URL selections pass server guards."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlencode

from dash import Dash, Input, Output, State, ctx, dcc, html, no_update
from . import charts, market
from .compare import compare, slice_delta, table_groups
from .sources import Sources, METRICS
from .state import bounds, encode, parse

CONCLUSIONS = {'supported': 'potvrzeno', 'refuted': 'vyvráceno', 'inconclusive': 'nepřesvědčivé', 'comment': 'komentář'}
STATUS = {'completed': '✓ dokončeno', 'failed': '✗ selhalo', 'unfinished': '… bez výsledku', 'corrupt_or_incomplete': '! poškozený záznam'}
DEFINITIONS = {
    'pnl': 'cash + ocenění pozice protistranou knihy − penalizace [tick·lot]',
    'cash': 'kumulativní hotovost z jednotlivých fillů [tick·lot]',
    'inventory': 'konečná čistá pozice [lot]',
    'terminal_markout': 'ocenění konečné pozice protistranou knihy, nikoli midpointem [tick·lot]',
    'breach_penalty': 'penalizace za dobu mimo pásmo ±100 lot [tick·lot]',
    'drawdown_sampled': 'největší propad ze sekundových vzorků; mezi vzorky může být větší',
    'fills': 'počet vyplněných příkazů; nejde o nezávislé obchody',
    'own_fill_events': 'jednotlivé matche našich příkazů; nejde o nezávislé obchody',
    'closed_position_cycles': 'návraty pozice přes nulu, ne nezávislé obchody',
    'traded_volume': 'celkový zobchodovaný objem [lot]',
    'pnl_se': 'orientační; předpokládá nezávislé sekundové přírůstky',
}


def fmt(value, signed=False):
    if value is None:
        return '—'
    if isinstance(value, (float, int)):
        text = f'{value:+,.2f}' if signed else f'{value:,.2f}'
        return text.rstrip('0').rstrip('.').replace(',', ' ').replace('.', ',').replace('-', '−')
    return str(value)


def link(text, state, **changes):
    return dcc.Link(text, href=encode(state, **changes), refresh=False)


def notice(text, error=False):
    return html.Div(text, className='notice error' if error else 'notice', role='status')


def data_list(values):
    return html.Dl([html.Div([html.Dt(key), html.Dd(fmt(value))]) for key, value in values.items()])


def graph(figure, id):
    return dcc.Graph(id=id, figure=figure, config={'displaylogo': False, 'responsive': True,
                     'toImageButtonOptions': {'format': 'png'}}, className='chart')


def safe_markdown(text):
    # Reports are text, never an arbitrary network/image loading capability.
    text = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'!?(\[[^\]]*\])\[[^\]]*\]', r'\1', text)
    return re.sub(r'^\s*\[[^\]]+\]:.*$', '', text, flags=re.MULTILINE)


def hypothesis_tree(sources, runs, state):
    nodes = []
    hypotheses = sources.hypotheses()
    for hypothesis_id in dict.fromkeys(h['id'] for h in hypotheses):
        revisions = []
        for h in (h for h in hypotheses if h['id'] == hypothesis_id):
            reference = f'{h["id"]}-r{h["revision"]}'
            related = [r for r in runs if r.request.get('hypothesis', {}).get('id') == hypothesis_id and
                       r.request.get('candidate', {}).get('hypothesis_revision') == reference]
            candidates = []
            for candidate_id in dict.fromkeys(r.request['candidate']['candidate'] for r in related):
                selected = [r for r in related if r.request['candidate']['candidate'] == candidate_id]
                candidates.append(html.Li([html.Strong(candidate_id), html.Ul([
                    html.Li(link(f'{r.split} {STATUS[r.status]} · {r.id[-6:]}', state,
                                 split=r.split, run=r.id, hypothesis=reference)) for r in selected])]))
            revisions.append(html.Li([
                link(f'r{h["revision"]} · {h["claim"]}', state, hypothesis=reference),
                html.P(h['change_reason'] or h['rationale'], className='muted'),
                html.Div(['Navazuje na: ', *[link(run_id, state, run=run_id) for run_id in h['based_on_runs']]]) if h['based_on_runs'] else None,
                html.Ul(candidates)]))
        try:
            report = dcc.Markdown(safe_markdown(sources.report(hypothesis_id)), dangerously_allow_html=False)
        except (OSError, ValueError, UnicodeError):
            report = html.P('Lokální report chybí.')
        nodes.append(html.Details([html.Summary(hypothesis_id), html.Ul(revisions),
                                   html.Details([html.Summary('Report · pouze čtení'), report])], open=True))
    registered = set(h['id'] for h in hypotheses)
    try:
        from .sources import entries
        unregistered = [p.name for p in entries(sources.base) if p.is_dir() and not p.is_symlink() and
                        (p / 'README.md').is_file() and p.name not in registered]
    except (OSError, ValueError):
        unregistered = []
    return html.Aside([html.H2('Vývoj hypotéz'), *nodes,
                       html.P('Žádné registrované hypotézy.' if not nodes else ''),
                       html.Details([html.Summary(f'Reporty bez runneru: {len(unregistered)}'), html.Ul([html.Li(p) for p in unregistered])])], className='tree panel')


def baseline_message(baseline, state):
    if state['split'] == 'test':
        return 'Výsledek testu už nelze použít k výběru. Final nemá Δ ani pořadí.'
    if not baseline:
        return 'Vyber baseline běh — Δ se bez ní nepočítá. Baseline není vybrána automaticky.'
    if baseline.status != 'completed':
        return f'Baseline {baseline.id} není completed — Δ se nepočítá.'
    if baseline.split != state['split']:
        return f'Baseline je z {baseline.split}. Pro {state["split"]} vyber baseline na stejném splitu.'
    return f'Proti explicitní baseline {baseline.id}. Srovnání s ⚠ je podmíněné uvedenými rozdíly.'


def run_table(sources, runs, state, baseline, log_cache):
    groups = table_groups(runs, state['dataset'], state['split'], baseline)
    active = baseline and baseline.status == 'completed' and baseline.split == state['split'] and state['split'] != 'test'
    has_slice = 't0_us' in state
    heads = ['Běh / stav', 'Hyp.', 'PnL'] + (['Δ base'] if active else []) + (['Δ v řezu*'] if active and has_slice else [])
    heads += ['Propad*', 'Pen.', 'Příkazy / fill ev.', '|poz.| q95', 'Závěr']
    body = []
    for name, pairs in groups.items():
        pairs = [(r, c) for r, c in pairs if (not state.get('hypothesis') or r.request.get('candidate', {}).get('hypothesis_revision') == state['hypothesis']) and
                 (not state.get('problem') or (r.status == state['problem'] if state['problem'] != 'logs' else
                                               r.status == 'completed' and log_cache[r.id]['status'] != 'ověřeno'))]
        if not pairs:
            continue
        title = 'Dokončené · bez pořadí' if name == 'Srovnatelné' and not active else name
        body.append(html.Tr(html.Th(f'{title} ({len(pairs)})', colSpan=len(heads)), className='group'))
        for run, comparison in pairs:
            m = run.metrics
            label = run.request.get('candidate', {}).get('candidate', '?')
            reasons = ' · '.join(c['name'] for c in comparison.checks if c['status'] != '✓') if comparison else ''
            first = [link(('★ BASELINE ' if baseline and run.id == baseline.id else '') + label + ' · ' + run.id[-6:], state, run=run.id),
                     html.Small(STATUS[run.status] + (' · ' + run.error if run.error else '') + (' · ' + reasons if reasons else ''))]
            if run.warnings:
                first.append(html.Small(' · '.join(run.warnings)))
            if run.status == 'completed' and log_cache[run.id]['status'] != 'ověřeno':
                first.append(html.Small('⚠ bez ověřených lokálních logů'))
            cells = [html.Td(first, title=run.id), html.Td(run.request.get('hypothesis', {}).get('revision', '—')),
                     html.Td(fmt(m.get('pnl')), className='number')]
            if active:
                cells.append(html.Td(fmt(comparison.delta, True) if comparison else '—', className='number'))
            if active and has_slice:
                delta = None
                if comparison and comparison.level != 'incompatible' and log_cache[run.id]['status'] == log_cache[baseline.id]['status'] == 'ověřeno':
                    delta = slice_delta(log_cache[run.id]['pnl'], log_cache[baseline.id]['pnl'], int(state['t0_us']), int(state['t1_us']))
                cells.append(html.Td(fmt(delta, True), title=charts.SLICE_TEXT, className='number'))
            for key in ('drawdown_sampled', 'breach_penalty'):
                cells.append(html.Td(fmt(m.get(key)), className='number'))
            cells.extend([html.Td(f'{fmt(m.get("fills"))} / {fmt(m.get("own_fill_events"))}', title='Vyplněné příkazy / jednotlivé matche; nejde o nezávislé obchody'),
                          html.Td(fmt(m.get('abs_inventory_q95')), className='number'),
                          html.Td(CONCLUSIONS.get(run.notes[-1]['conclusion'], '—') if run.notes else '—')])
            body.append(html.Tr(cells, className='selected' if run.id == state.get('run') else '', **{'data-run': run.id}))
    return html.Div([html.Table([html.Thead(html.Tr([html.Th(h, title=charts.SLICE_TEXT if 'řezu' in h else '') for h in heads])), html.Tbody(body)], className='runs'),
                     html.P('Pro tento split a filtr zatím není žádný pokus.') if not body else None,
                     html.Small('* Propad: sekundové vzorky. Δ v řezu: sekundové vzorky bez interpolace. ' + charts.SLICE_TEXT)], className='table-scroll')


def run_detail(sources, run, baseline, state, log_cache, dataset):
    logs = log_cache.get(run.id, {'status': 'chybí', 'paths': [], 'pnl': [], 'fills': []})
    comparison = compare(run, baseline) if baseline else None
    comparable = comparison and comparison.level != 'incompatible'
    baseline_logs = log_cache.get(baseline.id) if comparable else None
    metrics = run.metrics
    segment = run.request.get('segment', {})
    summary = (f'PnL {fmt(metrics.get("pnl"))} tick·lot. ' + (f'Δ baseline {fmt(comparison.delta, True)}. ' if comparable else '') +
               f'{fmt(metrics.get("fills"))} vyplněných příkazů / {fmt(metrics.get("own_fill_events"))} jednotlivých matchů; '
               f'penalizace {fmt(metrics.get("breach_penalty"))}.') if run.status == 'completed' else STATUS[run.status] + ': ' + (run.error or str(run.outcome.get('error', '')))
    content = [html.Div([html.H2('Detail běhu'), link('Zavřít · Esc', state, run=None)], className='section-heading'),
               html.Code(run.id), html.P(summary),
               html.P(charts.EOF_TEXT, className='muted') if run.status == 'completed' else None,
               html.P('Bez obchodů; křivka PnL je konstantní 0.') if metrics.get('own_fill_events') == 0 else None]
    if run.split == 'test':
        content.append(notice('Výsledek testu už nelze použít k výběru.'))
    if logs['status'] == 'ověřeno':
        fig, message = charts.pnl_chart(logs, baseline_logs, bounds(state, dataset, sources) if 't0_us' in state else None)
        content.extend([graph(fig, 'pnl-chart'), html.P(message)])
    else:
        content.append(notice('PnL křivka vyžaduje ověřené lokální logy: ' + logs['status']))
    content.append(html.H3('Srovnatelnost'))
    if comparison:
        content.append(html.Table([html.Thead(html.Tr([html.Th(x) for x in ('Pravidlo', 'Kandidát', 'Baseline')])),
                                  html.Tbody([html.Tr([html.Th(c['status'] + ' ' + c['name']), html.Td(html.Code(json.dumps(c['candidate'], ensure_ascii=False))),
                                                      html.Td(html.Code(json.dumps(c['baseline'], ensure_ascii=False)))]) for c in comparison.checks])], className='comparison'))
        if comparison.level == 'warning':
            content.append(notice('⚠ Podmíněné srovnání: ostatní balíky nebo runner se liší.'))
    else:
        content.append(html.P('Baseline nevybrána.'))
    content.extend([html.H3('Metriky'), html.Dl([html.Div([html.Dt(key, title=DEFINITIONS.get(key, 'Kvantily absolutní pozice [lot]; penalty-free limit ±100')),
                                                      html.Dd(fmt(metrics.get(key))), html.Small(DEFINITIONS.get(key, 'Kvantily absolutní pozice [lot]; penalty-free limit ±100'))]) for key in METRICS])])
    request = run.request
    content.extend([html.H3('Původ'), data_list({'account_mode': request.get('account_mode'), 'segment': str(segment),
                                              'actual_end_us': run.outcome.get('actual_end_us'), 'last_market_event_us': run.outcome.get('last_market_event_us')}),
                    html.Div(['Parent: ', link(request['parent'], state, run=request['parent'])]) if request.get('parent') else None,
                    notice('⚠ Spuštěno se změnami') if request.get('git', {}).get('tracked_changes') else None,
                    html.Details([html.Summary('Git, bundle, source hashes a uložené prostředí'),
                                  html.Pre(json.dumps({k: request.get(k) for k in ('git', 'bundle', 'environment', 'candidate')}, indent=2, ensure_ascii=False))]),
                    html.H3('Poznámky · pouze čtení'),
                    *[html.Blockquote([html.Small(n.get('created_utc', '') + ' · ' + CONCLUSIONS[n['conclusion']]), html.P(n['text'])]) for n in run.notes],
                    html.P('Poznámky upraví samostatný CLI příkaz; dashboard jej nespouští.'),
                    html.Code(f'python experiment.py note --run {run.id} --text "…" --conclusion comment'),
                    html.H3('Chyba a runtime'), html.Pre(json.dumps({k: run.outcome.get(k) for k in ('error', 'exit_code', 'runtime_seconds')}, ensure_ascii=False, indent=2)),
                    html.Details([html.Summary('stderr (escapovaný text)'), html.Pre(run.outcome.get('stderr_tail', ''))]),
                    html.H3('Lokální logy'), html.P(logs['status']), html.Pre('\n'.join(logs['paths'])),
                    html.P('Logy jsou ignorované Gitem. Lze předat opakovaně --logs-root; každý soubor musí odpovídat uloženému SHA-256.'),
                    html.Nav([link('Ukázat na trhu →', state, tab='trh', overlay=run.id, t0_us=segment.get('start_us'), t1_us=segment.get('end_us')),
                              link('Nastavit jako baseline', state, baseline=run.id) if run.status == 'completed' and run.split != 'test' else None]),
                    html.Label(['Run ID ke kopírování', dcc.Input(value=run.id, readOnly=True, className='copy-id')])])
    return html.Aside(content, className='detail panel', **{'aria-label': 'Detail běhu'})


def render(sources, datasets, runs, state, warnings, depth='visible', candle=None):
    dataset = datasets.get(state.get('dataset'))
    if not dataset:
        return notice('V experiments/datasets/ není registrovaný dataset. ' + ' · '.join(sources.errors))
    relevant = [r for r in runs if r.dataset == dataset['id'] or not r.request]
    by_id = {r.id: r for r in runs}
    baseline = by_id.get(state.get('baseline'))
    logs = {r.id: sources.logs(r) for r in relevant if r.status == 'completed'}
    provenance = html.Details([html.Summary(f'{dataset["name"]} · {dataset["id"][:12]}… · {fmt(dataset["rows"])} eventů · původ a hranice'),
                               html.P(dataset['provenance']), html.Pre(json.dumps({k: dataset[k] for k in ('id', 'original_sha256', 'first_us', 'last_us', 'segments')}, indent=2, ensure_ascii=False))], className='provenance')
    opening = sources.opening(dataset)
    lock = next((s for s in dataset['segments'] if s['name'] == 'test'), None)
    context = [provenance, *[notice(w) for w in warnings],
               *[notice(e, True) for e in sources.errors],
               notice(f'Test otevřen {opening.get("created_utc", "")} pro balík {opening["bundle"]}; prozkoumán.') if opening else
               notice('Test zamčen · rezervovaná data se serverově nezpřístupňují.') if lock else None]
    if state['tab'] == 'trh':
        artifact = market.load(sources, dataset)
        interval = bounds(state, dataset, sources)
        overlay = by_id.get(state.get('overlay'))
        overlay_logs = logs.get(overlay.id) if overlay else None
        comparable = overlay and baseline and compare(overlay, baseline).level != 'incompatible'
        fig, message = charts.market_chart(artifact, dataset, interval, overlay_logs, logs.get(baseline.id) if comparable else None, depth, overlay, candle)
        quarter_end = interval[0] + max(1, (interval[1] - interval[0]) // 4)
        context.append(html.Div([html.Section([
            html.Div([html.H2('Chování trhu'), link('Celý split', state, t0_us=next(s['start_us'] for s in dataset['segments'] if s['name'] == state['split']),
                                                 t1_us=next(s['end_us'] for s in dataset['segments'] if s['name'] == state['split'])),
                      link('Celá dostupná páska', state, t0_us=None, t1_us=None),
                      link('¼ řezu', state, t0_us=interval[0], t1_us=quarter_end)], className='section-heading'),
            notice(artifact.status, artifact.status != 'ověřeno'),
            html.P(f'Zdroj: registrovaný grid_1s · {artifact.digest} · {len(artifact.points)} bodů. Mřížka 1 s, as-of poslední event ≤ bod.', className='muted'),
            dcc.Loading(graph(fig, 'market-chart'), type='dot'), html.P(message),
            notice('Overlay: ' + overlay_logs['status']) if overlay_logs and overlay_logs['status'] != 'ověřeno' else None,
            notice('OHLC ze sekundových vzorků mid, nikoli všech tržních trade eventů. Bucket ' + str(candle) + ' s; prázdné buckety jsou mezery.') if candle else None,
            html.P('bid_total / ask_total = celá kniha; bid_visible / ask_visible = do 20 ticků. Imbalance používá pouze bid_q / ask_q na nejlepší ceně; nejde o obchodní signál.', className='muted'),
            html.P(charts.EOF_TEXT if overlay else '', className='muted')], className='panel'),
            html.Aside([html.H2('Řez v číslech'), data_list(charts.market_stats(artifact.points, interval)),
                        html.P(f'{interval[0]} – {interval[1]} µs · [t0, t1)'),
                        html.P('Tržní artefakt neobsahuje objem ani počet obchodů za sekundu.'),
                        html.P(charts.SLICE_TEXT)], className='panel stats')], className='market-layout'))
        return context
    counts = Counter(r.status for r in relevant)
    problem_links = [link(f'{STATUS[status]}: {counts[status]}', state, problem=status) for status in ('failed', 'unfinished', 'corrupt_or_incomplete') if counts[status]]
    missing = sum(log['status'] != 'ověřeno' for log in logs.values())
    if missing:
        problem_links.append(link(f'Bez ověřených lokálních logů: {missing}', state, problem='logs'))
    problem_links = problem_links or ['Všechny pokusy mají výsledek']
    context.append(html.Div(problem_links, className='problem-strip', role='status'))
    table = html.Section([html.H2(state['split'].capitalize() + ' · výsledky'), notice(baseline_message(baseline, state)),
                          html.Nav([link('Zrušit filtr', state, hypothesis=None, problem=None)]) if state.get('hypothesis') or state.get('problem') else None,
                          run_table(sources, relevant, state, baseline, logs)], className='results panel')
    selected = by_id.get(state.get('run'))
    detail = run_detail(sources, selected, baseline, state, logs, dataset) if selected else None
    context.append(html.Div([hypothesis_tree(sources, relevant, state), table, detail], className='experiment-layout has-detail' if detail else 'experiment-layout'))
    return context


def create_app(root=None, logs_roots=(), baseline=None):
    sources = Sources(root or Path(__file__).resolve().parents[1], logs_roots)
    app = Dash(__name__, title='Qminers · výzkum', assets_folder=str(Path(__file__).parent / 'assets'),
               suppress_callback_exceptions=True, serve_locally=True)
    app.layout = html.Div([
        dcc.Location(id='url', refresh=False),
        html.Header([html.H1(['Qminers ', html.Span('výzkum')]),
                     dcc.RadioItems(id='tab', options=[{'label': 'Experimenty', 'value': 'experimenty'}, {'label': 'Trh', 'value': 'trh'}], value='experimenty', inline=True),
                     html.Button('Načíst znovu', id='reload', n_clicks=0)], className='topbar'),
        html.Details([html.Summary('Upravit kontext · dataset, split, baseline a řez'), html.Div([
            html.Label(['Dataset', dcc.Dropdown(id='dataset', clearable=False)]),
            html.Label(['Split', dcc.RadioItems(id='split', inline=True)]),
            html.Label(['Explicitní baseline run ID', dcc.Dropdown(id='baseline', placeholder='Baseline nevybrána')]),
            html.Label(['Otevřít detail běhu', dcc.Dropdown(id='run', placeholder='Vyber běh')]),
            html.Label(['Overlay trhu', dcc.Dropdown(id='overlay', placeholder='Žádný běh')]),
            html.Div([html.Label(['Od [µs]', dcc.Input(id='t0_us', type='number', debounce=True, placeholder='Celý rozsah')]),
                      html.Label(['Do [µs]', dcc.Input(id='t1_us', type='number', debounce=True, placeholder='Celý rozsah')]),
                      html.Button('Vymazat řez', id='clear-slice', n_clicks=0)], className='slice-controls'),
            html.Label(['Cena / candle analýza', dcc.RadioItems(id='candle', options=[{'label': 'Mid + bid–ask', 'value': 'line'}, {'label': '30 s', 'value': '30'}, {'label': '60 s', 'value': '60'}, {'label': '5 min', 'value': '300'}], value='line', inline=True)]),
            html.Label(['Tržní hloubka', dcc.RadioItems(id='depth', options=[{'label': 'Do 20 ticků', 'value': 'visible'},
                       {'label': 'Celá kniha', 'value': 'total'}, {'label': 'Top-price imbalance', 'value': 'imbalance'}], value='visible', inline=True)])
        ], className='controls')], open=False, className='context-controls'),
        html.Div(id='context-line', className='context-line'),
        dcc.Loading(html.Main(id='content'), type='dot', delay_show=250),
        html.Footer('Pouze čtení · lokální evidence · žádné spouštění, zápisy ani submission')
    ])
    control_ids = ['tab', 'dataset', 'split', 'baseline', 'run', 'overlay', 't0_us', 't1_us']
    outputs = [Output('url', 'search'), Output('content', 'children'), Output('context-line', 'children')]
    outputs += [Output(name, 'value') for name in control_ids]
    outputs += [Output(name, 'options') for name in ('dataset', 'split', 'baseline', 'run', 'overlay')]
    inputs = [Input('url', 'search'), *[Input(name, 'value') for name in control_ids], Input('reload', 'n_clicks'), Input('clear-slice', 'n_clicks'), Input('depth', 'value'), Input('candle', 'value')]

    @app.callback(outputs, inputs)
    def update(search, *values):
        control_values = dict(zip(control_ids, values[:len(control_ids)]))
        depth = values[-2]
        candle = values[-1] if values[-1] in ('30', '60', '300') else None
        datasets = sources.datasets()
        runs = sources.runs(datasets)
        trigger = ctx.triggered_id
        if trigger in control_ids or trigger == 'clear-slice':
            try:
                previous = {k: v[-1] for k, v in parse_qs((search or '').lstrip('?'), max_num_fields=32).items()}
            except ValueError:
                previous = {}
            if trigger == 'clear-slice':
                previous.pop('t0_us', None)
                previous.pop('t1_us', None)
            elif trigger in ('t0_us', 't1_us'):
                # Both fields are submitted together when the second boundary arrives.
                for key in ('t0_us', 't1_us'):
                    if control_values[key] is not None:
                        previous[key] = control_values[key]
                if not all(k in previous for k in ('t0_us', 't1_us')):
                    return tuple([no_update] * len(outputs))
            else:
                previous[trigger] = control_values[trigger]
                if trigger == 'dataset':
                    for key in ('baseline', 'run', 'overlay', 't0_us', 't1_us', 'hypothesis'):
                        previous.pop(key, None)
            search = '?' + urlencode({k: v for k, v in previous.items() if v is not None and v != ''})
        try:
            state, warnings = parse(search, sources, datasets, runs, baseline)
        except (ValueError, TypeError):
            state, warnings = parse('', sources, datasets, runs, baseline)
            warnings.append('Neplatná URL')
        dataset = datasets.get(state.get('dataset'))
        visible = [r for r in runs if r.dataset == state.get('dataset')]
        completed = [r for r in visible if r.status == 'completed']
        label = lambda r: f'{r.split} · {r.request.get("candidate", {}).get("candidate", "?")} · {r.id[-6:]}'
        options = lambda rows: [{'label': label(r), 'value': r.id} for r in sorted(rows, key=lambda r: r.id, reverse=True)]
        split_options = [{'label': s['name'] + (' 🔒' if s['name'] == 'test' and not sources.opening(dataset) else ''),
                          'value': s['name'], 'disabled': s['name'] == 'test' and not sources.opening(dataset)} for s in dataset['segments']] if dataset else []
        try:
            content = render(sources, datasets, runs, state, warnings, depth, candle)
        except Exception as error:
            content = notice(f'Panel se nepodařilo vykreslit: {type(error).__name__}: {error}', True)
        line = f'{state.get("split", "—")} · baseline {state.get("baseline", "nevybrána")} · ' + (f'{state["t0_us"]} – {state["t1_us"]} µs' if 't0_us' in state else 'celý rozsah')
        return tuple([encode(state), content, line] + [state.get(name) for name in control_ids] +
                     [[{'label': d['name'], 'value': key} for key, d in datasets.items()], split_options,
                      options([r for r in completed if r.split == state.get('split') and r.split != 'test']), options(visible), options(completed)])

    @app.callback(Output('url', 'search', allow_duplicate=True),
                  Input('market-chart', 'relayoutData', allow_optional=True), State('url', 'search'), prevent_initial_call=True)
    def zoom(relayout, search):
        if not relayout:
            return no_update
        try:
            state = {k: v[-1] for k, v in parse_qs((search or '').lstrip('?'), max_num_fields=32).items()}
            if relayout.get('xaxis.autorange'):
                return encode(state, t0_us=None, t1_us=None)
            axis = next((key.split('.')[0] for key in relayout if key.endswith('.range[0]')), None)
            if axis:
                return encode(state, t0_us=round(float(relayout[f'{axis}.range[0]']) * 1e6),
                              t1_us=round(float(relayout[f'{axis}.range[1]']) * 1e6))
        except (ValueError, TypeError, KeyError, OverflowError):
            pass
        return no_update

    return app


def main():
    parser = argparse.ArgumentParser(description='Lokální dashboard uložených experimentů (pouze čtení).')
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--logs-root', action='append', type=Path, default=[])
    parser.add_argument('--baseline')
    parser.add_argument('--port', type=int, default=8051)
    parser.add_argument('--debug', action='store_true')
    args = parser.parse_args()
    create_app(args.root, args.logs_root, args.baseline).run(host='127.0.0.1', port=args.port, debug=args.debug, use_reloader=False)
