"""Fit the HB25 OLS forecast on all of Round 2 train [67, 3600000000) us with the repository adapter.

usage: fit_train.py <data.csv> <cache_dir> <out_dir>
The validation interval is declared as [3600000000, 6000000000) so the adapter verifies that no training
example's information interval reaches past the train boundary.
"""
import sys
from pathlib import Path

from experiment_tools import hb25
from experiment_tools.time_splits import Fold

data, cache, out = map(Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)
hb25.prepare(data, cache, 3_600_000_000)
fold = Fold('expanding', 0, ((67, 3_600_000_000),), (3_600_000_000, 6_000_000_000))
res = hb25.fit(fold, cache, out)
print(res['intercept'], res['training_rows'], res['first_training_us'], res['last_training_us'])
