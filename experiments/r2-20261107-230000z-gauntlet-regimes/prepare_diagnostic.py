"""Create a research-only observer; does not alter the baseline decision path."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
source=Path('research/ifj_fast_gauntlet_20261107/baseline.py').read_text()
source=source.replace('        self.rec_last = -10**18','        self.rec_last = -10**18\n        self.diag_last = -1')
source=source.replace('        self._vol(now, mid)\n','''        self._vol(now, mid)
        if now // 1_000_000 != self.diag_last:
            self.diag_last = now // 1_000_000
            print('REGIME', now, self.vol, self.rvol, int(self.gated), int(self.elev), dbv, dav, self.inv, flush=True)
''')
(D/'diagnostic.py').write_text(source)
c=json.loads((D/'baseline.json').read_text()); c['candidate']=c['candidate'].replace('-baseline','-observer'); c['strategy']=str(D.relative_to(Path.cwd())/'diagnostic.py')
(D/'observer.json').write_text(json.dumps(c,indent=2)+'\n')
