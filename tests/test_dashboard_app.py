"""A4/A6/A8/A10/A11: HTTP callback consumer, read-only and URL boundaries."""
import copy
import hashlib
import json
from unittest.mock import patch

from dashboard.app import create_app, safe_markdown
from dashboard.sources import Sources
from dashboard.state import parse, encode
from test_dashboard_sources import Fixture, ROOT, write


def callback(client, app, search='', *, trigger='url.search', values=None):
    key = next(iter(app.callback_map))
    spec = app.callback_map[key]
    defaults = {'url': search, 'tab': 'experimenty', 'depth': 'visible'} | (values or {})
    inputs = [{'id': x['id'], 'property': x['property'], 'value': defaults.get(x['id'])} for x in spec['inputs']]
    outputs = [{'id': x.component_id, 'property': x.component_property} for x in spec['output']]
    result = client.post('/_dash-update-component', json={'output': key, 'outputs': outputs, 'inputs': inputs,
                                                       'state': [], 'changedPropIds': [trigger]})
    if result.status_code != 200:
        raise AssertionError(result.get_data(as_text=True))
    return result.get_json()['response']


def snapshot(root):
    return {str(p.relative_to(root)): (p.stat().st_size, p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
            for p in root.rglob('*') if p.is_file()}


class AppTests(Fixture):
    def setUp(self):
        super().setUp()
        self.make_run('a')
        self.make_run('b', split='validation')
        self.app = create_app(self.root)
        self.client = self.app.server.test_client()
        self.dataset_id = self.dataset['id']

    def test_a4_explicit_baseline_and_split_mismatch_via_actual_dash_callback(self):
        response = callback(self.client, self.app)
        content = json.dumps(response['content'], ensure_ascii=False)
        self.assertIn('není připnutá baseline', content)
        self.assertNotIn('Δ base"', content)
        self.assertIsNone(response['baseline']['value'])
        response = callback(self.client, self.app, '?split=validation&baseline=a')
        self.assertIn('Baseline je z train', json.dumps(response['content'], ensure_ascii=False))
        response = callback(self.client, self.app, '?baseline=unknown')
        self.assertIn('nebyl nalezen', json.dumps(response['content'], ensure_ascii=False))
        response = callback(self.client, self.app, '?baseline=a&run=a')
        self.assertIn('Δ base', json.dumps(response['content'], ensure_ascii=False))
        self.assertIn('Detail běhu', json.dumps(response['content'], ensure_ascii=False))

    def test_pinned_baseline_is_split_default_and_can_be_switched_off(self):
        write(self.root / 'experiments/baselines.json', {self.dataset_id: {'train': 'a'}})
        response = callback(self.client, self.app, '?run=a')
        self.assertEqual(response['baseline']['value'], 'a')
        self.assertEqual(response['ref']['value'], ['on'])
        self.assertNotIn('baseline=', response['url']['search'])  # implied by the split, not stored
        self.assertIsNone(callback(self.client, self.app, '?split=validation')['baseline']['value'])
        explicit = callback(self.client, self.app, '?baseline=a&ref=off')
        self.assertIsNone(explicit['baseline']['value'])
        self.assertEqual(explicit['ref']['value'], [])
        self.assertIn('Baseline je vypnutá', json.dumps(explicit['content'], ensure_ascii=False))
        toggled = callback(self.client, self.app, '?ref=off', trigger='ref.value', values={'ref': ['on']})
        self.assertNotIn('ref=', toggled['url']['search'])
        self.assertEqual(toggled['baseline']['value'], 'a')

    def test_committed_baseline_curve_is_used_without_local_logs(self):
        directory, request, outcome = self.make_run('pinned')
        self.make_logs(directory, request, outcome, target=self.root / 'experiments/baseline-curves/pinned')
        run = next(r for r in Sources(self.root).runs() if r.id == 'pinned')
        self.assertEqual(Sources(self.root).logs(run)['status'], 'ověřeno')

    def test_baseline_curve_is_orange_under_the_candidate(self):
        from dashboard import charts
        logs = {'status': 'ověřeno', 'pnl': [{'timestamp_us': 0, 'pnl': 0}, {'timestamp_us': 10**6, 'pnl': 5}]}
        figure, _ = charts.pnl_chart(logs, logs, baseline_name='Baseline · x')
        self.assertEqual([t.line.color for t in figure.data], [charts.BASELINE_COLOR, '#287b87'])
        self.assertEqual(figure.data[0].name, 'Baseline · x')

    def test_a8_every_view_and_callback_are_read_only(self):
        before = snapshot(self.root)
        with patch('subprocess.run', side_effect=AssertionError('shell action')), \
             patch('experiment_tools.store.Store.list_runs', side_effect=AssertionError('unsafe list_runs')), \
             patch('experiment_tools.store.publish', side_effect=AssertionError('write')):
            self.assertEqual(self.client.get('/').status_code, 200)
            self.assertEqual(self.client.get('/_dash-layout').status_code, 200)
            for search in ('', '?run=a', '?run=a&baseline=a', '?split=validation', '?tab=trh&overlay=a', '?tab=trh&overlay=a&baseline=a'):
                response = callback(self.client, self.app, search)
                self.assertNotIn('Panel se nepodařilo', json.dumps(response, ensure_ascii=False))
        self.assertEqual(snapshot(self.root), before)

    def test_a10_real_labels_provenance_and_eof(self):
        app = create_app(ROOT)
        client = app.server.test_client()
        run = next(r for r in Sources(ROOT).runs()
                   if r.request.get('candidate', {}).get('candidate') == 'r0-tracker-smoke-C001')
        response = callback(client, app, encode({'dataset': run.dataset, 'run': run.id, 'baseline': run.id}))
        text = json.dumps(response, ensure_ascii=False)
        for expected in ('sekundové vzorky', 'nejde o nezávislé obchody', 'VČETNĚ EOF', 'syntetické přiřazení', 'actual_end_us', 'check', run.request['dataset']['provenance']):
            self.assertIn(expected, text)
        self.assertNotIn('EOF doběh příkazů po posledním eventu není', text)
        response = callback(client, app, encode({'dataset': run.dataset, 'tab': 'trh'}))
        text = json.dumps(response, ensure_ascii=False)
        self.assertIn('5750 bodů', text)
        self.assertIn('bid_visible', text)
        self.assertIn('nejlepší ceně', text)

    def test_a11_tab_callback_and_url_reload_preserve_context(self):
        search = '?split=validation&baseline=b&t0_us=3000000000&t1_us=3100000000&run=b'
        response = callback(self.client, self.app, search, trigger='tab.value', values={'tab': 'trh'})
        url = response['url']['search']
        for expected in ('tab=trh', 'split=validation', 'baseline=b', 't0_us=3000000000', 't1_us=3100000000'):
            self.assertIn(expected, url)
        reload = callback(self.client, self.app, url)
        self.assertEqual(reload['url']['search'], url)

    def test_url_invalid_parameters_and_bounds(self):
        datasets, runs = self.sources.datasets(), self.sources.runs()
        state, warnings = parse('?tab=wrong&dataset=missing&split=wrong&bogus=x&t0_us=nan&t1_us=inf', self.sources, datasets, runs)
        self.assertTrue(warnings)
        self.assertEqual(state['dataset'], self.dataset_id)
        self.assertEqual(state['split'], 'train')
        self.assertNotIn('t0_us', state)
        self.assertNotIn('bogus', state)
        state, warnings = parse('?split=validation&t0_us=0&t1_us=9999999999', self.sources, datasets, runs)
        segment = self.dataset['segments'][1]
        self.assertEqual((state['t0_us'], state['t1_us']), (segment['start_us'], segment['end_us']))
        self.assertIn('Řez omezen na validation', warnings)

    def test_a6_http_payload_does_not_leak_locked_final_or_market(self):
        # Re-register as an uninspected test partition, including a tempting secret outcome.
        self.dataset['segments'][-1].update(name='test', initial_exposure='uninspected')
        write(self.root / 'experiments/datasets' / (self.dataset_id + '.json'), self.dataset)
        directory, request, outcome = self.make_run('hidden-final', split='test')
        outcome['metrics']['pnl'] = 912345678
        write(directory / 'outcome.json', outcome)
        write(directory / 'result.json', {'pnl': 912345678})
        self.app = create_app(self.root)
        self.client = self.app.server.test_client()
        for search in ('?run=hidden-final', '?tab=trh&overlay=hidden-final&split=test', '?baseline=hidden-final'):
            response = callback(self.client, self.app, search)
            payload = json.dumps(response, ensure_ascii=False)
            self.assertNotIn('912345678', payload)
            self.assertNotIn('hidden-final', payload)
            self.assertIn('Test zamčen', payload)
        for path in ('/experiments/runs/hidden-final/outcome.json', '/data/snapshots/tape.csv'):
            # Dash's shell fallback may be 200 but must never serve filesystem content.
            self.assertNotIn('912345678', self.client.get(path).get_data(as_text=True))

    def test_report_does_not_load_remote_images_or_enable_html(self):
        self.assertEqual(safe_markdown('![x](https://outside/x.png) [y](javascript:alert)\n[x]: https://outside'), 'x y\n')

    def test_empty_store_and_corrupt_record_callback_survive(self):
        directory, _, _ = self.make_run('bad')
        (directory / 'request.json').write_text('not json')
        response = callback(self.client, self.app)
        self.assertIn('poškozený záznam', json.dumps(response, ensure_ascii=False))
        for path in (self.root / 'experiments/datasets').glob('*'):
            path.unlink()
        response = callback(self.client, self.app)
        self.assertIn('není registrovaný dataset', json.dumps(response, ensure_ascii=False))

    def test_cleanup_table_disclosures_and_tab_specific_controls(self):
        self.make_run('failed', status='failed')
        response = callback(self.client, self.app)
        content = response['content']['children']
        def nodes(value):
            if isinstance(value, dict):
                yield value
                yield from nodes(value.get('props', value).get('children'))
            elif isinstance(value, list):
                for item in value:
                    yield from nodes(item)
        disclosures = [n for n in nodes(content) if n.get('type') == 'Details']
        archive = next(n for n in disclosures if 'Chyby a nedokončené' in json.dumps(n, ensure_ascii=False))
        self.assertFalse(archive['props'].get('open', False))
        self.assertIn('failed', json.dumps(archive))
        table = next(n for n in nodes(content) if n.get('type') == 'Table')
        self.assertNotIn('failed', json.dumps(table))
        self.assertNotIn('Δ baseline', json.dumps(table))
        self.assertEqual(response['market-controls']['style'], {'display': 'none'})
        self.assertEqual(response['baseline-control']['style'], {})
        response = callback(self.client, self.app, '?tab=trh')
        self.assertEqual(response['baseline-control']['style'], {'display': 'none'})
        self.assertEqual(response['market-controls']['style'], {})

    def test_cleanup_default_single_price_axis_and_line_switch(self):
        from dashboard.market import DATASET
        app = create_app(ROOT)
        client = app.server.test_client()
        search = encode({'dataset': DATASET, 'tab': 'trh'})
        def figure(value):
            if isinstance(value, dict):
                if value.get('props', {}).get('id') == 'market-chart':
                    return value['props']['figure']
                return figure(value.get('props', value).get('children'))
            if isinstance(value, list):
                return next((found for item in value if (found := figure(item))), None)
        response = callback(client, app, search)
        fig = figure(response['content'])
        self.assertEqual([t['type'] for t in fig['data']], ['candlestick'])
        self.assertEqual(len(fig['data'][0]['x']), 96)
        self.assertNotIn('yaxis2', fig['layout'])
        dataset = Sources(ROOT).datasets()[DATASET]
        segment = next(s for s in dataset['segments'] if s['name'] == 'train')
        self.assertEqual(fig['layout']['xaxis']['range'], [segment['start_us'] / 1e6, segment['end_us'] / 1e6])
        self.assertFalse(fig['layout'].get('annotations'))
        self.assertFalse(fig['layout']['showlegend'])
        response = callback(client, app, search, trigger='price-mode.value', values={'price-mode': 'line'})
        self.assertEqual([t['type'] for t in figure(response['content'])['data']], ['scatter'])
        self.assertEqual(response['bucket-control']['style'], {'display': 'none'})
        for bucket in ('30', '60', '300'):
            response = callback(client, app, search, values={'candle': bucket})
            self.assertEqual([t['type'] for t in figure(response['content'])['data']], ['candlestick'])

    def test_cleanup_detail_one_pnl_chart_and_visible_penalty(self):
        directory, request, outcome = self.make_run('risk')
        outcome['metrics']['breach_penalty'] = 123
        self.make_logs(directory, request, outcome)
        response = callback(self.client, self.app, '?run=risk&baseline=a')
        text = json.dumps(response['content'], ensure_ascii=False)
        self.assertIn('Penalizace 123', text)
        self.assertIn('Podrobnosti běhu', text)
        self.assertNotIn('yaxis2', text)
        self.assertIn('Kandidát', text)

    def test_cleanup_split_control_resets_zoom_without_cross_split_delta(self):
        response = callback(self.client, self.app, '?tab=trh&baseline=a&t0_us=1000000&t1_us=2000000',
                            trigger='split.value', values={'split': 'validation'})
        self.assertEqual(response['split']['value'], 'validation')
        self.assertNotIn('t0_us', response['url']['search'])
        response = callback(self.client, self.app, response['url']['search'], trigger='tab.value', values={'tab': 'experimenty'})
        self.assertIn('Baseline je z train', json.dumps(response['content'], ensure_ascii=False))
        self.assertNotIn('Δ baseline"', json.dumps(response['content'], ensure_ascii=False))

    def test_cleanup_plotly_zoom_and_reset_on_both_charts(self):
        key = next(k for k in self.app.callback_map if k.startswith('url.search@'))
        for chart in ('market-chart', 'pnl-chart'):
            def zoom(data):
                return self.client.post('/_dash-update-component', json={
                    'output': key, 'outputs': {'id': 'url', 'property': 'search'},
                    'inputs': [{'id': name, 'property': 'relayoutData', 'value': data if name == chart else None}
                               for name in ('market-chart', 'pnl-chart')],
                    'state': [{'id': 'url', 'property': 'search', 'value': '?run=a&baseline=a'}],
                    'changedPropIds': [chart + '.relayoutData']})
            response = zoom({'xaxis.range[0]': 10, 'xaxis.range[1]': 20})
            self.assertEqual(response.status_code, 200)
            search = response.get_json()['response']['url']['search']
            self.assertIn('t0_us=10000000', search)
            self.assertIn('t1_us=20000000', search)
            response = zoom({'xaxis.autorange': True})
            self.assertNotIn('t0_us', response.get_json()['response']['url']['search'])
