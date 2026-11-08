"""Read registered, hashed 1 s market grids (dashboard/build_market.py); never the tape."""
from dataclasses import dataclass, field
import csv
import hashlib
import io
import math
from .sources import read_bytes, read_json, SERIES_LIMIT

DATASET = 'dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08'
ROUND1 = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
ROUND2 = '88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4'
ROUND3 = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'
# The current round's tape; the dashboard lists it first and opens it by default.
CURRENT = ROUND3
# Pinned independently of the manifest: a rebuilt grid must be re-registered here.
ARTIFACTS = {
    DATASET: {'directory': 'research/market_grid_20261107/replacement-tape-20261107',
              'grid': '62de735591cbd66020cf9242d6179ee880939756d3513500e9b8d5381d9a7c54',
              'points': 5749, 'end_us': 5749896406},
    # Round 1 rules: charts on train only. Validation and test are never sampled.
    ROUND1: {'directory': 'research/market_grid_20261107/round-1-public-20261107',
             'grid': 'cbbcd4fc6c0603fbeb33bebdedf9c5ab14e5212c9b65c460af46d43ea71ed80c',
             'points': 7199, 'end_us': 7200000000},
    # Round 2 rules: charts on train only (first 3600 s).
    ROUND2: {'directory': 'research/market_grid_20261107/round-2-public-20261107',
             'grid': '0e8c2b3631b520bb0b018e937843ba79e4a9eb46a6196e821793479a9767921b',
             'points': 3599, 'end_us': 3600000000},
    # Round 3 rules: charts on train only (first 3600 s).
    ROUND3: {'directory': 'research/market_grid_20261107/round-3-public-20261108',
             'grid': 'abd12b4ab173c9dd70825d53da9fc8ef2fa89ec7ef881e24c87e1fa06ca21fb0',
             'points': 3599, 'end_us': 3600000000},
}
FIELDS = ('mid', 'bid', 'ask', 'spread', 'bid_q', 'ask_q', 'bid_visible', 'ask_visible',
          'imbalance', 'trades', 'volume', 'signed_volume', 'ofi')
SIGNED = ('mid', 'bid', 'ask', 'spread', 'imbalance', 'signed_volume', 'ofi')


@dataclass
class Market:
    status: str
    points: list = field(default_factory=list)
    digest: str = ''
    opening: dict | None = None
    end_us: int = 0


def visible_end(sources, dataset):
    locked = next((s['start_us'] for s in dataset['segments'] if s['name'] == 'test'), None)
    return locked if locked is not None and not sources.opening(dataset) else dataset['last_us'] + 1


def load(sources, dataset, artifacts=None):
    spec = (ARTIFACTS if artifacts is None else artifacts).get(dataset['id'])
    if spec is None:
        return Market('Pro dataset není registrovaný tržní grid; spusť python -m dashboard.build_market.')
    try:
        directory = sources.root / spec['directory']
        if not directory.is_relative_to(sources.root) or '..' in directory.parts:
            raise ValueError('Neplatná cesta artefaktu')
        manifest = read_json(directory / 'manifest.json')
        content = read_bytes(directory / 'grid_1s.csv', SERIES_LIMIT)
        digest = hashlib.sha256(content).hexdigest()
        if digest != spec['grid'] or digest != manifest.get('grid_sha256'):
            raise ValueError('Tržní artefakt změněn — nesedí hash')
        if manifest.get('dataset') != dataset['id'] or manifest.get('end_us') != spec['end_us']:
            raise ValueError('Artefakt nepatří k datasetu')
        reader = csv.DictReader(io.StringIO(content.decode()))
        if not set(('t_s', *FIELDS)).issubset(reader.fieldnames or []):
            raise ValueError('Artefakt nemá potřebné sloupce')
        end = min(spec['end_us'], visible_end(sources, dataset))
        points, previous = [], -1
        for row in reader:
            if len(points) >= 100000:
                raise ValueError('Příliš mnoho bodů artefaktu')
            seconds = float(row['t_s'])
            if not math.isfinite(seconds):
                raise ValueError('Neplatný čas artefaktu')
            timestamp = round(seconds * 1_000_000)
            if not dataset['first_us'] <= timestamp <= dataset['last_us'] + 1_000_000 or timestamp <= previous:
                raise ValueError('Neplatné pořadí/rozsah času artefaktu')
            if timestamp >= end:
                raise ValueError('Tržní artefakt obsahuje rezervovaný test — celý nezobrazen')
            point = {'timestamp_us': timestamp}
            # A missing quote is a gap, never a zero.
            for name in FIELDS:
                value = float(row[name]) if row[name] else math.nan
                if math.isinf(value):
                    raise ValueError(f'Nekonečná hodnota: {name}')
                point[name] = value if math.isfinite(value) else None
                if point[name] is not None and ((name not in SIGNED and value < 0)
                                                or (name == 'imbalance' and not -1 <= value <= 1)):
                    raise ValueError(f'Neplatná hodnota: {name}')
            points.append(point)
            previous = timestamp
        if len(points) != spec['points']:
            raise ValueError('Nesouhlasí počet bodů artefaktu')
        return Market('ověřeno', points, digest, sources.opening(dataset), spec['end_us'])
    except (OSError, ValueError, KeyError, TypeError, UnicodeError, RecursionError) as error:
        return Market(str(error))
