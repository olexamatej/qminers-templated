"""Check latch release, interrupted calm intervals, and disabled parity."""
import ast
import math
import unittest
from pathlib import Path

source = ast.parse(Path(__file__).with_name('strategy.py').read_text())
cls = next(n for n in source.body if isinstance(n, ast.ClassDef))
method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == '_vol')
namespace = {'sqrt': math.sqrt}
exec(compile(ast.Module(body=[method], type_ignores=[]), '<vol method>', 'exec'), namespace)

class State:
    _vol = namespace['_vol']
    VG_WIN_US = 1000000
    VG_TH = 1.5
    VG_JUMP = 0
    VG_HOLD_US = 0
    RECOVERY = True
    REOPEN_RATIO = .5
    CALM_US = 1000000
    def __init__(self):
        self.vg_q = []
        self.vg_mid = 100
        self.vg_sum = 0
        self.vg_i = 0
        self.recovery_latched = False
        self.calm_since = None

class RecoveryTest(unittest.TestCase):
    def test_release_requires_continuous_calm(self):
        s = State()
        s._vol(0, 102)
        self.assertTrue(s.vg_trig)
        s._vol(1000000, 102)
        self.assertTrue(s.vg_trig)
        s._vol(1500000, 103)
        self.assertIsNone(s.calm_since)
        s._vol(2500000, 103)
        s._vol(3499999, 103)
        self.assertTrue(s.vg_trig)
        s._vol(3500000, 103)
        self.assertFalse(s.vg_trig)

    def test_disabled_releases_immediately(self):
        s = State()
        s.RECOVERY = False
        s._vol(0, 102)
        self.assertTrue(s.vg_trig)
        s._vol(1000000, 102)
        self.assertFalse(s.vg_trig)

if __name__ == '__main__':
    unittest.main()
