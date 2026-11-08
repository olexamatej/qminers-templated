#!/usr/bin/env bash
# usage: sprint/laneX/wf.sh <CID e.g. C002> <strategy.py> <model_available_us>
set -e
E=r3-20261108-005800z-r2regime-transfer; D=experiments/$E
cp "$2" $D/strategy_$1.py
python3 -I -c "import json,sys;c=json.load(open('$D/candidate.json'));c['candidate']='$E-$1';c['strategy']='$D/strategy_$1.py';json.dump(c,open('$D/candidate_$1.json','w'),indent=2)"
uv run python experiment.py candidate --file $D/candidate_$1.json >/dev/null
uv run python experiment.py run --config experiments/configs/$E-$1.json --fit fixed --folds 5 --initial-train-fraction 0.375 --training-method expanding --model-available-us $3 --member Padias --model claude-opus-5-5 --effort high > sprint/laneX/wf_$1.json 2>&1
.venv/bin/python -I -c "
import json,re;t=open('sprint/laneX/wf_$1.json').read();j=json.loads(t[t.index('{'):])
o=j['outcome'];print('$1',j['run'],o.get('status'),[f.get('pnl') for f in o.get('folds',[])] if 'folds' in o else '', )" || tail -5 sprint/laneX/wf_$1.json
