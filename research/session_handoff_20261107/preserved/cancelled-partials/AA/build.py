"""Build aapol.py = hb8.py + track AA flags (all off = HB8 exactly)."""
import hashlib
src = open('/home/dev/projects/personal/qm-mmpush/experiments/r1-20261107-144000z-push-1m/candidates/hb8.py').read()
assert hashlib.sha256(src.encode()).hexdigest().startswith('e1cfb6f5'), 'hb8 hash'
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (old, src.count(old))
    src = src.replace(old, new)
rep("    FAIR_KF = 0.0             # fair += FAIR_KF * fast\n",
    "    FAIR_KF = 0.0             # fair += FAIR_KF * fast\n"
    "    THIN_Q = 0                # AA: own-touch market queue below this (lots) -> quote one tick back (0 = off)\n"
    "    THIN_Z = 0.1              # ... only while side*pred < THIN_Z\n"
    "    THIN_NEW = 1              # ... only when our best order on that side is not already at the touch\n"
    "    THIN_RED = 0              # ... only on the inventory-reducing side\n"
    "    THIN_S = 0                # ... 1: step back only the excess beyond flat (split) instead of the whole quote\n")
rep("""        if self.PULL_TH:
            if pred < -self.PULL_TH:""",
"""        if self.THIN_Q and spread == 1:
            tq = self.THIN_Q
            if buy == b1 and bq < tq and pred < self.THIN_Z and (not self.THIN_RED or self.inv < 0) \\
                    and (not self.THIN_NEW or self._best(1) != b1):
                buy = b1 - 1
            if sell == a1 and aq < tq and -pred < self.THIN_Z and (not self.THIN_RED or self.inv > 0) \\
                    and (not self.THIN_NEW or self._best(-1) != a1):
                sell = a1 + 1
        if self.PULL_TH:
            if pred < -self.PULL_TH:""")
open('/tmp/push1m/AA/aapol.py', 'w').write(src)
print('ok', hashlib.sha256(src.encode()).hexdigest()[:8])
