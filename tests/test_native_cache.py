import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

try:
    import build_native
except ImportError:  # Cython/setuptools are in the optional native extra.
    build_native = None


@unittest.skipIf(build_native is None, 'native build extra not installed')
class NativeCacheTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.built = self.root / 'built'
        self.built.mkdir()
        self.binaries = {}
        for module in build_native.MODULES:
            path = self.built / f'{module}.so'
            path.write_bytes(module.encode())
            self.binaries[module] = path

    def tearDown(self):
        self.directory.cleanup()

    def test_round_trip_verifies_and_rejects_corruption(self):
        build_native.store_binaries(self.root, 'k', {'sources': {}}, self.binaries)
        cached = build_native.cached_binaries(self.root / 'k')
        self.assertEqual({m: p.read_bytes() for m, p in cached.items()},
                         {m: m.encode() for m in build_native.MODULES})
        (self.root / 'k' / '_engine_native.so').write_bytes(b'truncated')
        self.assertIsNone(build_native.cached_binaries(self.root / 'k'))
        self.assertIsNone(build_native.cached_binaries(self.root / 'missing'))

    def test_prunes_least_recently_used_entries(self):
        keys = [f'{index:064x}' for index in range(build_native.CACHE_KEEP + 2)]
        for index, key in enumerate(keys):
            build_native.store_binaries(self.root, key, {}, self.binaries)
            past = time.time() - 1000 + index
            os.utime(self.root / key / 'meta.json', (past, past))
        entries = {p.name for p in self.root.iterdir() if p.name in keys}
        self.assertEqual(entries, set(keys[2:]))
        self.assertTrue(self.built.is_dir())  # unrelated directories are never pruned

    def test_environment_selects_or_disables_cache(self):
        with mock.patch.dict(os.environ, {'QMINERS_NATIVE_CACHE': 'off'}):
            self.assertIsNone(build_native.cache_root())
        with mock.patch.dict(os.environ, {'QMINERS_NATIVE_CACHE': str(self.root)}):
            self.assertEqual(build_native.cache_root(), self.root)


if __name__ == '__main__':
    unittest.main()
