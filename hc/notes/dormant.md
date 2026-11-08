# Dormant mechanisms: pre-registration

Registered 2026-11-08 before the dormant batch starts.
Attribution: member Dominik Huml; model gpt-6.1-sol; reasoning effort medium.
Workspace /tmp/qminers-clean-round4, branch clean/round4, HEAD 5259a643fa9f7f85ee5e7e9d35a71707960732b9.
Baseline SHA-256: 9a02addf106f326a2a93847ad778714fa33e34aece0450bbef4ce80b76a0233f.

Hypothesis: one of the existing dormant quote controls or incumbent mechanism ablations can improve full-R4 paired PnL without unacceptable concentration, penalty or runtime. Each variant changes one mechanism; no interactions are tested. These are full TRAIN replays, not out-of-sample claims. The lead decides promotion; this worker only reports measurements.

## Frozen specification and code justifications

- `dm_size SIZE_K=0.5 SIZE0=0.75 SIZE_MIN=0.25`: lines 1131-1135 multiply available quote capacity by clip(0.75 + 0.5*side*raw_pred, 0.25, 1); multiplier ranges from 0.45 to 1.0 over side*pred [-0.6,+0.6], anchored to PULL_TH=0.6.
- `dm_step STEP_TH=0.3 STEP_N=1`: lines 721-729 step back one tick for adverse predictions beyond 0.3, inside the existing 0.6 pull threshold so the gate can affect surviving quotes.
- `dm_impgate IMP_TH=0.3`: lines 730-734 require side*pred >=0.3 to improve a wide-spread quote; the forecast must support paying for queue priority.
- `dm_queue QAWARE=True AHEAD_TH=200 QA_PRED_TH=0.0`: lines 615-628 and 716-720 track actual queue-ahead volume and step back one tick when >200 lots are ahead and side*pred<0; 200 equals ORDER_SIZE.
- `dm_invskew INV_SKEW=0.003`: lines 679-680 subtract 0.003*inventory from fair, giving a 0.3-tick reducing-side bias at the penalty-free +/-100 boundary.
- `dm_clip PRED_CLIP=1.0`: lines 667-669 clip raw pred to +/-1 before the FV overlay; this is above calm TAKE_TH=0.85, preserving its trigger while limiting tail magnitudes in local fair/gating/take logic (self.pred and slow stay raw).
- `dm_noimprove MAX_IMPROVE=0`: lines 705/708 and 853/860 cap quotes at the public touch rather than allowing the incumbent one-tick improvement.
- `dm_s2fair FAIR_K_S2=0.5`: lines 672-674 raise only wide-spread forecast fair weight from 0.2 to the existing spread-one weight 0.5.
- `dm_s2edges EDGE2_INC=0.9 EDGE2_RED=0.6`: lines 689-694 split incumbent wide-spread edge 0.75 by +/-0.15, charging inventory-increasing quotes more and reducing quotes less.
- `dm_entryoff ENTRY_U=0.0`: lines 700-704 disable the incumbent -0.2 reducing-side fair shift in side*pred [-0.6,-0.1) when the best quote is not at touch; isolate whether that entry delay helps R4.
- `dm_qmmoff USE_QMM_FAIR=False`: lines 659-666 remove the queue-imbalance polynomial fair adjustment (spread-one extrema +/-0.392 ticks), retaining forecast fair shifts.
- `dm_nooversub OVERSUB=False`: lines 1116-1128 reserve capacity for cancel-pending passive orders rather than immediately reusing it; TAKE_OVERSUB is unchanged and belongs to another lane.

## Candidates read but not selected under the 12-variant cap

- MAX_IMPROVE=2: alternative to the selected touch-only test; no second grid point.
- MAX_DEPTH=1/3: lines 706/709 suppress targets beyond the chosen depth (not clamp them); lower priority than testing dormant controls.
- MAX_ORDERS=3/8: line 1129 caps concurrent retained quotes per side; ORDER_SIZE=200 and ordinary capacity <=200 may make this weakly binding, so omitted.
- TRACK_AHEAD=True alone: lines 615-628 populate `ahead`; its consumers are `_ahead` under QAWARE or optional diag records (diag defaults None). Expected trading no-op alone; QAWARE enables the tracking itself.
- FILL_GUARD=False: lines 1292-1293 stop post-fill newest-passive cancellation when worst-case exposure exceeds the band; leave the guard on for this bounded screen, testing reservation with OVERSUB instead.
- CAP_EXTRA: line 1131 adds capacity beyond the inventory band; omitted because it deliberately permits extra quote exposure and can increase penalty, rather than testing reservation.
- ENTRY_ZLO/ZHI: retain the incumbent range and isolate the mechanism with ENTRY_U=0 rather than widen a grid.

## Verification and decision rule

Rule/risk/method/observable result: constant overrides must affect only registered constants; code-path review and generated-source AST/diff checks verify isolation; existing throttled full-tape harness verifies actual PnL, penalty, fills, half stability, concentration and wall ratio against the saved baseline. Never rerun baseline, never bypass shared slots. No simulator/harness edits or retained verification model.

PASS: d>0, t>=2.5 (60s blocks), both halves>0, top block<50% of d, dPenalty<1000, wall ratio<1.2.
LEAN: d>0, t>=1.5, both halves>0. FAIL otherwise. d exactly zero is a no-op. No grid widening around FAIL.
Run R3 guard for every R4 PASS/LEAN using the lead's saved r3/baseline; wait for it if missing, never create it.

Canonical measurements: hc/logs/dormant.log and hc/results.jsonl. R3 guard log: hc/logs/dormant_r3.log.

## Pre-run verification receipt

Generated-source check completed after batch generation: all 12 parse successfully, each changed constant set equals the registered override set, and replacing those assignments with baseline assignments yields an identical AST. All 12 generated metadata records name the expected baseline SHA-256. Explicit redundant values (STEP_N=1, AHEAD_TH=200, QA_PRED_TH=0.0) remain unchanged as intended. R3 baseline result, curve and wall receipt were present at the first readiness check; this worker did not generate them.

## Lead decision (07:15 UTC, claude-opus-5-5 xhigh, Dominik Huml session)
Lane cancelled on the manager thread's instruction (approved by Dominik): local optimum, dm_step FAIL, machine overloaded (load 15–23 on 14 cores). Finished rows, all **rejected** (FAIL by the pre-registered rule):
- dm_step STEP_TH=0.3: d −14,477, t −1.42
- dm_clip PRED_CLIP=1.0: d −1,998, t −1.48
- dm_invskew INV_SKEW=0.003: d −38,572, t −1.59
- dm_entryoff ENTRY_U=0.0: d −3,359, t −2.15
- dm_s2edges EDGE2_INC=0.9, EDGE2_RED=0.6: d −25,115, t −1.11
Not measured (killed or never started): dm_size, dm_impgate (partial run dir, no result), dm_queue, dm_noimprove, dm_s2fair, dm_qmmoff, dm_nooversub.
