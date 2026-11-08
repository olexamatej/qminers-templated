"""Disposable, content-addressed artifacts shared by local experiment workers."""

import fcntl
import os
from pathlib import Path
import shutil
import tempfile

from .store import digest, fingerprint, json_bytes, read_json


def cache_root():
    return Path(os.environ.get('QMINERS_CACHE_DIR',
                str(Path(tempfile.gettempdir()) / f'qminers-experiment-cache-{os.getuid()}')))


def _valid(directory, key):
    try:
        receipt = read_json(directory / '_cache.json')
        files = receipt['files']
        return (receipt['key'] == key and bool(files) and all(
            not Path(name).is_absolute() and '..' not in Path(name).parts
            and not (directory / name).is_symlink()
            and digest(directory / name) == expected for name, expected in files.items()))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False


def materialize(namespace, inputs, build, *, fallback):
    """Publish complete artifacts once per key; failed/crashed writers can retry.

    Readers use immutable files. A per-key OS lock releases on process death;
    different keys build independently. Cache hits verify every artifact hash.
    """
    if os.environ.get('QMINERS_CACHE') == '0':
        fallback = Path(fallback)
        fallback.mkdir(parents=True, exist_ok=True)
        build(fallback)
        return fallback, {'status': 'disabled'}
    key = fingerprint(inputs)
    parent = cache_root() / namespace
    parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    directory = parent / key
    with (parent / f'{key}.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if _valid(directory, key):
            return directory, {'status': 'hit', 'key': key}
        # Only this key's writer can own these abandoned staging directories.
        for abandoned in parent.glob(f'.{key}-*'):
            shutil.rmtree(abandoned)
        if directory.exists():
            shutil.rmtree(directory)
        staging = Path(tempfile.mkdtemp(prefix=f'.{key}-', dir=parent))
        try:
            build(staging)
            files = {str(p.relative_to(staging)): digest(p)
                     for p in sorted(staging.rglob('*')) if p.is_file()}
            if not files:
                raise ValueError('Cache builder produced no artifacts')
            (staging / '_cache.json').write_bytes(json_bytes({'key': key, 'files': files}))
            staging.rename(directory)
        finally:
            if staging.exists():
                shutil.rmtree(staging)
    return directory, {'status': 'miss', 'key': key}
