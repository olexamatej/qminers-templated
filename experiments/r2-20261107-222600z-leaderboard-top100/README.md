# r2-20261107-222600z-leaderboard-top100 — Full-tape replay of the runner top 100

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): experiments/r2-20261107-222600z-leaderboard-top100/provenance.json.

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

Completed 2026-11-07T22:38:43.445450+00:00: **100/100 successful full-tape replays**, each all 2,193,064 events; no failures. All original evaluations used fixed weights, and all original simulator/build source hashes matched the replay checkout. The 100 runs contain 94 distinct sources; repeated sources produced identical results. The top ten contain 8 distinct sources.

[Full ranking (CSV)](ranking.csv) · [all results](results.json) · [top-ten records](top10.json) · [retained top-ten strategies](top10/) · [selection snapshot](selected.json) · [provenance](provenance.json) · [verification and output hashes](verification.json). Exact uploads, original evaluation records, full replay commands, result/metadata files, curves, stdout and progress evidence are under `runs/<job>/`.

| Full rank | Original WF rank | Job / hypothesis | Full net PnL | Penalty | Fills | Final inventory | Original five-fold PnL |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 82 | [`3a265a5f4b`](runs/3a265a5f4b7447d387d4ef13bdf690d4/full/result.json) — lead-jk2-filltox-stack jk2ft_on_fk07: {"FAIR_K": 0.7} | 494,288.05 | 566.95 | 11,408 | -24 | 178,023.00 |
| 2 | 95 | [`2a87c56307`](runs/2a87c563077e4cdcb70405eab6e6c46d/full/result.json) — r2-20261107-221000z-ifj-stack: jk2-fk07; jump-k2 + FAIR_K 0.7 | 481,670.05 | 666.95 | 11,765 | -24 | 177,456.00 |
| 3 | 96 | [`2ee0a7a42d`](runs/2ee0a7a42db24ecf841f598e492a1ba4/full/result.json) — lead-ifj-jumpk2-fairk jk2_fk07: {"FAIR_K": 0.7} | 481,670.05 | 666.95 | 11,765 | -24 | 177,456.00 |
| 4 | 97 | [`8013e50686`](runs/8013e506861449ceb18c203775d48c67/full/result.json) — lead-jk2-fk07-confidence-stack jk2fk07cf_off: {"CF_MODE": 0} | 481,670.05 | 666.95 | 11,765 | -24 | 177,456.00 |
| 5 | 98 | [`870bcc81a2`](runs/870bcc81a206458b992127779c28bf73/full/result.json) — lead-repro-jk2-fk07 repro_jk2_fk07: {} | 481,670.05 | 666.95 | 11,765 | -24 | 177,456.00 |
| 6 | 74 | [`d94d8c9ce5`](runs/d94d8c9ce5ef43af8564377960f625c9/full/result.json) — r2-20261107-223000z-bo-takes bo0036: {"CF_MINC": 0.5, "CF_N": 34, "OPPQ_LO": 1, "TAKE_COOL_US": 15869, "TAKE_MAX": 200, "TAKE_SLIP_TH": 1.5, "TAKE_TH": 0.55, "TAKE_TH_G": 0.1} | 479,859.54 | 510.46 | 11,533 | -24 | 178,138.35 |
| 7 | 40 | [`76427071b0`](runs/76427071b0bc4398a973651a16d65413/full/result.json) — r2-20261107-223000z-bo-takes bo0053: {"CF_MINC": 0.05, "CF_N": 28, "OPPQ_LO": 1, "TAKE_COOL_US": 26460, "TAKE_MAX": 200, "TAKE_SLIP_TH": 1.25, "TAKE_TH": 0.5, "TAKE_TH_G": 0.1} | 475,980.83 | 568.17 | 11,557 | -24 | 179,313.64 |
| 8 | 91 | [`a98772de23`](runs/a98772de2397489a80865fc340cfde6e/full/result.json) — r2-20261107-223000z-bo-takes bo0032: {"CF_MINC": 0.25, "CF_N": 24, "OPPQ_LO": 1, "TAKE_COOL_US": 22183, "TAKE_MAX": 200, "TAKE_SLIP_TH": 1.25, "TAKE_TH": 0.45, "TAKE_TH_G": 0.15} | 469,316.59 | 1,025.41 | 11,552 | -24 | 177,717.54 |
| 9 | 28 | [`8eb3f007c0`](runs/8eb3f007c0c840eaba723df9d1eb4fd4/full/result.json) — r2-20261107-223000z-bo-jump bo0025: {"IMPJ_COOL_US": 61193, "IMPJ_GAP": 1, "IMPJ_K": 2, "IMPJ_MAXD": 1000, "IMPJ_SLIP": 0} | 468,161.05 | 666.95 | 11,681 | -24 | 179,431.00 |
| 10 | 24 | [`28a5babae7`](runs/28a5babae7a14744b20351ac08ac015a/full/result.json) — r2-20261107-223000z-bo-gate bo0000: {"THIN_D": 0, "THIN_MODE": 2, "VG_HOLD_US": 0, "VG_RED": 0, "VG_TH": 1.5, "VG_WIN_US": 2000000} | 468,065.05 | 666.95 | 11,680 | -24 | 179,431.00 |

The original five-fold leader (`4fd5a58e053a4763932f5126d3ce2b06`) produced 464,028.05 continuous full-tape PnL and ranks #61 of 100 here. The full-tape winner beats that control by 30,260.00. Full-tape PnL ranges from 455,437.05 to 494,288.05. The five-fold column covers a shorter train-only interval with account resets; its numerical values are not directly comparable to full-tape PnL.

**Decision: archive comparison evidence and retain the top-ten shortlist.** No active-model promotion or competition submission. This is selection on already-explored public Round 2 data, not independent holdout evidence. No candidate tuning or refitting was performed.

| UTC / attempt | Member / model / effort | Work | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T22:26Z / registration | LufyCZ / gpt-6.1-sol / high | Freeze leaderboard and replay protocol before measurement | Registered |
| 2026-11-07T22:38:43.445450+00:00 / full-100 | LufyCZ / gpt-6.1-sol / high | Exact native continuous replays of all 100 uploads | 100 completed, zero failures; top ten retained |

## Organizer submissions — user authorized 2026-11-07

Submitted the exact retained sources in order **#1 → #2 → #6** using the existing `submit_strategy.py` and the local environment token. Each preceding evaluation was observed COMPLETED before the next upload; no overlapping evaluations or retries. These are organizer **PUBLIC** evaluation scores, separate from the local Round 2 full-tape results above. Attribution: LufyCZ / gpt-6.1-sol / high.

| Full-tape rank | Arena evaluation | Public score |
| ---: | --- | ---: |
| 1 | [68c13492-d5e6-40fd-8073-434522200592](https://arena.qminers.com/dashboard/submissions/68c13492-d5e6-40fd-8073-434522200592) | 1,151,851.01 |
| 2 | [a6461cfc-6f68-4ccc-bf1b-f4532a1b92ce](https://arena.qminers.com/dashboard/submissions/a6461cfc-6f68-4ccc-bf1b-f4532a1b92ce) | 1,155,665.85 |
| 6 | [49cc6b05-cc87-45f0-860d-9a6d85110e29](https://arena.qminers.com/dashboard/submissions/49cc6b05-cc87-45f0-860d-9a6d85110e29) | 1,165,156.00 |

All three completed successfully. The Arena automatically selected the latest successful upload, **#6**, as final; its score is also the highest among these three. No manual final-selection action was made. The final status check reports **6 of 15** submissions used and no evaluation in progress. The live 15-submission limit differs from the supplied 10-submission briefing; original statements are preserved with the discrepancy in `CORE_KNOWLEDGE.md`. [Summary and source hashes](submissions/summary.json), [initial state](submissions/before.json), and [final state](submissions/latest-status.json). Credentials and expiring download URLs are excluded.

## Follow-up: new leading uploads — registered 2026-11-07 22:51 UTC

User requested full-tape replays only for newly leading runs. Freeze the runner snapshot at **2026-11-07T22:50:06.497496Z** (4,430 completed finite five-fold evaluations). Select the six jobs in that snapshot's top ten that were absent from the previous frozen top 100: ranks **1, 2, 3, 5, 7 and 9**. Do not rerun the previous 100. Existing frozen results remain unchanged.

Reuse the same full Round 2 tape, native simulator, continuous flat-start account, execution/risk settings and exact uploaded weights, with no refit. Verify all original evaluation source hashes against the current simulator. This continues the original frozen-source replay question; it is not a new parameter search. Baseline is the previous full-tape winner `3a265a5f4b7447d387d4ef13bdf690d4`, PnL **494288.05**; reuse its exact verified source/data/settings evidence. Compare net PnL to this control and report all six outcomes, penalties and source identities. No further organizer submissions authorized by this request.

Sources, original evaluation records, selection snapshot, full replay commands/results and follow-up table: [new-top10-20261107T225006Z](new-top10-20261107T225006Z/). Attribution: LufyCZ / gpt-6.1-sol / high. Before measurement: **not run**. All data are already explored public development data.

### Follow-up outcome, 2026-11-07T22:54:22.775942+00:00

All **six new leading uploads completed** the full tape. [Results table and evidence](new-top10-20261107T225006Z/README.md). Best new net PnL **464581.05** (`FAIR_K=0.7`, `EDGE1=0.1`), versus previous winner **494288.05**: delta **−29707.00**. None exceeds the retained top-ten cutoff **468065.05**, so the existing top ten remain unchanged. The previous 100 were not rerun, no weights were refitted, and no new organizer submission was made. Decision: archive comparison evidence.
