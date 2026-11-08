# Bounded remote adapter handoff

The documented HTTP runner accepts both original baselines but rejects the corrected
strategies with `HB25 feature computation changed; update and verify its training adapter`.
Do not remove FEATS metadata or weaken the existing source checks to bypass this failure.

Deploy these evaluator files from this change using the existing deployment procedure:

- `experiment.py`
- `experiment_tools/evaluation.py`
- `experiment_tools/hb25.py`

They add the separate `hb25-all-trades-ols-v1` recipe; automatic selection recognizes
only the audited C003/C006 ingestion, features and callback AST contracts. The old
`hb25-ols-v1` preparation remains the baseline path. Training cache identity includes
the recipe and changed sources. Native simulator and risk settings do not change.

Before deployment, run the focused ingestion/adapter tests and existing evaluation tests.
Do not restart active jobs. Preserve existing jobs, state directories, secret URL and
train-only setting (`full_tape_enabled=false`). Each upload must snapshot the updated
adapter before evaluation. No strategy is submitted to Arena.

After deployment retry the two corrected uploads, preserving the failed receipts.
Collect original worker request/fit bundles and fold `pnl.csv` files if accessible:
the public HTTP API exports summary metrics and curve hashes, insufficient to compute
paired block t or to fully audit worker provenance. Do not substitute five-fold t for
required paired block t, or fabricate worker records from client receipts.
