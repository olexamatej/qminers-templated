"""Lane1 replay harness; strategy files remain standalone."""
import json
import sys
from pathlib import Path
import simulator.main as cli
original = cli.load_strategy_from_file
loaded = []
def load(*args, **kwargs):
    strategy = original(*args, **kwargs)
    loaded.append(strategy)
    return strategy
cli.load_strategy_from_file = load
cli.main()
log_dir = Path(sys.argv[sys.argv.index('--log-dir') + 1])
(log_dir / 'follow_stats.json').write_text(json.dumps(loaded[0].stats(), indent=2))
