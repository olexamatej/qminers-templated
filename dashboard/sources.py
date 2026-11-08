"""Bounded, symlink-free reads of saved records. Never opens market tapes."""
import csv
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import stat

from experiment_tools.models import Candidate, Dataset, Hypothesis
from experiment_tools.evaluation import EVALUATION_SEGMENTS, EvaluationSpec, make_plan

JSON_LIMIT = 2 * 1024 * 1024
SERIES_LIMIT = 50 * 1024 * 1024
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,100}\Z')
METRICS = ('pnl cash inventory terminal_markout breach_penalty drawdown_sampled fills '
           'own_fill_events closed_position_cycles traded_volume abs_inventory_q50 '
           'abs_inventory_q68 abs_inventory_q95 abs_inventory_q997 pnl_se').split()
RISK = ('public_depth', 'order_accept_delay_ms', 'max_position', 'max_potential_position',
        'position_breach_penalty_per_second')
REMOTE_RECEIPT = 'remote-http-client-receipt-v1'


def checked_id(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError('Neplatné ID')
    return value


def read_bytes(path, limit=JSON_LIMIT):
    """Walk with directory descriptors: reject symlinks, including raced parents."""
    path = Path(path).absolute()
    if '..' in path.parts:
        raise ValueError('Traversal odmítnut')
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
    try:
        for component in path.parts[1:-1]:
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        leaf = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        with os.fdopen(leaf, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
                raise ValueError('Soubor příliš velký nebo není běžný soubor')
            content = stream.read(limit + 1)
            if len(content) > limit:
                raise ValueError('Soubor příliš velký')
            return content
    finally:
        os.close(fd)


def finite_tree(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('Nekonečné číslo')
    if isinstance(value, dict):
        for child in value.values():
            finite_tree(child)
    if isinstance(value, list):
        for child in value:
            finite_tree(child)


def read_json(path):
    value = json.loads(read_bytes(path))
    if not isinstance(value, dict):
        raise ValueError('JSON není objekt')
    finite_tree(value)
    return value


def entries(path):
    # Do not enumerate through a symlinked registry directory.
    path = Path(path)
    for parent in (path, *path.parents):
        if parent.is_symlink():
            raise ValueError('Symlink odmítnut')
    if not path.exists():
        return []
    with os.scandir(path) as scan:
        result = []
        for item in scan:
            if len(result) >= 10000:
                raise ValueError('Příliš mnoho záznamů (limit 10000)')
            result.append(Path(item.path))
    return sorted(result)


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError('Očekáváno konečné číslo')
    return value


def run_signature(directory):
    """Change detector for one run directory: raw request/outcome bytes (rewrites can keep size and mtime)
    plus the notes directory mtime (notes are added, never edited). Reading is cheap; validating is not."""
    signature = []
    for name in ('request.json', 'outcome.json'):
        try:
            signature.append(hashlib.sha256((directory / name).read_bytes()).digest())
        except OSError:
            signature.append(None)
    try:
        signature.append((directory / 'notes').lstat().st_mtime_ns)
    except OSError:
        signature.append(None)
    return tuple(signature)


def fingerprint(value):
    content = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()
    return hashlib.sha256(content).hexdigest()


@dataclass
class Run:
    id: str
    status: str = 'corrupt_or_incomplete'
    request: dict = field(default_factory=dict)
    outcome: dict = field(default_factory=dict)
    notes: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    error: str = ''

    @property
    def dataset(self):
        return self.request.get('candidate', {}).get('dataset')

    @property
    def split(self):
        if self.request.get('evaluation'):
            return EVALUATION_SEGMENTS.get(self.request['evaluation']['protocol'], 'unknown-evaluation')
        return self.request.get('segment', {}).get('name')

    @property
    def metrics(self):
        return self.outcome.get('metrics', {}) if self.status == 'completed' else {}


class Sources:
    def __init__(self, root, logs_roots=()):
        self.root = Path(root).absolute()
        self.base = self.root / 'experiments'
        self.logs_roots = tuple(Path(p).absolute() for p in logs_roots)
        self.errors = []
        self._backfill = None
        self._runs = {}  # run id -> ((registry, file signature), Run)

    def whole_dataset_result(self, run):
        """Read an explicitly recorded whole-tape audit, never sum reset split accounts.

        These historical aggregates are separate from guarded test runs. Match the
        dataset, frozen strategy bytes and parameters before attaching one to a run.
        """
        if run.status != 'completed':
            return None
        try:
            experiment = checked_id(run.request['hypothesis']['id'])
            path = self.base / experiment / 'whole-dataset-results.json'
            try:
                records = read_json(path)['results']
            except FileNotFoundError:
                return None
            candidate = run.request['candidate']
            record = records.get(candidate['candidate'])
            if not record:
                return None
            digest = record['strategy_sha256']
            if (not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest)
                    or digest != candidate['source_sha256'].get(candidate['strategy'])
                    or record['dataset'] != run.dataset or record['params'] != candidate['params']
                    or record['seed'] != candidate['seed'] or candidate['artifacts']):
                return None
            return {'pnl': number(record['pnl']), 'source': f'experiments/{experiment}/README.md · §3'}
        except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
            self.errors.append(f'Výsledek celé pásky {run.id}: {error}')
            return None

    def backfilled_attribution(self):
        """experiments/attribution.json: per experiment, who did work recorded before runs captured it.

        Cached on file identity, so a deploy that rewrites the file is picked up without a restart."""
        path = self.base / 'attribution.json'
        try:
            info = path.stat()
        except OSError:
            return {}
        identity = (info.st_mtime_ns, info.st_size)
        if self._backfill is None or self._backfill[0] != identity:
            try:
                self._backfill = (identity, read_json(path))
            except (ValueError, OSError) as error:
                self.errors.append(f'attribution.json: {error}')
                self._backfill = (identity, {})
        return self._backfill[1]

    def datasets(self):
        result = {}
        self.errors = []
        try:
            paths = entries(self.base / 'datasets')
        except (ValueError, OSError) as error:
            self.errors.append(str(error))
            return result
        for path in paths:
            try:
                record = Dataset.model_validate(read_json(path)).model_dump()
                if path.name != record['id'] + '.json':
                    raise ValueError('ID datasetu nesouhlasí')
                result[record['id']] = record
            except (ValueError, OSError, RecursionError) as error:
                self.errors.append(f'{path.name}: {error}')
        return result

    def request(self, run_id):
        value = read_json(self.base / 'runs' / checked_id(run_id) / 'request.json')
        if value['id'] != run_id:
            raise ValueError('ID běhu nesouhlasí')
        Candidate.model_validate(value['candidate'])
        dataset = Dataset.model_validate(value['dataset']).model_dump()
        Hypothesis.model_validate(value['hypothesis'])
        if value['segment'] not in dataset['segments'] or value['candidate']['dataset'] != dataset['id']:
            raise ValueError('Segment nebo dataset nesouhlasí')
        if not isinstance(value['final'], bool):
            raise ValueError('Neplatný final příznak')
        if value.get('evidence_origin') == REMOTE_RECEIPT:
            self.remote_receipt(value)
            return value
        if not isinstance(value['environment'], dict) or not isinstance(value['environment']['packages'], dict):
            raise ValueError('Chybí prostředí')
        if not value['environment'].get('python') or not value.get('account_mode'):
            raise ValueError('Chybí Python/account mode')
        if not isinstance(value.get('git', {}), dict):
            raise ValueError('Neplatná Git metadata')
        if not isinstance(value.get('worker_command', []), list) or not all(
                isinstance(arg, str) for arg in value.get('worker_command', [])):
            raise ValueError('Neplatný worker command')
        number(value['timeout_seconds'])
        datetime.fromisoformat(value['created_utc'])
        checked_id(value['bundle'])
        return value

    def remote_receipt(self, value):
        """Accept exported upload evidence without inventing the missing worker provenance."""
        dataset = Dataset.model_validate(value['dataset'])
        evaluation = value['evaluation']
        if (value['final'] or value['segment']['name'] != 'train'
                or evaluation['scope'] != 'train-only'
                or evaluation['protocol'] != 'expanding-walk-forward-v1'
                or fingerprint(evaluation['folds']) != fingerprint(
                    [fold.to_dict() for fold in make_plan(dataset, EvaluationSpec())])):
            raise ValueError('Remote receipt vyžaduje výchozí train-only walk-forward')
        if (not isinstance(value['environment'], dict)
                or value['environment'].get('remote_environment_not_exported') is not True
                or not value.get('account_mode')
                or not re.fullmatch('[a-f0-9]{32}', value['remote_job'])
                or not re.fullmatch('[a-f0-9]{40}', value['local_source_commit'])):
            raise ValueError('Neplatný remote receipt')
        datetime.fromisoformat(value['created_utc'])
        directory = self.base / 'runs' / value['id']
        candidate = value['candidate']
        uploaded = read_bytes(directory / 'source/strategy.py', 1024 * 1024)
        if hashlib.sha256(uploaded).hexdigest() != candidate['source_sha256'].get(candidate['strategy']):
            raise ValueError('Nesouhlasí hash odeslané strategie')
        response = read_json(directory / 'remote-response.json')
        outcome = read_json(directory / 'outcome.json')
        if response['run'] != value['id'] or response['outcome'] != outcome:
            raise ValueError('Remote odpověď nesouhlasí s uloženým výsledkem')
        if outcome['status'] == 'completed':
            if [fold['validation'] for fold in outcome['folds']] != [fold['validation'] for fold in evaluation['folds']]:
                raise ValueError('Remote foldy nesouhlasí s plánem')

    def opening(self, dataset):
        """Validate opening + frozen payload + authorization, fail closed."""
        try:
            opening = read_json(self.base / 'final' / dataset['id'] / 'opening.json')
            request = self.request(opening['run'])
            self._authorization(request, dataset, opening['bundle'])
            return opening
        except (ValueError, OSError, KeyError, TypeError, RecursionError):
            return None

    def _authorization(self, request, dataset, bundle):
        authorization = read_json(self.base / 'runs' / request['id'] / 'final_authorization.json')
        payload = {k: request[k] for k in ('candidate', 'dataset', 'hypothesis', 'environment', 'account_mode')}
        if (not request['final'] or request['segment']['name'] != 'test'
                or request['dataset'] != dataset or request['bundle'] != bundle
                or fingerprint(payload) != bundle
                or authorization.get('run') != request['id'] or authorization.get('bundle') != bundle):
            raise ValueError('Neplatná autorizace finálu')

    def authorized(self, request, dataset):
        opening = self.opening(dataset)
        if not opening:
            return False
        try:
            self._authorization(request, dataset, opening['bundle'])
            current = request
            seen = set()
            while current['id'] != opening['run']:
                if current['id'] in seen or len(seen) > 100:
                    return False
                seen.add(current['id'])
                previous = checked_id(current['retry'])
                record = read_json(self.base / 'final' / dataset['id'] / 'retries' / f'{previous}.json')
                if record.get('run') != current['id'] or record.get('bundle') != opening['bundle']:
                    return False
                current = self.request(previous)
                self._authorization(current, dataset, opening['bundle'])
                if read_json(self.base / 'runs' / previous / 'outcome.json').get('status') != 'failed':
                    return False
            return True
        except (ValueError, OSError, KeyError, TypeError):
            return False

    def runs(self, datasets=None):
        """Validated runs. Settled runs are reused while their files are unchanged and their dataset still
        matches the registry; re-validating ~1k request.json files costs seconds and every endpoint lists runs."""
        datasets = self.datasets() if datasets is None else datasets
        result = []
        try:
            paths = entries(self.base / 'runs')
        except (ValueError, OSError) as error:
            self.errors.append(str(error))
            return result
        for directory in paths:
            if not directory.is_dir() and not directory.is_symlink():
                continue
            signature = run_signature(directory)
            cached = self._runs.get(directory.name)
            if cached and cached[0] == signature and datasets.get(cached[1].dataset) == cached[1].request['dataset']:
                result.append(cached[1])
                continue
            run = self.load_run(directory, datasets)
            if run is None:
                continue
            # Unfinished runs carry age-based warnings; final/test runs depend on the opening record.
            if run.status in ('completed', 'failed') and not (
                    run.request['final'] or run.request['segment']['name'] == 'test'):
                self._runs[directory.name] = (signature, run)
            result.append(run)
        return result

    def load_run(self, directory, datasets):
        """Parse and validate one run directory; None when a gated final/test run is not authorized."""
        run = Run(directory.name)
        try:
            request = self.request(run.id)
            dataset = datasets.get(request['candidate']['dataset'])
            if not dataset or request['dataset'] != dataset:
                raise ValueError('Registrace datasetu nesouhlasí')
            # Gate before reading outcome, notes, or any local logs.
            if request['final'] or request['segment']['name'] == 'test':
                if not self.authorized(request, dataset):
                    return None
            run.request = request
            if request.get('evidence_origin') == REMOTE_RECEIPT:
                run.warnings.append('Remote HTTP upload: metriky z API; úplná provenance a PnL křivky nejsou dostupné.')
            run.status = 'unfinished'
            if (directory / 'outcome.json').exists() or (directory / 'outcome.json').is_symlink():
                outcome = read_json(directory / 'outcome.json')
                if outcome['status'] not in ('completed', 'failed'):
                    raise ValueError('Neznámý stav')
                if outcome['status'] == 'completed':
                    evaluation = request.get('evaluation')
                    required_metrics = ('pnl', 'breach_penalty', 'drawdown_sampled', 'fills', 'traded_volume',
                                        'pnl_per_second', 'worst_fold_pnl') if evaluation else METRICS
                    for name in required_metrics:
                        if name == 'pnl_se' and outcome['metrics'][name] is None:
                            continue
                        number(outcome['metrics'][name])
                    if not isinstance(outcome.get('output_sha256', {}), dict):
                        raise ValueError('Neplatné hashe výstupů')
                    for name in RISK:
                        number(outcome['execution_config'][name])
                    if evaluation:
                        if (evaluation['protocol'] not in EVALUATION_SEGMENTS
                                or outcome['completed_folds'] != outcome['planned_folds']
                                or len(outcome['folds']) != outcome['planned_folds']):
                            raise ValueError('Neplatná nebo neúplná walk-forward evaluace')
                        run.warnings.append(evaluation['protocol'] + ': samostatné účty po foldech; křivky jsou v folds/<n>/pnl.csv.')
                    else:
                        result_json = read_json(directory / 'result.json')
                        read_json(directory / 'metadata.json')
                        if result_json['pnl'] != outcome['metrics']['pnl']:
                            raise ValueError('result.pnl ≠ metrics.pnl')
                        start, end = request['segment']['start_us'], request['segment']['end_us']
                        last, actual = outcome['last_market_event_us'], outcome['actual_end_us']
                        if not start <= number(last) < end or number(actual) < last:
                            raise ValueError('Neplatný konec běhu')
                else:
                    if not isinstance(outcome['error']['message'], str):
                        raise ValueError('Chybí chyba')
                run.outcome = outcome
                run.status = outcome['status']
            if run.status == 'unfinished':
                created = datetime.fromisoformat(request['created_utc'])
                age = (datetime.now(timezone.utc) - created).total_seconds()
                run.warnings.append('pravděpodobně přerušeno' if age > request['timeout_seconds'] + 60 else 'možná běží')
            for path in entries(directory / 'notes'):
                try:
                    note = read_json(path)
                    if (note['run'] != run.id or note['conclusion'] not in
                            ('supported', 'refuted', 'inconclusive', 'comment') or not isinstance(note['text'], str)
                            or not isinstance(note.get('created_utc'), str)):
                        raise ValueError('Neplatná poznámka')
                    run.notes.append(note)
                except (ValueError, OSError, KeyError, TypeError):
                    run.warnings.append('Poškozená poznámka')
        except (ValueError, OSError, KeyError, TypeError, RecursionError) as error:
            run.status = 'corrupt_or_incomplete'
            run.outcome = {}
            run.error = str(error)
        return run

    def log_paths(self, run):
        # Prefer archived run outputs, then older exported curves and local diagnostics.
        paths = [self.base / 'runs' / run.id, self.base / 'baseline-curves' / run.id,
                 self.root / 'logs' / 'experiments' / run.id]
        command = run.request.get('worker_command', [])
        if isinstance(command, list) and command and isinstance(command[-1], str) and Path(command[-1]).is_absolute():
            path = Path(command[-1])
            # A saved command is not a general filesystem read capability.
            if path.name == run.id and path.parent.name == 'experiments' and path.parent.parent.name == 'logs':
                paths.append(path)
        for root in self.logs_roots:
            paths.extend((root / run.id, root / 'experiments' / run.id))
        return list(dict.fromkeys(paths))

    def fold_curves(self, run):
        """Read saved fold accounts separately; never stitch their PnL together."""
        if run.status != 'completed' or not run.request.get('evaluation'):
            return []
        curves = []
        for planned in run.request['evaluation']['folds']:
            fold = planned['fold']
            curve = {'fold': fold, 'validation': planned['validation'], 'status': 'chybí',
                     't': [], 'pnl': [], 'integrity': 'bez dobového hashe'}
            curves.append(curve)
            try:
                if type(fold) is not int or fold < 1:
                    raise ValueError('Neplatný fold')
                start, end = planned['validation']
                train = run.request['dataset']['segments'][0]
                if not train['start_us'] <= start < end <= train['end_us']:
                    raise ValueError('Fold mimo train')
                target = self.base / 'runs' / run.id / 'folds' / str(fold)
                content = read_bytes(target / 'pnl.csv', SERIES_LIMIT)
                recorded = next(r for r in run.outcome['folds'] if r['fold'] == fold)
                expected = recorded.get('output_sha256', {}).get('pnl.csv')
                if expected:
                    if hashlib.sha256(content).hexdigest() != expected:
                        raise ValueError('nesedí hash')
                    curve['integrity'] = 'SHA-256'
                metadata = read_json(target / 'metadata.json')
                reader = csv.DictReader(io.StringIO(content.decode()))
                if not {'timestamp_us', 'pnl'}.issubset(reader.fieldnames or []):
                    raise ValueError('Chybí sloupce logu')
                points = []
                for row in reader:
                    timestamp, pnl = int(row['timestamp_us']), number(float(row['pnl']))
                    if not start <= timestamp < end or (points and timestamp <= points[-1][0]):
                        raise ValueError('Neplatný čas křivky')
                    points.append((timestamp, pnl))
                if (not points or points[-1][0] != metadata['last_market_event_us']
                        or points[-1][1] != recorded['metrics']['pnl']
                        or list(recorded['validation']) != list(planned['validation'])):
                    raise ValueError('PnL nesouhlasí s výsledkem foldu')
                curve.update(status='ověřeno', t=[t / 1e6 for t, _ in points],
                             pnl=[p for _, p in points])
            except (OSError, ValueError, KeyError, TypeError, UnicodeError, StopIteration) as error:
                curve['status'] = str(error) or 'chybí výsledek foldu'
        return curves

    def logs(self, run):
        result = {'status': 'chybí', 'pnl': [], 'fills': [], 'paths': [str(p) for p in self.log_paths(run)]}
        if run.request.get('evaluation'):
            result['status'] = 'walk-forward: oddělené křivky jednotlivých foldů'
            return result
        if run.status != 'completed':
            return result
        dataset = self.datasets().get(run.dataset)
        if not dataset or ((run.split == 'test' or run.request.get('final')) and not self.authorized(run.request, dataset)):
            result['status'] = 'test zamčen'
            return result
        for directory in self.log_paths(run):
            try:
                contents = {}
                for name in ('pnl.csv', 'fills.csv'):
                    content = read_bytes(directory / name, SERIES_LIMIT)
                    if hashlib.sha256(content).hexdigest() != run.outcome.get('output_sha256', {}).get(name):
                        raise ValueError('nesedí hash')
                    contents[name] = content
                pnl = self._series(contents['pnl.csv'], run, False)
                fills = self._series(contents['fills.csv'], run, True)
                if not pnl or pnl[-1]['pnl'] != run.metrics['pnl'] or pnl[-1]['timestamp_us'] != run.outcome['last_market_event_us']:
                    raise ValueError('PnL nesouhlasí s výsledkem')
                if (fills[-1]['cash'] if fills else 0) != run.metrics['cash'] or (fills[-1]['inventory'] if fills else 0) != run.metrics['inventory']:
                    raise ValueError('Fill účetnictví nesouhlasí')
                result.update(status='ověřeno', pnl=pnl, fills=fills)
                return result
            except (FileNotFoundError, NotADirectoryError):
                # A worker path from another machine (e.g. /home/... on macOS) is simply absent here.
                continue
            except (ValueError, OSError, KeyError, TypeError, UnicodeError) as error:
                result['status'] = str(error)
        return result

    def _series(self, content, run, fills):
        reader = csv.DictReader(io.StringIO(content.decode()))
        required = ('timestamp_us', 'order_id', 'side', 'price', 'quantity', 'cash', 'inventory') if fills else ('timestamp_us', 'elapsed_s', 'pnl')
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError('Chybí sloupce logu')
        start = run.request['segment']['start_us']
        end = run.outcome['actual_end_us'] if fills else run.outcome['last_market_event_us']
        locked = next((s['start_us'] for s in run.request['dataset']['segments'] if s['name'] == 'test'), None)
        opening = self.opening(run.request['dataset']) if locked is not None else None
        previous = start
        result = []
        for row in reader:
            if len(result) >= 500000:
                raise ValueError('Příliš mnoho bodů')
            value = {key: row[key] if key in ('order_id', 'side') else float(row[key]) for key in required}
            for key, item in value.items():
                if key not in ('order_id', 'side'):
                    number(item)
            timestamp = value['timestamp_us']
            if timestamp != int(timestamp) or not previous <= timestamp <= end:
                raise ValueError('Čas logu mimo rozsah')
            if locked is not None and not opening and timestamp >= locked:
                raise ValueError('Log obsahuje rezervovaný test')
            if fills and (value['side'] not in ('B', 'A') or value['quantity'] <= 0):
                raise ValueError('Neplatný fill')
            value['timestamp_us'] = int(timestamp)
            previous = timestamp
            result.append(value)
        return result

    def pinned_baselines(self):
        """Team-declared reference run per dataset and split: {dataset: {split: run_id}}.

        The dashboard shows it as the default baseline; a missing file means no default.
        """
        try:
            value = read_json(self.base / 'baselines.json')
            return {dataset: {split: checked_id(run) for split, run in splits.items()}
                    for dataset, splits in value.items() if isinstance(splits, dict)}
        except FileNotFoundError:
            return {}
        except (ValueError, OSError, AttributeError) as error:
            self.errors.append(f'baselines.json nelze načíst: {error}')
            return {}

    def hypotheses(self):
        result = []
        try:
            for directory in entries(self.base / 'hypotheses'):
                try:
                    for path in entries(directory):
                        try:
                            result.append(Hypothesis.model_validate(read_json(path)).model_dump())
                        except (ValueError, OSError):
                            self.errors.append(f'Poškozená hypotéza: {path.name}')
                except (ValueError, OSError):
                    self.errors.append(f'Poškozená hypotéza: {directory.name}')
        except (ValueError, OSError):
            self.errors.append('Hypotézy nelze načíst')
        return sorted(result, key=lambda h: (h['id'], h['revision']))

    def report(self, hypothesis_id):
        return read_bytes(self.base / checked_id(hypothesis_id) / 'README.md').decode()
