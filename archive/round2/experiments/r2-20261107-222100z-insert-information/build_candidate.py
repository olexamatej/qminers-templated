"""Generate a standalone source while preserving the frozen baseline blocks."""
import argparse
from pathlib import Path


def generate(root):
    source = (root / 'baseline.py').read_text()
    replacements = [
        ('    # ---- research only\n', '    INFO_MODE = 0\n    INFO_COEF = ()\n    # ---- research only\n'),
        ('        self.inv = 0\n', '''        self.info_entries = []
        self.info_seen = set()
        self.info_anchors = (None, None)
        self.info_visible = {}
        self.info_origin = {}
        self.info_x = [0.0] * 12
        self.info_journal = []
        self.inv = 0
'''),
        ('        now = snapshot.timestamp_us\n', '        now = snapshot.timestamp_us\n        if self.INFO_MODE:\n            self._info_snapshot(snapshot, trades)\n'),
        ('                self._ins(now, s, r, kd)\n', '                self._ins(now, s, r, kd)\n                if self.INFO_MODE:\n                    self._info_insert(now, s, r, oid)\n'),
        ('        pc = self.PRED_CLIP\n', '''        if self.INFO_MODE:
            info = self._info_features(now)
            if self.INFO_COEF:
                for c, xi in zip(self.INFO_COEF, tuple(x) + tuple(info) + (1.0,)):
                    p += c * xi
        pc = self.PRED_CLIP
'''),
    ]
    for old, new in replacements:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    return source + '\n' + (root / 'info_methods.txt').read_text()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default='strategy.py')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    (root / args.output).write_text(generate(root))
