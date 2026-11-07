# r1-20261107-154801z-hybrid-mm-hb23 — HB2 and HB3 hybrid makers as registered runner runs

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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
| Baseline | HB1 as measured by Lufy: train [20261107T142403953122Z-d32531a7d8ae](../runs/20261107T142403953122Z-d32531a7d8ae/outcome.json), validation [20261107T142514032633Z-9c5402b9a684](../runs/20261107T142514032633Z-9c5402b9a684/outcome.json). Not re-run here. |
| Experimental / promoted code | [hybrid_mm_hb2.py](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb2.py), [hybrid_mm_hb3.py](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb3.py), referenced in place and not copied / none |

## 1. Hypothesis

**Not pre-registered: written after the CV result was known.**

**If** HB1 gets a cubic forecast shift (HB2) and then next-level order-count features (HB3), **then** PnL rises in that order on train and on validation under the runner protocol, **because** the cross-validation found each step won 5/5 folds (HB1 559 707 < HB2 568 480 < HB3 578 080).

- Prediction target and horizon: market mid 1 s ahead (measured from order landing, +5 ms), unchanged from HB1.
- What changes versus the baseline: HB2 adds `FAIR_K3=0.4` (fair += 0.4·pred³). HB3 adds three next-level order-count features and refits to 28 coefficients.
- Success criterion: see [hypothesis.json](../hypotheses/r1-20261107-154801z-hybrid-mm-hb23/r1.json). PnL(HB3) > PnL(HB2) > PnL(HB1) on train and on validation, penalty below 0.5 % of PnL, sampled drawdown at most 2 000 on every run.
- Data and access: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), train and validation only. The test segment is not read by any run here. The test segment is no longer unseen for HB1–HB3, because Lufy's full-tape and CV work covered it (see the parent report).
- **Leakage caveat.** HB2 and HB3 forecast coefficients are fitted on all public Round 1 events, which includes the validation and test segments. HB3's docstring still says "train only", but its coefficient comment and the parent report say all data. These runs are therefore in-sample for the forecast. A pass is a replication check of the ordering on the runner path and is not evidence of out-of-sample skill. Do not use the validation results for selection.
- Protocol: one run per candidate on train, then `--from` the same frozen bundle on validation. No parameter changes. The team plan's cap of 12 unique validation configurations is already far exceeded across the repository (86 candidates had a validation run when this was registered); these two add to that count.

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

Pending.

### Conclusion and decision

Pending.

### Interim attempts

| UTC / run / commit | Member / model / effort | What was tried | Result / error / lesson |
| --- | --- | --- | --- |
| 2026-11-07 15:30–15:48 | Padi142's session, `claude-sonnet-5-5` | Built the native simulator with Zig `cc`; checked native against Python on 5 min of HB3 | Identical result; no experiment run yet |
