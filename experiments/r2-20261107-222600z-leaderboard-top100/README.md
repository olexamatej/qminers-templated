# r2-20261107-222600z-leaderboard-top100 — Full-tape replay of the runner top 100

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| Round | 2 |
| Team member / AI model / effort | LufyCZ / gpt-6.1-sol / high |
| Branch | `experiments/r2-20261107-222600z-leaderboard-top100` |
| Parent | Frozen remote runner leaderboard at 2026-11-07T22:23:45.169830Z |
| Baseline | Rank 1 at selection: job `4fd5a58e053a4763932f5126d3ce2b06`, five-fold aggregate PnL 181165 |
| Source | Exact uploads and original evaluation provenance retained for all 100 jobs |

## 1. Hypothesis

This is a user-requested frozen-source replay comparison, not new strategy development. Test whether the best aggregate five-fold train score also identifies the best continuous full-tape policy. Before measurement, select the 100 completed five-fold jobs with the greatest finite aggregate PnL; break ties by full job ID. Rank every successful full replay by net PnL, then original rank. Retain the first ten as the shortlist; preserve evidence for all 100 attempts, including failures and identical uploads. Do not tune or refit any policy.

The frozen snapshot contains 3857 jobs, of which 3834 qualify. Existing expanding walk-forward results remain the development benchmark. The user explicitly authorized all full-tape replays on 2026-11-07; all R2 was already economically exposed. No fresh holdout or competition submission is implied.

## 2. Mechanism and protocol

Run the exact uploaded standalone source, including its embedded model weights, on all 2,193,064 events in one continuous account from flat to EOF, including pending-action drain. No per-fold reset or automatic refitting. This answers deployment behavior of the uploaded policy; where the original evaluator performed fold-local fitting, full-tape results do not replay those fitted fold sources.

Dataset SHA-256: `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, events from 67 to 5999996013 microseconds. Standard native CLI: depth 20 ticks, latency 5ms, penalty-free position ±100, potential position limit 1000, breach penalty 10000/second, no fees. Use `--no-logs`; preserve result, metadata, curve, literal command, source hash, simulator identity, runtime, and exit code for every attempt. No active-strategy registry change. Related context: [prior full-tape comparison](../r2-20261107-183000z-top-three/README.md) and [Round 2 exposure](../ROUND2_SPLITS.cs.md).

## 3. Results after running

Not run. Decision pending. Success means 100 accounted attempts and a reproducible top-ten shortlist; no robustness or promotion claim is planned.

| UTC / attempt | Member / model / effort | Work | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T22:26Z / registration | LufyCZ / gpt-6.1-sol / high | Freeze leaderboard and replay protocol before economic measurement | Not run |
