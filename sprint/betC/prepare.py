from pathlib import Path
import hashlib, json
D=Path('sprint/betC')
src=Path('sprint/lane2/both-w0.5-f1.py').read_text()
(D/'C003_snapshot.py').write_text(src)
engine=Path('/home/dev/.t3/worktrees/qminers-templated/r3-data-analysis/research/r3_data_analysis_20261108/scripts/engine.py')
(D/'reconstruct.py').write_text(engine.read_text())
base=src.replace('from math import', 'import atexit\nfrom array import array\nimport numpy as np\n\nfrom math import',1)
base=base.replace('        self.fv_maxid = -1','        self._diag_t = array("q")\n        self._diag_p = array("d")\n        self._diag_mid = array("d")\n        atexit.register(self._diag_dump)\n        self.fv_maxid = -1',1)
base=base.replace('        return p, qi','        self._diag_t.append(now)\n        self._diag_p.append(p)\n        self._diag_mid.append(mid)\n        return p, qi',1)
base=base.replace('    def _fv_insert(', '    def _diag_dump(self):\n        np.savez_compressed("'+str((D/'baseline_predictions.npz').resolve())+'", t=np.asarray(self._diag_t), p=np.asarray(self._diag_p), mid=np.asarray(self._diag_mid))\n\n    def _fv_insert(',1)
(D/'baseline_instrumented.py').write_text(base)
meta={'attribution':'Dominik Huml · gpt-6.1-sol · high','purpose':'ORACLE_DIAGNOSTIC; never submit; explicitly authorized continuous train diagnostic','baseline_sha256':hashlib.sha256(src.encode()).hexdigest(),'train_sha256':hashlib.sha256(Path('data/round3_train.csv').read_bytes()).hexdigest(),'hypothesis':'If variance-matched perfect 1 s direction delivers only about +20%, execution is limiting; multiples indicate forecast bottleneck. Compare pure oracle, 50/50 blend and volatile-only; test size sensitivity if time permits.','verification':'Native engine assert; reproduce C003 baseline exactly; reconstruct FIFO BBO with no own orders; verify horizon lookup and scale; real native replays for outcomes. No validation/test access.'}
(D/'plan.json').write_text(json.dumps(meta,indent=2))
print(json.dumps(meta,indent=2))
