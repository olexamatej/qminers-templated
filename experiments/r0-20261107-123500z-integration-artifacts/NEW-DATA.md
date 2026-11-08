# New-data handoff: plans09–12

Run from the repository root with Python3.13 (`uv sync`). Nothing below submits a strategy. Existing Round1 splits remain locked; do not replace them with the generic40/60/80 plan. `prepare` refuses a CSV hash already present in `experiments/datasets/`. For an existing dataset use its immutable registered partition through `experiment.py` and a matching export plan, reviewed before fitting. The test segment stays closed.

## Prepare and register before fitting

Keep the supplied archive, decompress to a plain CSV, and disclose origin/round/prior economic access. A newly delivered file is not automatically unseen. This tooling uses the original row order and microsecond timestamps; plain CSV is required by the engine. The optional archive is verified against the canonical CSV content.

```bash
uv sync
mkdir -p research/new-tape
uv run python -m finalization_tools.learn prepare /absolute/path/new.csv research/new-tape/plan.json \
  --origin 'USER: actual provider and date' --round 'USER: actual round' \
  --access 'USER: who inspected which periods and used them for which choices' \
  --archive /absolute/path/new.csv.gz
```

Omit `--archive` only if no archive was supplied. The plan records CSV/archive SHA256, units, endpoints and chronological train0–40%, validation1 40–60%, validation2 60–80%, reserved final80–100%. Before running, review and commit the plan and register the actual dataset/round/hypotheses on your safe local main using the experiment skill and `experiment.py` workflow. Do not use these default cuts if an existing locked protocol applies. Trial budget: one fixed-alpha1 fit per feature family; no search. Record any deviation as a new hypothesis before seeing results. Keep final closed until a shortlist of exact bytes is frozen.

## L1 and top3 fit, inference, and prediction checks

```bash
L1=experiments/r0-20261107-123500z-linear-l1-alpha
uv run python -m finalization_tools.learn export research/new-tape/plan.json train research/new-tape/l1-train.csv --levels 1
uv run python -m finalization_tools.learn fit research/new-tape/l1-train.csv research/new-tape/l1-model.json
uv run python -m finalization_tools.learn runtime research/new-tape/l1-model.json "$L1/template.py" research/new-tape/l1.py
uv run python -m finalization_tools.learn runtime research/new-tape/l1-model.json "$L1/template.py" research/new-tape/zero.py --mode zero
uv run python -m finalization_tools.learn runtime research/new-tape/l1-model.json "$L1/template.py" research/new-tape/qi.py --mode qi
uv run python -m finalization_tools.learn export research/new-tape/plan.json validation1 research/new-tape/l1-validation1.csv --levels 1
uv run python -m finalization_tools.learn score research/new-tape/l1-model.json research/new-tape/l1-validation1.csv research/new-tape/l1-validation1-score.json
```

Repeat the same commands with `--levels 3` and unique `top3-*` filenames for the separately registered MLOFI attempt. The template is identical execution; only features/weights differ. Compare L1 against top3 with zero controls to verify scalar/model dimensions did not change execution. Repeat validation2 without refitting. All output files are exclusive-create. Preserve each error and use a new output path for retries. Training JSON contains scaler, coefficients, intercept, train-data hash, train MSE against zero and single-QI, and scalar parity error. Exported runtime embeds numeric literals and feature code: it reads no file/model and has one no-argument BaseStrategy subclass. Synthetic example weights under evidence/ are not fitted to user data.

Label: `mid(t+55ms)-mid(t+5ms)`. For each target use the final observation at or before that timestamp, including duplicate timestamp order; max staleness10ms. Empty/crossed observations, unavailable targets and labels reaching the split end are censored. Offline export replays the entire causal prefix through the segment end; scaler and both ridge fits use train only. Midpoint labels are prediction diagnostics; PnL requires actual matched replay. Offline exporter currently retains prefix observations in RAM; it is a research helper, outside the production runtime limit. For very large tapes, measure memory before using it; upgrade to a streaming delayed-label queue if needed.

## Matched actual-engine PnL

First listed file is the baseline. Each invocation requires a new output directory. Prefix reconstruction and `on_warmup` warm signals with no orders; activation starts a cold ledger. Endpoints include standard EOF pending drain. Local measurement gates are inserted only into captured run snapshots; candidate/fallback production bytes contain no split/EOF knowledge.

```bash
uv run python -m finalization_tools.compare research/new-tape/plan.json train research/new-tape/l1-train-runs \
  --strategy research/new-tape/zero.py --strategy research/new-tape/qi.py --strategy research/new-tape/l1.py

QAS=experiments/r0-20261107-123500z-qas-inventory-price
uv run python -m finalization_tools.compare research/new-tape/plan.json train research/new-tape/inventory-train-runs \
  --strategy "$QAS/control.py" --strategy "$QAS/strategy.py"
ALPHA=experiments/r0-20261107-123500z-qas-alpha-price
uv run python -m finalization_tools.compare research/new-tape/plan.json train research/new-tape/alpha-train-runs \
  --strategy "$ALPHA/control.py" --strategy "$ALPHA/strategy.py"
GLFT=experiments/r0-20261107-123500z-glft-passive-comparison
uv run python -m finalization_tools.compare research/new-tape/plan.json train research/new-tape/glft-train-runs \
  --strategy "$GLFT/simple.py" --strategy "$GLFT/control.py" --strategy "$GLFT/strategy.py"
```

After freezing parameters, repeat with `validation1` and `validation2` and new output paths. QAS inventory has a matched zero-skew control; QI has the inventory-only control. GLFT has OFI-off/fixed-arrival and simple controls at H20/qty1; comparisons to the simple maker measure the entire ladder/queue policy. QAS attributes are the parameter interface; edit a copy and register/hash it for each trial. IOC/toxicity/volatility flags stay off and fail explicitly if enabled in this prototype.

`--diagnostic` retains detailed logs under ignored logs/ and compact maker/taker match/volume, private lifecycle, wait/markout and EOF diagnostics, with a separate actual-engine endpoint replay checking original CLI parity. Logs can be large: use on bounded representative blocks. Markouts use first observation after horizon and record delay/censoring; they are separate from the model's last-observation label. PnL drawdown uses engine1s samples plus final point and reports actual sampling intervals. Penalty/10000 yields exact time outside100 in seconds; no claims of significance from pnl_se. Runtime is wall time. Unknown queue is not zero. Full CLI trade logs include EOF matches; runtime GLFT public role counters alone do not.

## Candidate, fallback and production check

```bash
INTEGRATION=experiments/r0-20261107-123500z-integration-artifacts
sha256sum "$INTEGRATION/candidate.py" "$INTEGRATION/fallback.py"
uv run python -m finalization_tools.compare research/new-tape/plan.json validation1 research/new-tape/integration-validation1 \
  --strategy "$INTEGRATION/fallback.py" --strategy "$INTEGRATION/candidate.py" --diagnostic
uv run python -m finalization_tools.verify logs/finalization-technical-retest
```

Candidate is inventory-only QAS, fallback is the frozen soft25 source. This is provisional engineering selection, without economic promotion or a change to the dashboard's final selection. Full hashes and historical status: shortlist.json. Archive all trials and failures; positive components are not automatically combined. Fresh data PnL/deltas by block, fill quality, inventory, terminal sweep/EOF, drawdown interval, penalties and resource limits remain NOT RUN until measured. Final opens only through the repo's frozen-shortlist registration/authorization workflow (`experiments/WORKFLOW.cs.md`), not by editing the helper's closed-final guard.

After an explicitly authorized final opening, run one complete production replay on the exact selected bytes. On Linux choose an allowed CPU_ID, record it and all platform details, and measure peak RSS and elapsed time, e.g.:

```bash
# Only after final opening is authorized; the whole tape includes the held-out segment.
timeout 900 taskset -c "$CPU_ID" /usr/bin/time -v uv run exchange-simulator \
  --strategy "$INTEGRATION/candidate.py" --backtest /absolute/path/new.csv \
  --log-dir logs/new-tape-production --public-depth 20 --no-logs
```

Check peak RSS<=2GB, one allowed CPU, wall time<=900s, successful result and final hash. The current synthetic tests do not establish these production limits or server sandbox acceptance. Recheck exact bytes after every modification. No submit_strategy.py, token use, upload, API evaluation, push or final selection was performed.
