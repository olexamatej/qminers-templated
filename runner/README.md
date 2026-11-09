# Temporary Round 3 upload runner

**Current mode: full tape is temporarily disabled.** New uploads run only the
regular five expanding train folds. Responses carry `full_tape.status = disabled`;
completion depends only on the five-fold outcome. Full-tape columns and its top
card are hidden, while historical full-tape results remain in saved job details.
Set `FULL_TAPE_ENABLED = True` in `runner/service.py` and restore the dashboard
full-tape fields to re-enable this diagnostic. Existing in-flight jobs may finish
with their originally captured mode.

A standard-library HTTP API wrapping `experiment.py run --config ...`, with the
unchanged default five expanding folds, initial training fraction 0.375, inside
Round 3 train `[1095, 3600000000)` microseconds (Round 2 until the 8 November import; earlier upload records are on `88ff641e…`). Accounts reset between folds and
market history reconstructs the book. HB25 strategies use the existing automatic
fit adapter; other policies run fixed. Unsupported learned feature contracts fail
rather than silently selecting a different fit. This is local evaluation, not an
organizer submission. When enabled, each upload also runs a continuous replay across the full
Round 3 tape, using the uploaded weights without refitting. This diagnostic
includes exposed validation/test periods and is not an out-of-sample score.

Auto-fitting also recognises two verified HB25 variants: Astra's risk-only cluster
hook retains the original `hb25-ols-v1` predictive features; execution-time trade
ingestion uses `hb25-all-trades-ols-v1`. The latter includes market trades from
one-sided-book callbacks and applies flow windows at trade execution timestamps.
Its preparation and fit cache keys are separate from the original recipe. Both
retain five expanding train folds and the same label purge. Exact feature/helper
signatures are checked; unknown feature changes still require a verified adapter.

The 2026-11-08 compatibility repair was checked with 13 targeted Python 3.13
regressions, including feature-vector parity and future-label containment. All
43 rejected compatible uploads were then retried unchanged: all 215 native train
folds completed, with full tape disabled. Original failures remain in the active
history; replacement jobs include `compatibility retry of <original job>` in
their hypothesis. See the [source-hash and retry mapping](evidence/20261108-fit-compat-retries.json).
The mapping preserves original authorship separately from retry attribution;
the canonical outcomes and captured source remain in the remote runner records.

Set `RUNNER_URL` to the private HTTPS base URL supplied at deployment (including
its secret path, without a trailing slash). Upload the raw `.py` file:

```sh
curl --fail-with-body "$RUNNER_URL/jobs" \
  -H 'Content-Type: text/x-python' \
  -H 'X-Member: your-name' \
  -H 'X-Model: exact-model-id-or-none' \
  -H 'X-Reasoning-Effort: actual-effort-or-none' \
  -H 'X-Hypothesis: Mechanism being evaluated' \
  --data-binary @strategy.py
```

## Fit mode: refitted benchmark versus uploaded weights

`X-Fit: auto` is the default shared benchmark. Recognised HB25 uploads have
`COEF` and `INTERCEPT` refitted independently on each fold's training prefix.
That measures the refitted model, which can differ materially from the uploaded
file and from local runs using its own coefficients.

To evaluate the uploaded weights unchanged, add both headers:

```sh
-H 'X-Fit: fixed' -H 'X-Model-Available-Us: 1350000000'
```

The availability timestamp is required, positive, and expressed in tape
microseconds. The evaluator rejects availability after the first evaluation
window starts. `1350000000` is the documented C003/C006 artifact availability
from the [fit-mode investigation](../research/runner_fit_check_20261108/README.md),
not a universal value. Declare when **all** learned weights were available;
the header records the submitter's provenance claim, not proof of training scope.

Responses expose `requested_fit`, resolved `fit`, and `model_available_us`.
The dashboard's fit selector controls the leaderboard: refitted and fixed scores
are separated, and selecting all modes disables ranking. Historical fixed runs
without recorded availability are shown as unverified and are not ranked.
Annotated `FEATS: tuple = (...)` follows the same source and provenance checks
as an ordinary assignment; it cannot disable refitting implicitly.

The [repeated-lanes review](../research/r3_session_review_20261108/repeated-lanes-and-runner-refit.md)
also explains why small execution gains under refitting did not transfer to the
fixed submitted policy. Existing run records remain unchanged; compare like fit
modes and use the repository's paired screening rather than reopening closed grids.
Live parity checks reproduced C003's published 194339.53 auto / 217012 fixed
totals exactly and rejected availability after the first window. See the
[verification records](evidence/20261108-fit-mode-parity.json). The fix was
validated by 12 runner tests and four Python 3.13 feature-contract/parity tests.

Open `RUNNER_URL` in a browser for the live dashboard. It refreshes every two
seconds with node CPU usage, per-thread activity, memory, load and saved jobs.
The table scrolls within the screen; search or filter it, then select a job for
its metadata, live fold progress, metrics, errors and available timing profiles.
The table shows five-fold PnL and full-tape PnL side by side. Separate top cards
rank each metric across completed Round 3 jobs, regardless of table filters.
Select a card for that job's details. Old-round or unidentified records are excluded.
Pause stops refreshes while inspecting a row. CPU and memory describe the whole
allocated node, including compilation and preparation, rather than one strategy.
`GET /status` provides the same authenticated telemetry as JSON.
Telemetry collection runs in the background and reuses unchanged completed-job
metadata. After a dashboard restart, a loading count appears while the archive
cache warms; subsequent requests return the latest snapshot immediately. Browser
requests never overlap and time out after 15 seconds so connection failures are
visible rather than leaving the page at Connecting.

The dashboard is a gateway on compute-node loopback port 8767. It proxies the
unchanged upload/result API to the evaluator; deploying it does not restart jobs.
The current Round 3 allocation uses evaluator port 8768 and gateway port 8769;
fresh `start.sh` deployments use evaluator 8765 and gateway 8767.
Use `bash runner/ingress.sh JOB_ID 8769` for the current gateway, or omit the
second argument for the fresh-deployment default.
The latest evaluator code from main is copied for new uploads; existing frozen
jobs retain their original code. Evaluation caches remain isolated per upload;
this deployment does not mount a writable cache shared by uploaded strategies.

The response is HTTP 202 with `job` and `poll`. Read the result with:

```sh
curl --fail-with-body "$RUNNER_URL/jobs/JOB_ID"
curl --fail-with-body "$RUNNER_URL/health"
```

Poll until top-level `status` becomes `completed` or `failed`. `outcome` retains
the five-fold metrics and `full_tape` records the independent continuous result,
status, runtime and uploaded-weight policy. A full-tape failure retains successful
five-fold results but makes the overall job fail. Both must succeed for overall
`completed` status. The dashboard shows `full tape` while that second phase runs. Up to 32 evaluations run at a
time, with five fold workers each (160 fold processes on the 192-CPU node).
HTTP 409 means all 32 slots are occupied; retry later. `/health` reports
`active_evaluations` and `max_parallel_evaluations`. Files must be valid Python
and at most 1 MiB. Missing
attribution or hypothesis headers return 400. Keep the URL secret: anyone holding
it can execute a strategy and read results by job ID. Do not put it in Git.

Each job retains its upload, hypothesis, candidate, exact source hashes, native
build, evaluation request, fold results and errors in a separate directory.
The service does not promote candidates or make research claims. For research,
register and document hypotheses and baseline comparisons through the repository's
market-experiment workflow; preserve runner records when integrating evidence.

## Deployment

IFJ per-prefix OLS is an opt-in evaluator capability, separate from continuous/full
replay support. With the matching evaluator snapshot deployed, a standalone IFJ upload
may declare class metadata `FIT_RECIPE = 'ifj-ols-v1'`; the existing auto-fit invocation
then fits each expanding prefix. The unchanged markerless IFJ file remains the fixed
control. Unsupported marked sources fail rather than falling back. See the
[bounded deployment handoff](../archive/round2/research/r2_ifj_prefix_fit_20261107/DEPLOYMENT.md).
Do not infer deployed support from `/health`, or replace missing server fitting with
uploaded future-fold coefficients. This documentation does not claim deployment.

`start.sh` is the concrete startup script for the requested Barbora2 deployment.
Run it from a private deployment directory, or set `QMINERS_RUNNER_ROOT` to that
directory for both `start.sh` and `ingress.sh`. The directory must contain
`repo/` (this source plus `data/round3.csv.gz`), `tools/cloudflared`, and
`runtime/venv` created using the frozen lockfile and native extra. Managed Python
must also live under `runtime/`, so it is visible within the sandbox. Start inside
a Slurm allocation using your cluster account and CPU partition. The original deployment used one CPU node for 16 hours.
The allocated job starts this script after environment preparation.
The service defaults to `--workers 32`; lower it for smaller allocations. Native
compilation and training also consume CPU, so the remaining cores provide headroom.

The script checks the dataset hash, builds the native backend and asserts it is
active before starting the API. On the login node, run
`nohup bash ingress.sh JOB_ID > ingress.log 2>&1 < /dev/null &` from the deployment
directory. This lightweight transport forwards over SSH to compute-node loopback
and establishes the Cloudflare HTTPS tunnel; compute nodes block Cloudflare egress.
The API binds loopback only; the tunnel URL appears in `tunnel.log`, and the generated
32-byte hex secret is in the owner-only `secret` file. The tunnel and service
terminate with the Slurm allocation (ingress checks every 30 seconds).
Stop early with `scancel JOB_ID`. A tunnel restart creates a new public hostname.
Scheduler polling has a ten-second timeout. Transient scheduler errors retain
ingress and retry; only a successful status query confirming the allocation is
no longer running or completing shuts it down.

Bubblewrap is required and must support user namespaces. Upload subprocesses get
an isolated process/filesystem/network namespace: read-only system tools, Python
runtime and data, a writable per-upload work directory, and a clean environment.
SSH files and the service secret are absent. Each job receives an independent
native build cache to avoid poisoning later evaluations. Evaluation has the
900-second budget per evaluation; a 1920-second outer deadline also covers
preparation and both phases.
This is a temporary service for trusted hackathon teammates, not a hardened
multi-tenant execution platform. Results remain on scratch after shutdown; back
up evidence before the cluster's scratch retention policy removes it.

Run the API boundary checks with:

```sh
python3 -m unittest discover -s tests -p test_upload_runner.py
```

## Historical Round 2 deployment

Deployment verified on 2026-11-07: Slurm job `50934`, node `cn3`, account
`atr-26-7`, partition `qcpu`, expiry `2026-11-08 12:00:32 UTC`. Public HTTPS
upload and polling completed all five native folds for a no-trade smoke strategy
in 6.77 seconds (run `20261107T200427453600Z-090791799505`). This checks
infrastructure only. Attribution: LufyCZ / gpt-6.1-sol / high, detected from the
local Git identity and current Codex session. Job `50933` failed during startup
because the initial build command used the wrong working directory; `50934`
uses the corrected command. No live URL or secret is stored in this repository.

The parallel upgrade retained the same public tunnel and allocation. Eight
simultaneous public uploads completed all 40 native folds (worker times
7.34–7.44 seconds); the 32-slot maximum has not been stress-tested. Job IDs are
retained in `parallel-smoke-jobs.json` in the deployment directory. The live
upgrade runs the parallel backend on port 8766 (`service-parallel.log`), reached
by the SSH forward and tunnel on `login2.barbora2.it4i.cz`. An idle original
listener on 8765 keeps the existing batch script alive; new allocations use
`start.sh` and its normal port 8765. The `barbora2` SSH alias can select either
login node, so target login2 when inspecting the live ingress processes.

## Round 3 migration

The active results directory is `state-round3/`. Round 2 results were moved to
`archive/round2-results-20261108/`; they remain auditable and do not appear in the
active dashboard or rankings. New jobs use dataset `1021586b…`, five expanding
train folds (initial fraction 0.375), then one continuous full-tape replay.
The full-tape command, stdout, stderr, result, metadata and PnL curve are retained
in each job's `full-tape/` directory. Its policy uses the original uploaded file,
not any per-fold fitted coefficients. Full-tape evaluation for every upload was
explicitly requested by the user on 2026-11-08.

The in-place migration starts `boot-r3.sh` under the existing Slurm allocation,
with native build output in `build-r3.log` and process logs in `service-r3.log`
and `dashboard-r3.log`. The source snapshot is `repo-r3/`. The old idle evaluator
is retained solely to keep the original batch allocation alive until its deadline.
Public ingress was recreated because the original temporary tunnel stopped;
the current hostname is printed in the private `tunnel.log`.

Migration verification: two simultaneous no-trade uploads completed ten native
train folds plus two native full-tape replays, with zero PnL as expected
(runs `20261108T015252079920Z-614d610deaaa` and
`20261108T015252071149Z-299c19cde438`). A third deliberate full-only failure
retained all five successful train folds
(`20261108T015500242199Z-2e1a28b02e26`). All three smoke records were archived in
`archive/r3-migration-smoke-20261108/` so the active results list starts empty.
These are infrastructure checks, not strategy evidence. Attribution: LufyCZ /
`gpt-6.1-sol` / `high`, from the current Git identity and Codex session.
