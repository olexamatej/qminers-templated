"""Apply the lane P flag patch (calm fade, hazard gates; all off by default) to a C006-derived strategy file.

python3 research/r3_preevent_20261108/runner/make_p.py <src.py> <out.py> [NAME=VALUE ...]
"""
import re
import sys

src = open(sys.argv[1]).read()
P = open('research/r3_preevent_20261108/runner/p_base.py').read()


def block(start, end):
    """Text of p_base.py between two anchors (start included, end excluded)."""
    i = P.index(start); j = P.index(end, i)
    return P[i:j]


def rep(old, new):
    global src
    assert src.count(old) == 1, old[:60]
    src = src.replace(old, new)


flags = block('    # ---- lane P (pre-jump analysis); 0 = off ----', '\n    def __init__')
rep('    VT_PRED2 = False          # volatile state: take on the second forecast (COEF2/INTERCEPT2) instead of pred\n',
    '    VT_PRED2 = False          # volatile state: take on the second forecast (COEF2/INTERCEPT2) instead of pred\n' + flags.rstrip('\n') + '\n')
rep('        super().__init__()\n',
    '        super().__init__()\n        self.p_until = -1\n        self.p_mid = 0.0\n        self.p_hq = []\n        self.p_hi = 0\n')
rep('        if self.R3_ENABLED:\n            pred += self.r3_signal\n',
    '        if self.R3_ENABLED:\n            pred += self.r3_signal\n'
    '        if self.P_GATE_SPREAD or self.P_GATE_JUMP or self.P_GATE_DEPTH:\n            self._p_gate(now, snapshot, b1, a1)\n'
    '        if self.P_MF_K:\n            pred -= self._p_fade(now, b1, a1)\n')
rep('            if self.RS_SPREAD and spread >= self.RS_SPREAD:',
    '            if now < self.p_until:\n                gated = True\n            if self.RS_SPREAD and spread >= self.RS_SPREAD:')
methods = block('    def _p_gate(self', '    def _vol(self, now, mid):')
rep('    def _vol(self, now, mid):', methods + '    def _vol(self, now, mid):')
src = '# + lane P flags (research/r3_preevent_20261108/runner/README.cs.md)\n' + src
for kv in sys.argv[3:]:
    k, v = kv.split('=', 1)
    pat = re.compile(rf'^(    {k} = )([^\s#]+)', re.M)
    assert len(pat.findall(src)) == 1, k
    src = pat.sub(lambda m: m.group(1) + v, src)
open(sys.argv[2], 'w').write(src)
