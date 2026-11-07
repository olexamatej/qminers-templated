"""Immutable records. Unique files are published atomically without replacement."""

import ast
import csv
from datetime import datetime, timezone
import gzip
import hashlib
from importlib.machinery import EXTENSION_SUFFIXES
import json
import math
import os
from pathlib import Path
import re
import shutil
import tempfile
import uuid

from .models import Candidate, CandidateSpec, Dataset, Hypothesis, Segment


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def new_id():
    return datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ-') + uuid.uuid4().hex[:12]


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def fingerprint(value):
    return hashlib.sha256(json_bytes(value)).hexdigest()


def publish(path, content):
    """A hard link publishes only a fully written file; EEXIST never replaces it."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.publish-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
        directory_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        Path(temporary).unlink(missing_ok=True)


def read_json(path):
    value = json.loads(Path(path).read_text())
    if not isinstance(value, dict):
        raise ValueError(f'Expected JSON object: {path}')
    return value


def checked_id(value):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,100}', value):
        raise ValueError('Invalid record ID')
    return value


def relative_file(root, name):
    path = Path(name)
    if path.is_absolute() or '..' in path.parts or not path.parts:
        raise ValueError('Input files must be relative to the repository')
    target = root / path
    if target.is_symlink() or not target.resolve().is_relative_to(root.resolve()):
        raise ValueError('Input file escapes the repository')
    if not target.is_file():
        raise ValueError(f'Missing input file: {name}')
    return target


def source_files(root, spec):
    paths = [root / 'experiment.py', *sorted((root / 'experiment_tools').glob('*.py')),
             *sorted(p for p in (root / 'simulator').glob('*.py') if p.name != '_native_manifest.py')]
    if (root / 'build_native.py').is_file() and os.environ.get('QMINERS_PYTHON') != '1':
        paths += [root / 'build_native.py']
        paths += sorted(p for p in (root / 'simulator').iterdir() if p.suffix in ('.pxd', '.pxi', '.pyx'))
    paths += [root / name for name in ('pyproject.toml', 'uv.lock') if (root / name).is_file()]
    paths += [relative_file(root, spec.strategy), *(relative_file(root, p) for p in spec.artifacts)]
    manifest = root / 'simulator/_native_manifest.py'
    if manifest.is_file() and not (root / 'build_native.py').is_file() and os.environ.get('QMINERS_PYTHON') != '1':
        tree = ast.parse(manifest.read_text())
        sources = next(ast.literal_eval(node.value) for node in tree.body
                       if isinstance(node, ast.Assign)
                       and any(isinstance(target, ast.Name) and target.id == 'SOURCES'
                               for target in node.targets))
        if all(digest(relative_file(root, name)) == expected for name, expected in sources.items()):
            binaries = []
            for module in ('_models_native', '_engine_native', '_strategy_native', '_trend_native'):
                binary = next((root / 'simulator' / (module + suffix) for suffix in EXTENSION_SUFFIXES
                               if (root / 'simulator' / (module + suffix)).is_file()), None)
                if binary is None:
                    raise ValueError(f'Native manifest lacks compiled module {module}; rebuild native')
                binaries.append(binary)
            paths += [relative_file(root, name) for name in sources]
            paths += [manifest, *binaries]
    return {str(p.relative_to(root)): digest(p) for p in paths}


class Store:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.base = self.root / 'experiments'

    def dataset(self, dataset_id):
        return Dataset.model_validate(read_json(self.base / 'datasets' / f'{checked_id(dataset_id)}.json'))

    def candidate(self, candidate_id):
        return Candidate.model_validate(read_json(self.base / 'configs' / f'{checked_id(candidate_id)}.json'))

    def hypothesis(self, reference):
        name, sep, revision = reference.rpartition('-r')
        if not sep or not revision.isdigit() or int(revision) < 1:
            raise ValueError('Hypothesis reference must look like H001-r1')
        return Hypothesis.model_validate(read_json(
            self.base / 'hypotheses' / checked_id(name) / f'r{int(revision)}.json'))

    def run_dir(self, run_id):
        return self.base / 'runs' / checked_id(run_id)

    def request(self, run_id):
        return read_json(self.run_dir(run_id) / 'request.json')

    def completed(self, run_id):
        outcome = read_json(self.run_dir(run_id) / 'outcome.json')
        if outcome['status'] != 'completed':
            raise ValueError('The parent run must have completed successfully')
        return self.request(run_id)

    def register_dataset(self, path, *, name, provenance, segments):
        path = Path(path).resolve()
        original_hash = digest(path)
        cache = self.root / 'data' / 'snapshots'
        cache.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix='.dataset-', dir=cache)
        try:
            opener = gzip.open if path.suffix == '.gz' else open
            with os.fdopen(fd, 'wb') as dst, opener(path, 'rb') as src:
                shutil.copyfileobj(src, dst)
            if digest(path) != original_hash:
                raise ValueError('Dataset changed during registration')
            canonical_hash = digest(temporary)
            rows = 0
            first = previous = None
            with open(temporary, newline='') as stream:
                reader = csv.DictReader(stream)
                required = {'Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'}
                if not required.issubset(reader.fieldnames or []):
                    raise ValueError('Unexpected tape schema')
                for row in reader:
                    seconds = float(row['Time'])
                    if not math.isfinite(seconds) or seconds < 0:
                        raise ValueError('Time must be finite and nonnegative')
                    timestamp = int(round(seconds * 1_000_000))
                    if previous is not None and timestamp < previous:
                        raise ValueError('Tape timestamps decrease; do not sort the tape')
                    first = timestamp if first is None else first
                    previous = timestamp
                    rows += 1
            record = Dataset(id=canonical_hash, name=name, provenance=provenance,
                             original_path=str(path), original_sha256=original_hash,
                             rows=rows, first_us=first, last_us=previous,
                             segments=[Segment.model_validate(s) for s in segments])
            cached = cache / f'{canonical_hash}.csv'
            try:
                os.link(temporary, cached)
            except FileExistsError:
                if digest(cached) != canonical_hash:
                    raise ValueError('Existing dataset snapshot is corrupt')
            publish(self.base / 'datasets' / f'{canonical_hash}.json', json_bytes(record.model_dump()))
            return record
        finally:
            Path(temporary).unlink(missing_ok=True)

    def add_hypothesis(self, value):
        hypothesis = Hypothesis.model_validate(value)
        if hypothesis.parent:
            self.hypothesis(hypothesis.parent)
        for run_id in hypothesis.based_on_runs:
            self.request(run_id)
        publish(self.base / 'hypotheses' / hypothesis.id / f'r{hypothesis.revision}.json',
                json_bytes(hypothesis.model_dump()))
        return hypothesis

    def restore_dataset(self, dataset_id, path):
        """Restore a clone's ignored cache without registering another partition."""
        dataset = self.dataset(dataset_id)
        cache = self.root / 'data' / 'snapshots'
        cache.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix='.dataset-', dir=cache)
        try:
            path = Path(path)
            opener = gzip.open if path.suffix == '.gz' else open
            with os.fdopen(fd, 'wb') as dst, opener(path, 'rb') as src:
                shutil.copyfileobj(src, dst)
            if digest(temporary) != dataset.id:
                raise ValueError('Supplied tape does not match the registered dataset')
            cached = cache / f'{dataset.id}.csv'
            try:
                os.link(temporary, cached)
            except FileExistsError:
                if digest(cached) != dataset.id:
                    raise ValueError('Existing dataset snapshot is corrupt')
            return dataset
        finally:
            Path(temporary).unlink(missing_ok=True)

    def add_candidate(self, value):
        spec = CandidateSpec.model_validate(value)
        self.hypothesis(spec.hypothesis_revision)
        self.dataset(spec.dataset)
        candidate = Candidate(**spec.model_dump(), source_sha256=source_files(self.root, spec))
        publish(self.base / 'configs' / f'{candidate.candidate}.json', json_bytes(candidate.model_dump()))
        return candidate

    def add_note(self, run_id, *, text, conclusion, attribution):
        self.request(run_id)
        if not text.strip() or conclusion not in ('supported', 'refuted', 'inconclusive', 'comment'):
            raise ValueError('A note needs text and a valid conclusion')
        note = {'run': run_id, 'created_utc': utc_now(), 'text': text, 'conclusion': conclusion,
                'attribution': attribution.model_dump()}
        publish(self.run_dir(run_id) / 'notes' / f'{new_id()}.json', json_bytes(note))
        return note

    def list_runs(self):
        records = []
        for directory in sorted((self.base / 'runs').glob('*')):
            if not directory.is_dir():
                continue
            row = {'run': directory.name}
            try:
                request = read_json(directory / 'request.json')
                candidate = request['candidate']
                row.update(candidate=candidate['candidate'], hypothesis=candidate['hypothesis_revision'],
                           dataset=candidate['dataset'], split=request['segment']['name'],
                           parent=request['parent'], attribution=request.get('attribution'),
                           status='unfinished')
                row['protocol'] = request.get('evaluation', {}).get('protocol', 'legacy-single-window-v1')
                outcome_path = directory / 'outcome.json'
                if outcome_path.exists():
                    outcome = read_json(outcome_path)
                    row.update(status=outcome['status'], metrics=outcome.get('metrics'), error=outcome.get('error'))
                row['notes'] = [read_json(p) for p in sorted((directory / 'notes').glob('*.json'))]
            except (ValueError, KeyError, OSError) as error:
                row.update(status='corrupt_or_incomplete', error=str(error))
            records.append(row)
        return records

    def history(self, hypothesis_id):
        revisions = [read_json(p) for p in sorted(
            (self.base / 'hypotheses' / checked_id(hypothesis_id)).glob('r*.json'))]
        revisions.sort(key=lambda r: r['revision'])
        references = {f"{r['id']}-r{r['revision']}" for r in revisions}
        candidates = [read_json(p) for p in sorted((self.base / 'configs').glob('*.json'))]
        candidates = [c for c in candidates if c['hypothesis_revision'] in references]
        return {'revisions': revisions, 'candidates': candidates,
                'runs': [r for r in self.list_runs() if r.get('hypothesis') in references]}
