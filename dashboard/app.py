"""Local, read-only research dashboard: JSON API over saved records plus a static React UI.

Every request re-reads the registry through `Sources`, so locked test runs, unauthorized
finals and unverified logs never reach the client. Nothing here writes or runs anything.
"""
import argparse
from bisect import bisect_left, bisect_right
import json
from pathlib import Path
import re

from flask import Flask, abort, jsonify, request, send_from_directory

from . import analysis, market, transfer
from .compare import compare
from .sources import METRICS, Sources, checked_id

STATIC = Path(__file__).parent / 'static'
MAX_RUNS = 8
MAX_FILLS = 5000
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
    'abs_inventory_q50': 'medián |pozice| [lot]',
    'abs_inventory_q68': '68. percentil |pozice| [lot]',
    'abs_inventory_q95': '95. percentil |pozice| [lot]',
    'abs_inventory_q997': '99,7. percentil |pozice| [lot]',
    'pnl_se': 'orientační; předpokládá nezávislé sekundové přírůstky',
}
EOF_TEXT = ('Poslední bod PnL na čase posledního market eventu obsahuje final_pnl včetně EOF doběhu; '
            'nejde o čistě kauzální stav v tomto čase.')
LABELS = {'replacement-tape-20261107': 'Vývojová páska · 7. 11.', 'round-1-public-20261107': 'Round 1 · archiv',
          'round-2-public-20261107': 'Round 2 · archiv',
          'round-3-public-20261108': 'Round 3 · 8. 11.'}


def safe_markdown(text):
    # Reports are text, never an arbitrary network/image loading capability.
    text = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'!?(\[[^\]]*\])\[[^\]]*\]', r'\1', text)
    return re.sub(r'^\s*\[[^\]]+\]:.*$', '', text, flags=re.MULTILINE)


def run_name(run):
    name = run.request.get('candidate', {}).get('candidate', 'Nečitelný záznam')
    return name.replace('r0-tracker-smoke', 'Kontrola evidence')


class Api:
    def __init__(self, sources):
        self.sources = sources
        self._logs = {}

    # -- guarded lookups -------------------------------------------------------------
    def dataset(self, dataset_id=None):
        datasets = self.sources.datasets()
        if not datasets:
            abort(404, 'V experiments/datasets/ není registrovaný dataset.')
        if dataset_id is None:
            return datasets, datasets.get(market.CURRENT) or next(iter(datasets.values()))
        if dataset_id not in datasets:
            abort(404, 'Neznámý dataset')
        return datasets, datasets[dataset_id]

    def open_segments(self, dataset):
        locked = not self.sources.opening(dataset)
        return {s['name']: s for s in self.view_segments(dataset) if not (s['name'] == 'test' and locked)}

    def view_segments(self, dataset):
        segments = list(dataset['segments'])
        labels = {r.split for r in self.sources.runs({dataset['id']: dataset})
                  if r.dataset == dataset['id'] and r.request.get('evaluation')}
        train = dataset['segments'][0]
        segments.extend({**train, 'name': label} for label in sorted(labels))
        return segments

    def runs(self, datasets, dataset):
        return [r for r in self.sources.runs(datasets) if r.dataset == dataset['id']]

    def selected(self, runs, ids, split=None):
        by_id = {r.id: r for r in runs}
        result = []
        for run_id in ids:
            checked_id(run_id)
            run = by_id.get(run_id)
            if run is None:
                abort(404, f'Běh nebyl nalezen nebo není přístupný: {run_id}')
            if split and run.split != split:
                abort(400, f'Běh {run_id} je z {run.split}, ne {split}')
            result.append(run)
        return result

    def logs(self, run):
        key = (run.id, json.dumps(run.outcome.get('output_sha256', {}), sort_keys=True))
        if key not in self._logs:
            result = self.sources.logs(run)
            if result['status'] != 'ověřeno':
                return result  # missing logs may appear later; do not cache failures
            self._logs[key] = result
        return self._logs[key]

    # -- views -----------------------------------------------------------------------
    def author(self, run):
        """Who did the run: its own recorded attribution, else the experiment's backfilled entry (may be a guess).

        `credited` is another member the experiment's backfilled entries name, e.g. the author of a strategy
        that someone else re-measured; it is shown beside the runner, never in place of them."""
        entries = self.sources.backfilled_attribution().get(run.request.get('hypothesis', {}).get('id'), [])
        recorded = run.request.get('attribution')
        if isinstance(recorded, dict):
            entry, estimated = recorded, False
            credited = next((e for e in entries if e.get('member') != entry.get('member')), None)
        else:
            if not entries:
                return None
            entry = entries[0]
            estimated = entry.get('confidence') == 'guess'
            credited = None
        return {'member': entry.get('member'), 'model': entry.get('model'),
                'reasoning_effort': entry.get('reasoning_effort'), 'estimated': estimated,
                'credited': credited and {'member': credited.get('member'), 'model': credited.get('model'),
                                          'reasoning_effort': credited.get('reasoning_effort'),
                                          'estimated': credited.get('confidence') == 'guess'}}

    def summary(self, run, with_curve=True):
        candidate = run.request.get('candidate', {})
        hypothesis = run.request.get('hypothesis', {})
        note = run.notes[-1] if run.notes else None
        return {
            'id': run.id, 'name': run_name(run), 'candidate': candidate.get('candidate'),
            'experiment': hypothesis.get('id'), 'revision': candidate.get('hypothesis_revision'),
            'claim': hypothesis.get('claim'), 'author': self.author(run), 'split': run.split, 'status': run.status,
            'created': run.request.get('created_utc'), 'params': candidate.get('params', {}),
            'strategy': candidate.get('strategy'), 'metrics': run.metrics,
            'whole_dataset': self.sources.whole_dataset_result(run),
            'note': {'conclusion': note['conclusion'], 'text': note['text']} if note else None,
            'warnings': run.warnings, 'error': run.error or (run.outcome.get('error') or {}).get('message', ''),
            'curve': self.logs(run)['status'] if with_curve and run.status == 'completed' else None,
        }

    def state(self):
        datasets = self.sources.datasets()
        result = []
        # Current round first: the frontend opens the first dataset when the URL names none.
        for dataset in sorted(datasets.values(), key=lambda d: d['id'] != market.CURRENT):
            artifact = market.load(self.sources, dataset)
            locked = not self.sources.opening(dataset)
            result.append({
                'id': dataset['id'], 'name': dataset['name'], 'label': LABELS.get(dataset['name'], dataset['name']),
                'provenance': dataset['provenance'], 'first_us': dataset['first_us'],
                'segments': [{'name': s['name'], 'start_us': s['start_us'], 'end_us': s['end_us'],
                              'locked': s['name'] == 'test' and locked, 'exposure': s.get('initial_exposure')}
                             for s in self.view_segments(dataset)],
                'market': {'status': artifact.status, 'end_us': artifact.end_us or None,
                           'points': len(artifact.points), 'digest': artifact.digest},
            })
        return {'datasets': result, 'errors': self.sources.errors, 'definitions': DEFINITIONS,
                'metrics': list(METRICS), 'eof': EOF_TEXT}

    def run_list(self, dataset_id):
        datasets, dataset = self.dataset(dataset_id)
        # Unreadable records stay visible so they get fixed, never silently dropped.
        runs = self.runs(datasets, dataset) + [r for r in self.sources.runs(datasets) if not r.request]
        return {'runs': [self.summary(r) for r in sorted(runs, key=lambda r: r.request.get('created_utc', r.id), reverse=True)],
                'errors': self.sources.errors}

    def series(self, dataset_id, split, ids, block, t0=None, t1=None):
        datasets, dataset = self.dataset(dataset_id)
        segments = self.open_segments(dataset)
        if split not in segments:
            abort(403, 'Split neexistuje nebo je zamčen')
        segment = segments[split]
        low, high = segment['start_us'], segment['end_us']
        if t0 is not None and t1 is not None:
            low, high = max(low, t0), min(high, t1)
            if low >= high:
                abort(400, 'Prázdný časový řez')
        if len(ids) > MAX_RUNS:
            abort(400, f'Nejvýše {MAX_RUNS} běhů najednou')
        runs = self.selected(self.runs(datasets, dataset), ids, split)
        artifact = market.load(self.sources, dataset)
        points, status = [], artifact.status
        if artifact.status == 'ověřeno':
            if low >= artifact.end_us:
                status = 'Tržní grid tohoto datasetu končí na ' + f'{artifact.end_us / 1e6:.0f} s (pravidla: grafy jen na train).'
            else:
                times = [p['timestamp_us'] for p in artifact.points]
                points = artifact.points[bisect_right(times, low):bisect_right(times, high)]
                if high > artifact.end_us:
                    status = f'ověřeno · grid končí na {artifact.end_us / 1e6:.0f} s'
        curves, verified = {}, {}
        for run in runs:
            logs = self.logs(run) if run.status == 'completed' else {'status': 'běh nedokončen'}
            if logs['status'] != 'ověřeno':
                curves[run.id] = {'status': logs['status']}
                if run.request.get('evaluation'):
                    curves[run.id]['folds'] = self.sources.fold_curves(run)
                continue
            verified[run.id] = logs
            pnl = [p for p in logs['pnl'] if low <= p['timestamp_us'] <= high]
            fill_times = [f['timestamp_us'] for f in logs['fills']]
            inventory = [f['inventory'] for f in logs['fills']]
            curves[run.id] = {'status': 'ověřeno', 't': [p['timestamp_us'] / 1e6 for p in pnl],
                              'pnl': [p['pnl'] for p in pnl],
                              'inventory': [analysis.asof(fill_times, inventory, p['timestamp_us'], 0.0) for p in pnl]}
        blocks, summary = analysis.attribution(points, verified, low, high, block)
        return {
            'interval': [low, high], 'block': block,
            'market': {'status': status, 't': [p['timestamp_us'] / 1e6 for p in points],
                       **{k: [p[k] for p in points] for k in ('mid', 'bid', 'ask', 'spread', 'imbalance',
                                                             'signed_volume', 'volume', 'ofi')}},
            'runs': curves, 'blocks': blocks, 'summary': summary,
        }

    def fills(self, dataset_id, run_id, t0, t1):
        datasets, dataset = self.dataset(dataset_id)
        run = self.selected(self.runs(datasets, dataset), [run_id])[0]
        logs = self.logs(run) if run.status == 'completed' else {'status': 'běh nedokončen'}
        if logs['status'] != 'ověřeno':
            return {'status': logs['status'], 'fills': []}
        times = [f['timestamp_us'] for f in logs['fills']]
        selected = logs['fills'][bisect_left(times, t0):bisect_left(times, t1)]
        if len(selected) > MAX_FILLS:
            return {'status': f'V rozsahu je {len(selected)} fillů; přibliž graf pod {MAX_FILLS}.', 'fills': []}
        return {'status': 'ověřeno', 'fills': [{'t': f['timestamp_us'] / 1e6, 'side': f['side'], 'price': f['price'],
                                                'quantity': f['quantity']} for f in selected]}

    def comparison(self, dataset_id, ids):
        datasets, dataset = self.dataset(dataset_id)
        if not 1 <= len(ids) <= MAX_RUNS:
            abort(400, f'Vyber 1–{MAX_RUNS} běhů')
        runs = self.selected(self.runs(datasets, dataset), ids)
        reference = runs[0]
        rows = []
        for run in runs:
            check = compare(run, reference) if run is not reference and 'test' not in (run.split, reference.split) else None
            rows.append({**self.summary(run, with_curve=False),
                         'comparison': {'level': check.level, 'delta': check.delta,
                                        'checks': [c for c in check.checks if c['status'] != '✓']} if check else None})
        keys = sorted({k for r in runs for k in r.request.get('candidate', {}).get('params', {})})
        params = [{'name': k, 'values': [r.request['candidate'].get('params', {}).get(k) for r in runs]} for k in keys]
        for p in params:
            p['differs'] = len({json.dumps(v, sort_keys=True) for v in p['values']}) > 1
        return {'runs': rows, 'params': params}

    def detail(self, dataset_id, run_id):
        datasets, dataset = self.dataset(dataset_id)
        run = self.selected(self.runs(datasets, dataset), [run_id])[0]
        outcome = {k: run.outcome.get(k) for k in ('status', 'runtime_seconds', 'exit_code', 'actual_end_us',
                                                   'last_market_event_us', 'execution_config', 'stderr_tail', 'error')}
        logs = self.logs(run) if run.status == 'completed' else {'status': 'běh nedokončen', 'paths': []}
        return {**self.summary(run), 'notes': run.notes, 'hypothesis': run.request.get('hypothesis'),
                'segment': run.request.get('segment'), 'environment': run.request.get('environment'),
                'git': run.request.get('git'), 'outcome': outcome,
                'log_paths': [str(p) for p in self.sources.log_paths(run)], 'log_status': logs['status']}

    def hypotheses(self, dataset_id):
        datasets, dataset = self.dataset(dataset_id)
        runs = self.runs(datasets, dataset)
        result = {}
        for h in self.sources.hypotheses():
            reference = f'{h["id"]}-r{h["revision"]}'
            related = [r.id for r in runs if r.request.get('candidate', {}).get('hypothesis_revision') == reference]
            if not related:
                continue
            result.setdefault(h['id'], []).append({'revision': h['revision'], 'claim': h['claim'],
                                                   'reason': h['change_reason'] or h['rationale'], 'runs': related})
        return {'hypotheses': [{'id': k, 'revisions': v} for k, v in result.items()]}

    def report(self, hypothesis_id):
        try:
            return {'markdown': safe_markdown(self.sources.report(hypothesis_id))}
        except (OSError, ValueError, UnicodeError):
            abort(404, 'Lokální report chybí')


def integer(name):
    value = request.args.get(name)
    if value is None or value == '':
        return None
    try:
        return int(float(value))
    except (ValueError, OverflowError):
        abort(400, f'Neplatné číslo: {name}')


def id_list():
    return [x for x in request.args.get('runs', '').split(',') if x][:MAX_RUNS + 1]


def create_app(root=None, logs_roots=()):
    api = Api(Sources(root or Path(__file__).resolve().parents[1], logs_roots))
    app = Flask(__name__, static_folder=None)
    app.api = api

    @app.after_request
    def headers(response):
        response.headers['Content-Security-Policy'] = ("default-src 'self'; style-src 'self' 'unsafe-inline'; "
                                                       "img-src 'self' data:; font-src 'self' data:; connect-src 'self'")
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Cache-Control'] = 'no-store' if request.path.startswith('/api/') else response.headers.get('Cache-Control', '')
        return response

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    def error(exc):
        return jsonify(error=exc.description), exc.code

    @app.errorhandler(ValueError)
    def invalid(exc):
        return jsonify(error=str(exc)), 400

    @app.get('/api/state')
    def state():
        return jsonify(api.state())

    @app.get('/api/runs')
    def runs():
        return jsonify(api.run_list(request.args.get('dataset')))

    @app.get('/api/series')
    def series():
        block = integer('block') or 300
        return jsonify(api.series(request.args.get('dataset'), request.args.get('split', 'train'), id_list(),
                                  block, integer('t0'), integer('t1')))

    @app.get('/api/fills')
    def fills():
        t0, t1 = integer('t0'), integer('t1')
        if t0 is None or t1 is None:
            abort(400, 'Chybí t0/t1')
        return jsonify(api.fills(request.args.get('dataset'), request.args.get('run', ''), t0, t1))

    @app.get('/api/compare')
    def comparison():
        return jsonify(api.comparison(request.args.get('dataset'), id_list()))

    @app.get('/api/run')
    def detail():
        return jsonify(api.detail(request.args.get('dataset'), request.args.get('id', '')))

    @app.get('/api/hypotheses')
    def hypotheses():
        return jsonify(api.hypotheses(request.args.get('dataset')))

    @app.get('/api/report')
    def report():
        return jsonify(api.report(checked_id(request.args.get('id', ''))))

    @app.get('/api/round2-transfer')
    def round2_transfer():
        try:
            return jsonify(transfer.load_transfer(api.sources))
        except FileNotFoundError:
            abort(404, 'Uložené srovnání Round 2 v tomto checkoutu chybí.')

    @app.get('/static/<path:name>')
    def assets(name):
        return send_from_directory(STATIC, name, max_age=3600)

    @app.get('/')
    def index():
        if not (STATIC / 'index.html').is_file():
            return ('Frontend není sestaven: cd dashboard/web && pnpm install && pnpm build', 503)
        return send_from_directory(STATIC, 'index.html', max_age=0)

    return app


def main():
    parser = argparse.ArgumentParser(description='Lokální dashboard uložených experimentů (pouze čtení).')
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--logs-root', action='append', type=Path, default=[],
                        help='další adresář s logs/experiments/<run> (např. jiný worktree)')
    parser.add_argument('--port', type=int, default=8051)
    parser.add_argument('--debug', action='store_true')
    args = parser.parse_args()
    print(f'Dashboard: http://127.0.0.1:{args.port}/')
    create_app(args.root, args.logs_root).run(host='127.0.0.1', port=args.port, debug=args.debug, use_reloader=False)
