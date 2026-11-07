"""Local, read-only Dash application. All URL selections pass server guards."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlencode

from dash import Dash, Input, Output, State, ctx, dcc, html, no_update
from . import charts, market
from .compare import compare, table_groups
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
    'drawdown_sampled': 'největší propad · sekundové vzorky; mezi vzorky může být větší',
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
    return dcc.Graph(id=id, figure=figure, responsive=True, config={'displaylogo': False, 'responsive': True, 'scrollZoom': False,
                     'modeBarButtonsToRemove': ['select2d', 'lasso2d', 'autoScale2d'],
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
                                   html.Details([html.Summary('Report · pouze čtení'), report])], open=False))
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
    if state.get('ref') == 'off':
        return 'Baseline je vypnutá.'
    if not baseline:
        return 'Pro tento split není připnutá baseline. Vyber běh — Δ se bez ní nepočítá.'
    if baseline.status != 'completed':
        return 'Baseline není dokončená — Δ se nepočítá.'
    if baseline.split != state['split']:
        return f'Baseline je z {baseline.split}. Pro {state["split"]} vyber baseline na stejném splitu.'
    return 'Δ vůči vybrané baseline · stejné podmínky a split. Podmíněná srovnání jsou označena.'


def run_name(run):
    name = run.request.get('candidate', {}).get('candidate', 'Nečitelný záznam')
    return name.replace('r0-tracker-smoke', 'Kontrola evidence').replace('_', ' ').replace('-', ' · ')


def run_table(sources, runs, state, baseline, log_cache):
    groups = table_groups(runs, state['dataset'], state['split'], baseline)
    active = baseline and baseline.status == 'completed' and baseline.split == state['split'] and state['split'] != 'test'
    heads = ['Strategie / varianta', 'PnL'] + (['Δ baseline'] if active else []) + ['Stav', 'Penalizace']
    primary, archive = [], []
    for pairs in groups.values():
        for run, comparison in pairs:
            if state.get('hypothesis') and run.request.get('candidate', {}).get('hypothesis_revision') != state['hypothesis']:
                continue
            if state.get('problem') and not (run.status == state['problem'] or
                    state['problem'] == 'logs' and run.status == 'completed' and log_cache[run.id]['status'] != 'ověřeno'):
                continue
            status = STATUS[run.status]
            if comparison and comparison.level == 'incompatible':
                status += ' · nesrovnatelné'
            elif comparison and comparison.level == 'warning':
                status += ' · podmíněné Δ'
            if run.status == 'completed' and log_cache[run.id]['status'] != 'ověřeno':
                status += ' · bez křivky'
            is_baseline = baseline and baseline.id == run.id
            cells = [html.Td([link(run_name(run), state, run=run.id),
                             html.Small('Baseline', className='baseline-tag') if is_baseline else None]),
                     html.Td(fmt(run.metrics.get('pnl')), className='number', **{'data-label': 'PnL'})]
            if active:
                cells.append(html.Td(fmt(comparison.delta, True) if comparison else '—', className='number', **{'data-label': 'Δ baseline'}))
            cells += [html.Td(status, **{'data-label': 'Stav'}),
                      html.Td(fmt(run.metrics.get('breach_penalty')), className='number', **{'data-label': 'Penalizace'})]
            row = html.Tr(cells, className='baseline-row' if is_baseline else None, **{'data-run': run.id})
            (primary if run.status == 'completed' else archive).append(row)
    def table(rows):
        return html.Div(html.Table([html.Thead(html.Tr([html.Th(h) for h in heads])), html.Tbody(rows)], className='runs'), className='table-scroll')
    return html.Div([table(primary) if primary else html.P('Pro tento split a filtr zatím není dokončený pokus.', className='empty'),
                     html.Details([html.Summary(f'Chyby a nedokončené ({len(archive)})'), table(archive)],
                                  open=bool(state.get('problem')), className='archive') if archive else None])


def run_detail(sources, run, baseline, state, log_cache, dataset):
    logs = log_cache.get(run.id, {'status': 'chybí', 'paths': [], 'pnl': [], 'fills': []})
    comparison = compare(run, baseline) if baseline else None
    comparable = comparison and comparison.level != 'incompatible'
    metrics = run.metrics
    conclusion = run.notes[-1] if run.notes else None
    technical = [html.H3('Srovnatelnost')]
    if comparison:
        technical += [html.Table([html.Thead(html.Tr([html.Th(x) for x in ('Pravidlo', 'Kandidát', 'Baseline')])),
                         html.Tbody([html.Tr([html.Th(c['status'] + ' ' + c['name']),
                                              html.Td(html.Code(json.dumps(c['candidate'], ensure_ascii=False))),
                                              html.Td(html.Code(json.dumps(c['baseline'], ensure_ascii=False)))]) for c in comparison.checks])], className='comparison')]
    else:
        technical.append(html.P('Baseline nevybrána.'))
    technical += [html.H3('Všechny metriky'), html.Dl([html.Div([html.Dt(key), html.Dd(fmt(metrics.get(key))),
                              html.Small(DEFINITIONS.get(key, 'Kvantily absolutní pozice [lot]'))]) for key in METRICS]),
                  html.H3('Poznámky'), *[html.Blockquote([html.Small(CONCLUSIONS[n['conclusion']]), html.P(n['text'])]) for n in run.notes],
                  html.H3('Původ a runtime'), html.Code(run.id),
                  html.Pre(json.dumps({'request': run.request, 'error': run.outcome.get('error'),
                                       'exit_code': run.outcome.get('exit_code'), 'runtime_seconds': run.outcome.get('runtime_seconds'),
                                       'actual_end_us': run.outcome.get('actual_end_us')}, indent=2, ensure_ascii=False)),
                  html.Pre(run.outcome.get('stderr_tail', '')), *[notice(w) for w in run.warnings],
                  html.H3('Lokální logy'), html.P(logs['status']), html.Pre('\n'.join(logs['paths'])),
                  html.P(charts.EOF_TEXT), html.P(charts.SLICE_TEXT)]
    content = [html.Div([html.Div([html.Small('Detail běhu'), html.H2(run_name(run))]),
                         link('Zpět na výsledky · Esc', state, run=None)], className='section-heading'),
               html.P([html.Strong('PnL ' + fmt(metrics.get('pnl'))), ' tick·lot',
                       ' · Δ baseline ' + fmt(comparison.delta, True) if comparable else '']),
               notice('Podmíněné srovnání: uložená prostředí se liší. Viz Podrobnosti.') if comparison and comparison.level == 'warning' else None,
               notice('S baseline nelze srovnat. Viz Podrobnosti.') if comparison and comparison.level == 'incompatible' else None,
               notice('Penalizace ' + fmt(metrics['breach_penalty']) + ' tick·lot', True) if metrics.get('breach_penalty') else None,
               notice(STATUS[run.status] + ': ' + str(run.error or run.outcome.get('error', '')), True) if run.status != 'completed' else None]
    # The curve is a visual reference on the same tape window; Δ above stays gated by `compare`.
    same_window = baseline and baseline.id != run.id and (baseline.dataset, baseline.split) == (run.dataset, run.split)
    baseline_logs = log_cache.get(baseline.id) if same_window else None
    if baseline_logs and baseline_logs['status'] != 'ověřeno':
        content.append(notice('Křivka baseline není dostupná: ' + baseline_logs['status']))
    if logs['status'] == 'ověřeno':
        name = 'Baseline · ' + run_name(baseline) + ('' if comparable else ' · nesrovnatelná') if baseline else 'Baseline'
        fig, _ = charts.pnl_chart(logs, baseline_logs, bounds(state, dataset, sources) if 't0_us' in state else None,
                                  baseline_name=name)
        content.append(graph(fig, 'pnl-chart'))
    elif run.status == 'completed':
        content.append(notice('PnL křivka není dostupná: ' + logs['status']))
    content += [html.P([html.Strong(CONCLUSIONS[conclusion['conclusion']] + ': '), conclusion['text']]) if conclusion else
                html.P('Bez obchodů; PnL je konstantní 0.' if metrics.get('own_fill_events') == 0 else 'Závěr zatím nebyl zaznamenán.', className='muted'),
                html.Nav([link('Obchody na trhu →', state, tab='trh', overlay=run.id, t0_us=run.request.get('segment', {}).get('start_us'),
                               t1_us=run.request.get('segment', {}).get('end_us')) if run.status == 'completed' else None,
                          link('Použít jako baseline', state, baseline=run.id, ref=None) if run.status == 'completed' and run.split != 'test' and not (baseline and baseline.id == run.id) else None]),
                html.Details([html.Summary('Podrobnosti běhu'), *technical])]
    return html.Section(content, className='detail panel', **{'aria-label': 'Detail běhu'})


def render(sources, datasets, runs, state, warnings, depth='visible', candle='60'):
    dataset = datasets.get(state.get('dataset'))
    if not dataset:
        return notice('V experiments/datasets/ není registrovaný dataset. ' + ' · '.join(sources.errors))
    relevant = [r for r in runs if r.dataset == dataset['id'] or not r.request]
    by_id = {r.id: r for r in relevant}
    baseline = by_id.get(state.get('baseline'))
    logs = {r.id: sources.logs(r) for r in relevant if r.status == 'completed'}
    provenance = html.Details([html.Summary('Podrobnosti datasetu a metodiky'),
                               html.P(dataset['provenance']), html.Pre(json.dumps(dataset, indent=2, ensure_ascii=False)),
                               html.P('Test otevřen.' if sources.opening(dataset) else 'Test zamčen · rezervovaná data se serverově nezpřístupňují.') if any(s['name'] == 'test' for s in dataset['segments']) else html.P('Prozkoumaný dataset; check není unseen test.'),
                               html.P(charts.EOF_TEXT)], className='provenance')
    context = [*[notice(w) for w in warnings]]
    if sources.errors:
        context.append(html.Details([html.Summary(f'Chyby načítání ({len(sources.errors)})'), *[notice(e, True) for e in sources.errors]]))
    if state['tab'] == 'trh':
        artifact = market.load(sources, dataset)
        interval = bounds(state, dataset, sources)
        if 't0_us' not in state:
            segment = next(s for s in dataset['segments'] if s['name'] == state['split'])
            interval = (max(interval[0], segment['start_us']), min(interval[1], segment['end_us']))
        overlay = by_id.get(state.get('overlay'))
        overlay_logs = logs.get(overlay.id) if overlay else None
        if artifact.status != 'ověřeno':
            context.append(html.Section([html.H2('Cena trhu'), html.P(artifact.status),
                           html.P('Vyber dataset s uloženým tržním artefaktem.', className='muted')], className='panel empty'))
        else:
            fig, message = charts.market_chart(artifact, dataset, interval, overlay_logs, overlay=overlay, candle=candle)
            context.append(html.Section([
                html.Div([html.Div([html.H2('Cena trhu'), html.Small('Svíčky ze sekundových vzorků mid' if candle else 'Mid ze sekundových vzorků')]),
                          link('Celý rozsah', state, t0_us=None, t1_us=None)], className='section-heading'),
                graph(fig, 'market-chart'), html.P(message, className='muted') if message else None,
                notice('Overlay: ' + overlay_logs['status']) if overlay_logs and overlay_logs['status'] != 'ověřeno' else None,
                html.Details([html.Summary('Podrobnosti trhu'), data_list(charts.market_stats(artifact.points, interval)),
                              html.P(f'Zdroj: registrovaný grid_1s · {len(artifact.points)} bodů · SHA-256 {artifact.digest}'),
                              html.P('OHLC ze sekundových vzorků mid, nikoli všech tržních trade eventů. Prázdné buckety jsou mezery.'),
                              html.P('Hloubka bid_visible / ask_visible je do 20 ticků. Imbalance používá množství na nejlepší ceně; nejde o obchodní signál.'),
                              html.P('Artefakt neobsahuje objem ani počet obchodů za sekundu.'), html.P(charts.SLICE_TEXT)])], className='panel market-panel'))
    else:
        selected = by_id.get(state.get('run'))
        if selected:
            context.append(run_detail(sources, selected, baseline, state, logs, dataset))
        else:
            context.append(html.Section([html.H2('Výsledky experimentů'), html.P(baseline_message(baseline, state), className='muted'),
                link('Zrušit filtr', state, hypothesis=None, problem=None) if state.get('hypothesis') or state.get('problem') else None,
                run_table(sources, relevant, state, baseline, logs)], className='panel results'))
        context.append(html.Details([html.Summary('Podrobnosti výzkumu · hypotézy a reporty'),
                                     hypothesis_tree(sources, relevant, state)], className='research-details'))
    context.append(provenance)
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
        html.Div([
            html.Label(['Dataset', dcc.Dropdown(id='dataset', clearable=False)]),
            html.Label(['Split', dcc.RadioItems(id='split', inline=True)]),
            html.Div([html.Label(['Baseline', dcc.Dropdown(id='baseline', placeholder='Připnutá baseline splitu')]),
                      dcc.Checklist(id='ref', options=[{'label': 'Zobrazit', 'value': 'on'}], value=['on'], className='baseline-switch')],
                     id='baseline-control', className='baseline-control')
        ], className='controls primary-controls'),
        html.Div([
            html.Label(['Zobrazení', dcc.RadioItems(id='price-mode', options=[{'label': 'Svíčky', 'value': 'candles'}, {'label': 'Linie', 'value': 'line'}], value='candles', inline=True)]),
            html.Label(['Interval svíčky', dcc.RadioItems(id='candle', options=[{'label': '30 s', 'value': '30'}, {'label': '60 s', 'value': '60'}, {'label': '5 min', 'value': '300'}], value='60', inline=True)], id='bucket-control'),
        ], id='market-controls', className='controls market-controls', style={'display': 'none'}),
        html.Details([html.Summary('Pokročilé volby'), html.Div([
            html.Label(['Otevřít běh', dcc.Dropdown(id='run', placeholder='Vyber běh')], id='run-control'),
            html.Label(['Obchody na trhu', dcc.Dropdown(id='overlay', placeholder='Bez značek')], id='overlay-control'),
            html.Div([html.Label(['Od [µs]', dcc.Input(id='t0_us', type='number', debounce=True, placeholder='Celý rozsah')]),
                      html.Label(['Do [µs]', dcc.Input(id='t1_us', type='number', debounce=True, placeholder='Celý rozsah')]),
                      html.Button('Celý rozsah', id='clear-slice', n_clicks=0)], className='slice-controls')
        ], className='controls')], className='advanced-controls'),
        html.Div(id='context-line', className='context-line'),
        dcc.Loading(html.Main(id='content'), type='dot', delay_show=250),
        html.Footer('Pouze čtení · lokální evidence · žádné spouštění, zápisy ani submission')
    ])
    control_ids = ['tab', 'dataset', 'split', 'baseline', 'ref', 'run', 'overlay', 't0_us', 't1_us']
    outputs = [Output('url', 'search'), Output('content', 'children'), Output('context-line', 'children')]
    outputs += [Output(name, 'value') for name in control_ids]
    outputs += [Output(name, 'options') for name in ('dataset', 'split', 'baseline', 'run', 'overlay')]
    outputs += [Output(name, 'style') for name in ('baseline-control', 'market-controls', 'bucket-control', 'run-control', 'overlay-control')]
    inputs = [Input('url', 'search'), *[Input(name, 'value') for name in control_ids], Input('reload', 'n_clicks'), Input('clear-slice', 'n_clicks'), Input('price-mode', 'value'), Input('candle', 'value')]

    @app.callback(outputs, inputs)
    def update(search, *values):
        control_values = dict(zip(control_ids, values[:len(control_ids)]))
        # The checklist holds ['on'] or []; the URL only records the off state.
        control_values['ref'] = None if 'on' in (control_values['ref'] or []) else 'off'
        candle = (values[-1] if values[-1] in ('30', '60', '300') else '60') if values[-2] != 'line' else None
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
                if trigger == 'baseline' and control_values['baseline']:
                    previous.pop('ref', None)
                if trigger == 'split':
                    previous.pop('t0_us', None)
                    previous.pop('t1_us', None)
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
        label = lambda r: f'{run_name(r)} · {r.id[-6:]}'
        options = lambda rows: [{'label': label(r), 'value': r.id} for r in sorted(rows, key=lambda r: r.id, reverse=True)]
        split_options = [{'label': s['name'] + (' 🔒' if s['name'] == 'test' and not sources.opening(dataset) else ''),
                          'value': s['name'], 'disabled': s['name'] == 'test' and not sources.opening(dataset)} for s in dataset['segments']] if dataset else []
        try:
            content = render(sources, datasets, runs, state, warnings, candle=candle)
        except Exception as error:
            content = notice(f'Panel se nepodařilo vykreslit: {type(error).__name__}: {error}', True)
        market_tab = state['tab'] == 'trh'
        show = lambda yes: {} if yes else {'display': 'none'}
        line = ('Test zamčen' if dataset and any(s['name'] == 'test' for s in dataset['segments']) and not sources.opening(dataset) else '')
        shown = state | {'ref': [] if state.get('ref') == 'off' else ['on']}
        return tuple([encode(state), content, line] + [shown.get(name) for name in control_ids] +
                     [[{'label': d['name'].replace('replacement-tape-20261107', 'Vývojová páska · 7. 11.').replace('round-1-public-20261107', 'Round 1 · 7. 11.'), 'value': key} for key, d in datasets.items()], split_options,
                      options([r for r in completed if r.split == state.get('split') and r.split != 'test']), options(visible), options([r for r in completed if r.split == state.get('split')])] +
                     [show(not market_tab), show(market_tab), show(candle is not None), show(not market_tab), show(market_tab)])


    @app.callback(Output('url', 'search', allow_duplicate=True),
                  Input('market-chart', 'relayoutData', allow_optional=True),
                  Input('pnl-chart', 'relayoutData', allow_optional=True), State('url', 'search'), prevent_initial_call=True)
    def zoom(relayout, pnl_relayout, search):
        relayout = pnl_relayout if ctx.triggered_id == 'pnl-chart' else relayout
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
