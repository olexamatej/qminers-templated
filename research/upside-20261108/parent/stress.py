import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path('/tmp/qminers-clean-round4')
sys.path.insert(0, str(ROOT))
from simulator import main as cli

source, output, delay = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
output.mkdir(parents=True, exist_ok=False)
data = ROOT / 'data/round4_public.csv'
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = {'source': digest(source), 'data': digest(data)}
cli.ORDER_ACCEPT_DELAY_MS = delay
started = time.time()
cli.main(['--strategy', str(source), '--backtest', str(data), '--log-dir', str(output), '--no-logs'])
assert before == {'source': digest(source), 'data': digest(data)}
(output / 'stress-receipt.json').write_text(json.dumps({
    'hashes': before, 'latency_ms': delay, 'wall_seconds': time.time() - started,
    'model': 'gpt-6-astra', 'reasoning_effort': 'high',
    'scope': 'entire Round4 public TRAIN, one continuous account; execution stress only',
    'engine': 'simulator.simulator.ExchangeSimulator',
}, indent=2))
