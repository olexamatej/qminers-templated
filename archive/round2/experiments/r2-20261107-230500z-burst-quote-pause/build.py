"""Generate four frozen uploads for the registered burst test."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def generate():
    source = (ROOT/'research/ifj_niche_wave_20261107/baseline_181377.py').read_text()
    edits = [
        ('    REC_GAP_US = 50_000\n','    BURST_GUARD = 0\n    BURST_OFFSET_US = 0\n    BURST_WIDTH_US = 20_000\n    REC_GAP_US = 50_000\n'),
        ('        self.inv = 0\n','        self.burst_changed_at = [-10**18, -10**18]\n        self.n_burst_trim = 0\n        self.inv = 0\n'),
        ('        pb1 = self.b1\n','''        if self.BURST_GUARD:
            if self.b1 and b1 != self.b1:
                self.burst_changed_at[0] = now
            if self.a1 and a1 != self.a1:
                self.burst_changed_at[1] = now
        pb1 = self.b1
'''),
        ('        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,\n', '''        if self.BURST_GUARD:
            age = self.now_cb - self.burst_changed_at[0 if sign > 0 else 1]
            if self.BURST_OFFSET_US <= age < self.BURST_OFFSET_US + self.BURST_WIDTH_US:
                reducing_room = max(0, -sign * self.inv - expo - at_target)
                if need > reducing_room:
                    need = reducing_room
                    self.n_burst_trim += 1
                if need < self.MIN_ADD or (at_target and need < self.MIN_TOPUP):
                    return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,
''')]
    for old,new in edits:
        assert source.count(old)==1,old
        source=source.replace(old,new)
    return source


if __name__=='__main__':
    base=(ROOT/'research/ifj_niche_wave_20261107/baseline_181377.py').read_bytes()
    source=generate()
    uploads=HERE/'uploads';uploads.mkdir(exist_ok=True)
    variants={'baseline':base.decode(),'disabled':source,
              'burst20':source.replace('    BURST_GUARD = 0\n','    BURST_GUARD = 1\n'),
              'delayed100':source.replace('    BURST_GUARD = 0\n','    BURST_GUARD = 1\n').replace('    BURST_OFFSET_US = 0\n','    BURST_OFFSET_US = 100_000\n')}
    descriptions={'baseline':'fresh exact181377 reconstruction','disabled':'disabled burst overlay control',
                  'burst20':'no new opening quotes during0–20ms after same-side repricing',
                  'delayed100':'temporal control100–120ms after same-side repricing'}
    manifest=[]
    for name,text in variants.items():
        p=uploads/(name+'.py');p.write_text(text)
        manifest.append({'name':name,'description':descriptions[name],
                         'strategy':str(p.relative_to(ROOT)),
                         'candidate':HERE.name+'-'+name,'params':{},
                         'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    (HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
