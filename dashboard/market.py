"""Read registered, hashed research artifacts; no reconstruction or tape access."""
from dataclasses import dataclass, field
import csv
import hashlib
import io
import math
from .sources import read_bytes, read_json, SERIES_LIMIT

DATASET = 'dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08'
ARTIFACTS = {DATASET: {
    'directory': 'research/data_recheck_20261107/results',
    'grid': 'a7acda706635aeaf26fedc63cd125f64ecdeb87476042e9c0d4cb3f0b41a6d2d',
    'summary': '7a2823d7c048d7c120311a7e95c732972e37f334526232e3c0cadfbc4c2dcddc',
    'points': 5750,
}}
FIELDS = ('mid', 'bid', 'ask', 'spread', 'bid_total', 'ask_total', 'bid_visible', 'ask_visible', 'bid_q', 'ask_q', 'imbalance')


@dataclass
class Market:
    status: str
    points: list = field(default_factory=list)
    digest: str = ''
    opening: dict | None = None


def visible_end(sources, dataset):
    locked = next((s['start_us'] for s in dataset['segments'] if s['name'] == 'test'), None)
    return locked if locked is not None and not sources.opening(dataset) else dataset['last_us'] + 1


def load(sources, dataset, artifacts=None):
    spec = (ARTIFACTS if artifacts is None else artifacts).get(dataset['id'])
    if spec is None:
        return Market('Pro dataset není registrovaný tržní artefakt; předpočet je samostatný offline krok.')
    try:
        directory = sources.root / spec['directory']
        if not directory.is_relative_to(sources.root) or '..' in directory.parts:
            raise ValueError('Neplatná cesta artefaktu')
        manifest = read_json(directory / 'manifest.json')
        contents = {}
        for name, key in (('grid_1s.csv', 'grid'), ('summary.json', 'summary')):
            content = read_bytes(directory / name, SERIES_LIMIT if key == 'grid' else 2 * 1024 * 1024)
            digest = hashlib.sha256(content).hexdigest()
            if digest != spec[key] or digest != manifest['output_hashes'][name]:
                raise ValueError('Tržní artefakt změněn — nesedí hash')
            contents[name] = content
        import json
        summary = json.loads(contents['summary.json'])
        metadata = summary['metadata']
        for name, expected in (('uncompressed_sha256', dataset['id']), ('rows', dataset['rows']),
                               ('first_us', dataset['first_us']), ('last_us', dataset['last_us'])):
            if metadata[name] != expected:
                raise ValueError(f'Artefakt nepatří k datasetu: {name}')
        reader = csv.DictReader(io.StringIO(contents['grid_1s.csv'].decode()))
        if not set(('t_s', *FIELDS)).issubset(reader.fieldnames or []):
            raise ValueError('Artefakt nemá potřebné quote/depth sloupce')
        points = []
        previous = -1
        end = visible_end(sources, dataset)
        for row in reader:
            if len(points) >= 100000:
                raise ValueError('Příliš mnoho bodů artefaktu')
            seconds = float(row['t_s'])
            if not math.isfinite(seconds):
                raise ValueError('Neplatný čas artefaktu')
            timestamp = round(seconds * 1_000_000)
            if not dataset['first_us'] <= timestamp <= dataset['last_us'] or timestamp <= previous:
                raise ValueError('Neplatné pořadí/rozsah času artefaktu')
            if timestamp >= end:
                raise ValueError('Tržní artefakt obsahuje rezervovaný test — celý nezobrazen')
            point = {'timestamp_us': timestamp}
            # Optional features may legitimately contain nan. Required series validate
            # independently; a missing quote is a gap, never a zero.
            for name in FIELDS:
                value = float(row[name]) if row[name] else math.nan
                if math.isinf(value):
                    raise ValueError(f'Nekonečná hodnota: {name}')
                point[name] = value if math.isfinite(value) else None
                if point[name] is not None and ((name.startswith(('bid_', 'ask_')) and value < 0)
                        or (name == 'imbalance' and not -1 <= value <= 1)):
                    raise ValueError(f'Neplatná hodnota: {name}')
            points.append(point)
            previous = timestamp
        if len(points) != spec['points']:
            raise ValueError('Nesouhlasí počet bodů artefaktu')
        return Market('ověřeno', points, spec['grid'], sources.opening(dataset))
    except (OSError, ValueError, KeyError, TypeError, UnicodeError, RecursionError) as error:
        return Market(str(error))
