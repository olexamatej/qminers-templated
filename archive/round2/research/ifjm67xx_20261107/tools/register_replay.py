"""Register a fresh candidate after evaluator changes; never mutate archived bundles."""
import argparse
from pathlib import Path
from datetime import datetime,timezone
from experiment_tools.store import Store
import json
R=Path(__file__).resolve().parents[3]
p=argparse.ArgumentParser();p.add_argument('track',choices=['6701','6702','6703']);a=p.parse_args()
c=R/'research/ifjm67xx_20261107';selected=json.loads((c/'selection.json').read_text())['selected'][a.track]
identifier='IFJm'+a.track+'-replay-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
Store(R).add_candidate({'candidate':identifier,'hypothesis_revision':selected['hypothesis']+'-r1','dataset':'88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4','strategy':selected['final_source'],'params':{},'seed':0,'artifacts':[]})
print('experiments/configs/'+identifier+'.json')
