# r1-20261107-154801z-hybrid-mm-hb23 — HB2 and HB3 hybrid makers as registered runner runs

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T154924776585Z-b41993b1f09a](../runs/20261107T154924776585Z-b41993b1f09a/outcome.json) | r1-20261107-154801z-hybrid-mm-hb23-HB3 | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / train | Dokončeno | 345875 | 739 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2882.3 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T154924820465Z-e26e9ed47b00](../runs/20261107T154924820465Z-e26e9ed47b00/outcome.json) | r1-20261107-154801z-hybrid-mm-hb23-HB2 | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / train | Dokončeno | 341243 | 669 | 60.41 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2843.69 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T155333256831Z-fbf9745a8a63](../runs/20261107T155333256831Z-fbf9745a8a63/outcome.json) | r1-20261107-154801z-hybrid-mm-hb23-HB2 | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / validation | Dokončeno | 115240 | 628 | 100 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2881 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T155333259393Z-55a03abf9506](../runs/20261107T155333259393Z-55a03abf9506/outcome.json) | r1-20261107-154801z-hybrid-mm-hb23-HB3 | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / validation | Dokončeno | 117728 | 545 | 150 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2943.2 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T155536140632Z-bd97276c12c6](../runs/20261107T155536140632Z-bd97276c12c6/outcome.json) | r1-20261107-154801z-hybrid-mm-hb23-HB1 | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / train | Dokončeno | 336372 | 773 | 50 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2803.1 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T155748826098Z-b34b5888c305](../runs/20261107T155748826098Z-b34b5888c305/outcome.json) | r1-20261107-154801z-hybrid-mm-hb23-HB1 | LufyCZ · claude-opus-5-5 · xhigh | 362e8208 / validation | Dokončeno | 114846 | 567 | 50 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2871.15 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

This report registers LufyCZ's HB2 and HB3 ([hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md), phase 2) as runner experiments. Their headline numbers (about 568 000 and 578 000) come from a 5-fold cross-validation and a full-tape run that sit outside the runner and use the reserved test segment, so they have no run records and no curves. Here the same frozen strategy files are measured on train, then validation. The strategies are Lufy's; this experiment only registers and replays them.

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-154801z-hybrid-mm-hb23 / Round 1 |
| Member / model / reasoning effort | LufyCZ / `claude-opus-5-5` / `xhigh` (the values recorded for the hybrid-mm session that wrote HB1–HB3) |
| Executed by | Padi142's Claude Code session (`claude-sonnet-5-5`) replayed the frozen files through the runner on the team server; no strategy code was changed |
| Branch | `register/hybrid-mm-hb23` |
| Created / updated | 2026-11-07 15:48 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md): [hybrid_mm_hb2.py](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb2.py) (SHA-256 `ea014156…`), [hybrid_mm_hb3.py](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb3.py) (SHA-256 `c3774aea…`) |
| Baseline | HB1 re-measured here (candidate `-HB1`, same frozen file as Lufy's), which reproduces Lufy's runs exactly: [train](../runs/20261107T155536140632Z-bd97276c12c6/outcome.json), [validation](../runs/20261107T155748826098Z-b34b5888c305/outcome.json). Lufy's own: [train](../runs/20261107T142403953122Z-d32531a7d8ae/outcome.json), [validation](../runs/20261107T142514032633Z-9c5402b9a684/outcome.json). |
| Experimental / promoted code | [hybrid_mm_hb2.py](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb2.py), [hybrid_mm_hb3.py](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb3.py), referenced in place and not copied / none |

## 1. Hypothesis

**Not pre-registered: written after the CV result was known.**

**If** HB1 gets a cubic forecast shift (HB2) and then next-level order-count features (HB3), **then** PnL rises in that order on train and on validation under the runner protocol, **because** the cross-validation found each step won 5/5 folds (HB1 559 707 < HB2 568 480 < HB3 578 080).

- Prediction target and horizon: market mid 1 s ahead (measured from order landing, +5 ms), unchanged from HB1.
- What changes versus the baseline: HB2 adds `FAIR_K3=0.4` (fair += 0.4·pred³). HB3 adds three next-level order-count features and refits to 28 coefficients.
- Success criterion: see [hypothesis.json](../hypotheses/r1-20261107-154801z-hybrid-mm-hb23/r1.json). PnL(HB3) > PnL(HB2) > PnL(HB1) on train and on validation, penalty below 0.5 % of PnL, sampled drawdown at most 2 000 on every run.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), train and validation only. The test segment is not read by any run here. The test segment is no longer unseen for HB1–HB3, because Lufy's full-tape and CV work covered it (see the parent report).
- **Leakage caveat.** HB2 and HB3 forecast coefficients are fitted on all public Round 1 events, which includes the validation and test segments. HB3's docstring still says "train only", but its coefficient comment and the parent report say all data. These runs are therefore in-sample for the forecast. A pass is a replication check of the ordering on the runner path and is not evidence of out-of-sample skill. Do not use the validation results for selection.
- Protocol: one run per candidate on train, then `--from` the same frozen bundle on validation. No parameter changes. HB1 is registered as a third candidate here only to get a same-environment baseline (the runner refuses to compare against runs from another environment). The team plan's cap of 12 unique validation configurations is already far exceeded across the repository (86 candidates had a validation run when this was registered); these three add to that count.

## 2. What works and how

Mechanism proposed and, for HB1, verified by Lufy; for HB2 and HB3 still unverified under the runner.

- Inputs → feature → signal → order: queue and order-count imbalance, signed aggressive flow and recent mid changes feed a linear 1 s forecast `pred`. Quotes use `fair = mid + queue_mm tilt + FAIR_K·pred (+ FAIR_K3·pred³ for HB2/HB3)`, which steps a threatened quote one or two ticks back so it joins the next level's queue early.
- Causality: features use only information available at the callback; coefficients are literals fitted offline (see the leakage caveat).
- Parameters: both candidates run with `params = {}` and class defaults. Seed 0.
- Execution and risk: passive LIMIT quotes, ±100 band, 5 ms latency, depth 20, penalty 10 000 per second beyond ±100, as in the parent.
- Reusable parts: `hybrid_mm_hb2.py` and `hybrid_mm_hb3.py` are standalone files with a no-argument `BaseStrategy` subclass.
- Failure modes and limits: coefficients tied to this tape, so expect a smaller edge on private data. The cubic term makes behaviour sensitive to forecast scale, and Lufy found the K/K3 optimum sharp (neighbours −0.7 to −1.1 %).

## 3. Results after running

Runs and metrics appear in the generated block after `python experiment.py catalog --write`. The interpretation below is filled in after the runs.

### Reproduction and evidence

Runs use the shared [runner](../WORKFLOW.cs.md) records under `../runs/<run-id>/` (`request.json`, `source/`, `result.json`, `metadata.json`, `outcome.json`). Evidence is not copied a second time.

- Environment: Python 3.13.18, aarch64, native engine (`simulator._engine_native`) compiled with Zig `cc` (clang 22.1.8) because the server has no `gcc`. Lufy's earlier runs used an x86_64 native build. Native and Python-reference backends agreed exactly on a 5-minute HB3 check (PnL 14 836, 595 fills, 109 872 events) before any run was registered. The runner records every installed package version.
- Curves: `pnl.csv` and `fills.csv` are exported into `experiments/baseline-curves/` with `dashboard/export_curves.py` so every checkout can draw them.

### Measurements

All six runs completed on the registered split, native engine, same server and environment. HB1 was re-measured here because the runner refuses to compare against Lufy's HB1 runs (`incompatible with baseline: environment, execution_source`).

| Split | HB1 | HB2 | HB3 | HB2 vs HB1 | HB3 vs HB1 | Penalty HB1 / HB2 / HB3 | Sampled DD HB1 / HB2 / HB3 |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| train | 336 372 | 341 243 | 345 875 | +4 871 (+1.4 %) | +9 503 (+2.8 %) | 50 / 60 / 0 | 773 / 669 / 739 |
| validation | 114 846 | 115 240 | 117 728 | +394 (+0.3 %) | +2 882 (+2.5 %) | 50 / 100 / 150 | 567 / 628 / 545 |

Runs: train HB1 [20261107T155536140632Z-bd97276c12c6](../runs/20261107T155536140632Z-bd97276c12c6/outcome.json), HB2 [20261107T154924820465Z-e26e9ed47b00](../runs/20261107T154924820465Z-e26e9ed47b00/outcome.json), HB3 [20261107T154924776585Z-b41993b1f09a](../runs/20261107T154924776585Z-b41993b1f09a/outcome.json); validation HB1 [20261107T155748826098Z-b34b5888c305](../runs/20261107T155748826098Z-b34b5888c305/outcome.json), HB2 [20261107T155333256831Z-fbf9745a8a63](../runs/20261107T155333256831Z-fbf9745a8a63/outcome.json), HB3 [20261107T155333259393Z-55a03abf9506](../runs/20261107T155333259393Z-55a03abf9506/outcome.json). `compare` output for both splits was produced by the runner with these HB1 runs as baseline.

- HB1 reproduces Lufy's earlier runs exactly (336 372 and 114 846), so the aarch64 Zig-built native engine matches the original x86_64 build and the earlier HB1 numbers stand.
- Gains track the cross-validation ordering but are smaller in absolute terms than the headline 568 000 and 578 000, which are sums over five 40-minute folds that cover the whole tape, including the test segment. Those figures remain unregistered; the runs here cover 7 200 s of train and 2 400 s of validation.
- Prediction metrics (R², naive predictor) were not re-measured; see the parent report for the forecast's out-of-sample R².

### Conclusion and decision

- Supported: the ordering HB1 < HB2 < HB3 holds on train and on validation under the runner, with penalty at most 0.13 % of PnL and sampled drawdown at most 773 on every run.
- Not shown: out-of-sample skill. HB2 and HB3 coefficients were fitted on validation and test as well, so only the HB1 validation run is out of sample for its forecast. The HB2-over-HB1 validation margin (+0.3 %) is small enough that it should not be read as an effect. HB3's validation gain (+2.5 %) is the more meaningful number but is still in-sample for the forecast.
- Decision: `archive`. This is a replication of an existing result with run records and curves. Nothing is promoted. A selection among HB1–HB3 for submission needs an out-of-sample check, for example refitting the forecast on train only and rerunning validation, which this experiment did not do.
- Next attempt: a train-only refit of the HB3 forecast as a new candidate in a new experiment, run train then validation.

### Interim attempts

| UTC / run / commit | Member / model / effort | What was tried | Result / error / lesson |
| --- | --- | --- | --- |
| 2026-11-07 15:30–15:48 | Padi142's session, `claude-sonnet-5-5` | Built the native simulator with Zig `cc`; checked native against Python on 5 min of HB3 | Identical result (PnL 14 836, 595 fills, 109 872 events) |
| 2026-11-07 15:49 | LufyCZ / `claude-opus-5-5` / `xhigh` (replayed by Padi142's session) | HB2 and HB3 on train, then validation | All four completed; ordering as hypothesised |
| 2026-11-07 15:55 | same | `compare` against Lufy's HB1 runs | Refused: environment and execution source differ. Re-measured HB1 in this environment: identical to Lufy's numbers |
