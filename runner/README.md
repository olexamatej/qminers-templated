# Temporary Round 3 upload runner

A standard-library HTTP API wrapping `experiment.py run --config ...`, with the
unchanged default five expanding folds, initial training fraction 0.375, inside
Round 3 train `[1095, 3600000000)` microseconds (Round 2 until the 8 November import; earlier upload records are on `88ff641e…`). Accounts reset between folds and
market history reconstructs the book. HB25 strategies use the existing automatic
fit adapter; other policies run fixed. Unsupported learned feature contracts fail
rather than silently selecting a different fit. This is local evaluation, not an
organizer submission.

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

Open `RUNNER_URL` in a browser for the live dashboard. It refreshes every two
seconds with node CPU usage, per-thread activity, memory, load and saved jobs.
The table scrolls within the screen; search or filter it, then select a job for
its metadata, live fold progress, metrics, errors and available timing profiles.
The Top PnL card shows the highest finite aggregate PnL among completed five-fold
evaluations across all jobs, regardless of table filters. Select it for that job's details.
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
The current allocation uses upstream 8766; fresh `start.sh` deployments use 8765.
The latest evaluator code from main is copied for new uploads; existing frozen
jobs retain their original code. Evaluation caches remain isolated per upload;
this deployment does not mount a writable cache shared by uploaded strategies.

The response is HTTP 202 with `job` and `poll`. Read the result with:

```sh
curl --fail-with-body "$RUNNER_URL/jobs/JOB_ID"
curl --fail-with-body "$RUNNER_URL/health"
```

Poll until `outcome.status` becomes `completed` or `failed`. Completed results
include aggregate metrics and each fold's metrics. Up to 32 evaluations run at a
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
It expects a private directory `/scratch/project/atr-26-7/xwitpe00/qminers-runner`
containing `repo/` (this source plus `data/round3.csv.gz`), `tools/cloudflared`, and
`runtime/venv` created using the frozen lockfile and native extra. Managed Python
must also live under `runtime/`, so it is visible within the sandbox. Start inside
a Slurm allocation, account `atr-26-7`, partition `qcpu`, one CPU node, 16 hours.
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

Bubblewrap is required and must support user namespaces. Upload subprocesses get
an isolated process/filesystem/network namespace: read-only system tools, Python
runtime and data, a writable per-upload work directory, and a clean environment.
SSH files and the service secret are absent. Each job receives an independent
native build cache to avoid poisoning later evaluations. Evaluation has the
existing 900-second budget; a 1020-second outer deadline also covers preparation.
This is a temporary service for trusted hackathon teammates, not a hardened
multi-tenant execution platform. Results remain on scratch after shutdown; back
up evidence before the cluster's scratch retention policy removes it.

Run the API boundary checks with:

```sh
python3 -m unittest discover -s tests -p test_upload_runner.py
```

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
