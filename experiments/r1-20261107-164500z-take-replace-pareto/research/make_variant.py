"""Write a submittable copy of G (strategy.py) with only take defaults changed.

usage: python make_variant.py OUT.py TAKE_TH=0.95 TAKE_MAX=200 TAKE_TH_INC=9.0 TAKE_COOLDOWN_US=500_000
Only the four class-constant lines (and one docstring line) may change; the script asserts that.
"""
import difflib
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / 'experiments/r1-20261107-151500z-take-replace/strategy.py'
ALLOWED = ('TAKE_TH', 'TAKE_MAX', 'TAKE_TH_INC', 'TAKE_COOLDOWN_US')


def main() -> None:
    out = Path(sys.argv[1])
    sets = dict(a.split('=', 1) for a in sys.argv[2:])
    assert set(sets) <= set(ALLOWED), sets
    src = SRC.read_text()
    assert hashlib.sha256(src.encode()).hexdigest().startswith('789af557'), 'unexpected G source'
    lines = src.splitlines(keepends=True)
    for k, v in sets.items():
        pat = re.compile(rf'^    {k} = [^#\n]*?(\s*#.*)?$')
        hits = [i for i, l in enumerate(lines) if pat.match(l.rstrip('\n'))]
        assert len(hits) == 1, (k, hits)
        i = hits[0]
        m = pat.match(lines[i].rstrip('\n'))
        lines[i] = f'    {k} = {v}{m.group(1) or ""}\n'
    desc = ', '.join(f'{k} {v}' for k, v in sets.items())
    lines[0] = lines[0].rstrip('\n') + f'\nPareto variant of G (r1-20261107-164500z-take-replace-pareto): {desc}.\n'
    text = ''.join(lines)
    out.write_text(text)
    diff = [l for l in difflib.unified_diff(src.splitlines(), text.splitlines(), lineterm='', n=0)
            if l[:1] in '+-' and not l.startswith(('+++', '---'))]
    for l in diff:
        ok = l.startswith('+Pareto variant of G') or any(re.match(rf'^[+-]    {k} = ', l) for k in ALLOWED)
        assert ok, l
    print('\n'.join(diff))
    print('sha256', hashlib.sha256(text.encode()).hexdigest())


if __name__ == '__main__':
    main()
