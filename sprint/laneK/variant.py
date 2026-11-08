"""Write a lane K variant: python sprint/laneX/variant.py <out.py> NAME=value ... (edits class attributes of x.py)."""
import re
import sys

src = open('sprint/laneK/k.py').read()
for kv in sys.argv[2:]:
    k, v = kv.split('=', 1)
    src, n = re.subn(rf'^(    {k} = )[^#\n]*?(\s*(#.*)?)$', rf'\g<1>{v}\g<2>', src, count=1, flags=re.M)
    assert n == 1, k
open(sys.argv[1], 'w').write(src)
