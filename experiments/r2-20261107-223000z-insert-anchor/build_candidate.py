"""Generate the anchor variant from the committed information observer."""
from pathlib import Path


def generate(root):
    parent = root.parent / 'r2-20261107-222100z-insert-information'
    source = (parent / 'strategy.py').read_text()
    marker = '    def _info_features(self, now):\n'
    assert source.count(marker) == 1
    source = source.split(marker)[0]
    old = 'info = self._info_features(now)'
    assert source.count(old) == 1
    source = source.replace(old, 'info = self._info_features(now, mid)')
    return source + '''    def _info_features(self, now, mid):
        sums = [0.0] * 4
        for row in self.info_entries:
            side = 0 if row[1] > 0 else 1
            anchor = row[3] - mid - (self.typ_b if side == 0 else self.typ_a)
            if now - row[0] < self.INS_W1:
                sums[side] += anchor
            if now - row[0] < self.INS_W2:
                sums[2 + side] += anchor
        for j, n in enumerate((self.nb1, self.na1, self.nb2, self.na2)):
            if n:
                sums[j] /= n
        self.info_x = sums
        return sums
'''


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    (root / 'strategy.py').write_text(generate(root))
