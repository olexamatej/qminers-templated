"""Generate a bounded, standalone economic ablation from the frozen incumbent."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
BASE_HASH = '1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c'
METHOD = '''    def _thin_book(self, snapshot, now, b1, a1, buy, sell, lb, ls):
        if self.TG_RANDOM_SEED:
            bucket = now // 20000
            hb = ((bucket + self.TG_RANDOM_SEED) * 1103515245 + 12345) % 1000000
            ha = ((bucket + self.TG_RANDOM_SEED + 73471) * 1664525 + 1013904223) % 1000000
            thin_bid = hb < self.TG_PPM_BID
            thin_ask = ha < self.TG_PPM_ASK
        else:
            b5 = a5 = 0
            for o in snapshot.bids:
                if o.owner == 'market' and b1 - o.price < 5:
                    b5 += o.quantity
            for o in snapshot.asks:
                if o.owner == 'market' and o.price - a1 < 5:
                    a5 += o.quantity
            thin_bid = b5 <= self.TG_D5
            thin_ask = a5 <= self.TG_D5
        if self.TG_MODE == 1:
            if thin_bid:
                buy = 0
            if thin_ask:
                sell = 0
        elif self.TG_MODE == 2:
            if thin_bid and buy:
                buy = min(buy, b1 - 1)
            if thin_ask and sell:
                sell = max(sell, a1 + 1)
        elif self.TG_MODE == 3:
            if thin_bid:
                lb = min(lb, 0)
            if thin_ask:
                ls = min(ls, 0)
        return buy, sell, lb, ls

'''


def extended(source):
    marker = 'class HybridTakeReplace(BaseStrategy):\n'
    assert source.count(marker) == 1
    source = source.replace(marker, marker + '''    TG_MODE = 0
    TG_D5 = 0
    TG_RANDOM_SEED = 0
    TG_PPM_BID = 0
    TG_PPM_ASK = 0
''')
    marker = '        self.lim = (lb, ls)\n'
    assert source.count(marker) == 1
    source = source.replace(marker, '''        if self.TG_MODE:
            buy, sell, lb, ls = self._thin_book(snapshot, now, b1, a1, buy, sell, lb, ls)
''' + marker)
    marker = '    def _vol(self, now, mid):\n'
    assert source.count(marker) == 1
    return source.replace(marker, METHOD + marker)


def variant(source, parameters):
    for key, value in parameters.items():
        source, n = re.subn(rf'^    {key} = .*$', f'    {key} = {value!r}', source, flags=re.M)
        assert n == 1
    return source


def main():
    source = (ROOT.parents[1] / 'strategies/hybrid_mm_hb5_r2vol.py').read_text()
    assert hashlib.sha256(source.encode()).hexdigest() == BASE_HASH
    modified = extended(source)
    (ROOT / 'strategy.py').write_text(modified)
    configs = [('baseline', {}, source), ('disabled_parity', {}, modified)]
    for mode in (1, 2, 3):
        for depth in (50, 100, 250):
            configs.append((f'm{mode}_d{depth}', {'TG_MODE':mode, 'TG_D5':depth}, modified))
    uploads = ROOT / 'uploads'
    uploads.mkdir(exist_ok=True)
    manifest = []
    for name, params, base in configs:
        src = variant(base, params)
        target = uploads / f'{name}.py'
        target.write_text(src)
        manifest.append(dict(name=name, params=params, source=f'uploads/{name}.py',
                             sha256=hashlib.sha256(src.encode()).hexdigest()))
    (ROOT / 'configs.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(f'prepared {len(manifest)} standalone sources')


if __name__ == '__main__':
    main()
