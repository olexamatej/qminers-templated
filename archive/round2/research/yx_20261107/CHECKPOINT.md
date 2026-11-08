# Yx — first-tranche evidence checkpoint

Checkpoint 2026-11-07T21:07:40.726921+00:00; LufyCZ / gpt-6-astra / xhigh. This records **45 main candidates + 9 controls + 8 forecast stresses + 3 early-crash batches = 65 completed evaluations / 370 folds** on remote Barbora2 allocation 50934, cn3. All use the native engine and locked Round 2 train. The whole Yx1–61 campaign is **not complete**. First allocation 45/45 is exhausted; the total campaign ceiling remains 400, with 355 unallocated. No new adaptive search or extra economic batch was launched after this surface.

Primary controls: fixed HB8 9324.23, fixed HB5 14498.87, fixed contextual HB5-R2ref 32702.87. Fold-local HB25 refit is separately labelled (9994.64). Strict HB5 (-4440) and touch-only passive maker (-19907) are isolated economic probes. Every main family has guarded comparisons against its parent and both original controls; crash is kept separate. Whole R2 was already exposed, and selected maxima are not independent confirmation.

| Method | New configurations | Economic rule passes | Conclusion |
| --- | ---: | ---: | --- |
| Fixed U mix | 4 | 1 | .75 gains 3832.67 over HB8, 4/5 pairs; still below HB5 and no plateau |
| ENTRY interval/inventory activation | 9 | 3 | Original interval with inventory >=40/70 gives +818/+1513, both 5/5; below HB5 |
| Expert warm-up/deadband | 8 | 0 | Best +4813 comes entirely from one fold; warm-up alone neutral |
| Persistence cooldown | 3 | 0 | Best +350 on losing strict probe; only 3/5 positive pairs |
| Symmetric passive ladder | 6 | 0 | Best +3162 on losing no-alpha probe; only 2/5, 41% less volume |
| Edge-sensitive IOC sizing | 12 | 0 | Every configuration loses all five paired folds on its strict controller |
| Existing clipped skill gain | 3 | 0 | All three timescales reduce aggregate and increase penalty |

These are development-grid findings, not a new winning market maker. There is no promotion, composition, active-strategy change, push or submission from this campaign. No new candidate here exceeds both original HB5 and the contextual stronger reference. Unavailable markout/queue/regime diagnostics limit the explanation; final expert weights do not supply a complete switch-time history.

Raw per-family surfaces and all attempt identities: [main CSV](main-surface.csv), [controls](controls-surface.csv), [forecast stresses](stress-surface.csv), [early crash](crash-surface.csv), [compact metrics/params/runtime](surface.json), [guarded comparisons](comparisons), [method ranking](ranking.json). All original requests, source snapshots, fit/result/metadata/PnL and execution sidecars live in experiments/runs, not in a duplicated archive under a report. [summarize.py](summarize.py) verifies their hashes and derives the comparison. Remote source identity, prior evidence and failed preflight are in [audit.json](audit.json); [control parity](control-parity.json) preserves exact invariants.

Validation: 65 local native regression tests, 6 Python-reference tests, 27 remote native preflight tests. No failed/timed-out economic run. One earlier remote import preflight failed before allocating a run and remains [recorded](remote-preflight-failure.log). Fixed native runs restore the warm cache; actual cold compilation and single-CPU deployment cost were not measured. Evaluator wall time 8.38–32.09s, maximum worker RSS 830172 KiB; concurrent worker totals are not a single strategy memory measurement. Observer off/on parity is exact, while a single concurrent timing pair cannot establish a stable overhead estimate.

## Coverage derived from this checkpoint's evidence

This is a dated report snapshot, not a live status register. runtime.json owns live campaign state and catalog generates the live views. Every untouched row is explicit; draft reports do not count as tested methods.

| Task / coverage | Checkpoint evidence and limit |
| --- | --- |
| [Yx1 / audit](../../experiments/r2-20261107-204823z-yx1-audit/README.md) | audit/reuse completed; ZB8x overlap unresolved |
| [Yx2 / infra](../../experiments/r2-20261107-204823z-yx2-measurement-contract/README.md) | measurement extension verified; broader telemetry incomplete |
| [Yx3 / A1](../../experiments/r2-20261107-204823z-yx3-early-crash/README.md) | diagnostic measured; 3 controls, no cascade, no continuous crash claim |
| [Yx4 / A2](../../experiments/r2-20261107-204823z-yx4-regime-attribution/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx5 / A3](../../experiments/r2-20261107-204823z-yx5-forecast-scale/README.md) | 8 forecast stresses measured; no promotion |
| [Yx6 / A3](../../experiments/r2-20261107-204823z-yx6-execution-stress/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx7 / B1](../../experiments/r2-20261107-204823z-yx7-vol-hurdle/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx8 / B1](../../experiments/r2-20261107-204823z-yx8-forecast-hurdle/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx9 / B1](../../experiments/r2-20261107-204823z-yx9-hybrid-hurdle/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx10 / B2](../../experiments/r2-20261107-204823z-yx10-logistic-takes/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx11 / B2](../../experiments/r2-20261107-204823z-yx11-quantile-takes/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx12 / B2](../../experiments/r2-20261107-204823z-yx12-distribution-table/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx13 / B3](../../experiments/r2-20261107-204823z-yx13-edge-sizing/README.md) | refuted within tested grid under the preregistered economic criterion |
| [Yx14 / B3](../../experiments/r2-20261107-204823z-yx14-confidence-sizing/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx15 / B4](../../experiments/r2-20261107-204823z-yx15-deep-ioc/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx16 / B5](../../experiments/r2-20261107-204823z-yx16-persistence-cooldown/README.md) | inconclusive mechanism: some PnL gains, no configuration passes the full preregistered criterion |
| [Yx17 / B5](../../experiments/r2-20261107-204823z-yx17-freshness/README.md) | reuse exact I-TIME; remaining grid not evaluated |
| [Yx18 / B6](../../experiments/r2-20261107-204823z-yx18-pending-risk/README.md) | reuse negative Zx3 pending-risk result; new alternatives not evaluated |
| [Yx19 / C1](../../experiments/r2-20261107-204823z-yx19-feature-ablation/README.md) | reuse audited 130-input contract; feature-group fits not evaluated |
| [Yx20 / C2](../../experiments/r2-20261107-204823z-yx20-fixed-u-mix/README.md) | supported in this development grid |
| [Yx21 / C2](../../experiments/r2-20261107-204823z-yx21-adaptive-blend/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx22 / C3](../../experiments/r2-20261107-204823z-yx22-skill-gain/README.md) | refuted within tested grid under the preregistered economic criterion |
| [Yx23 / C3](../../experiments/r2-20261107-204823z-yx23-robust-gain/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx24 / C4](../../experiments/r2-20261107-204823z-yx24-three-experts/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx25 / C5](../../experiments/r2-20261107-204823z-yx25-expert-warmup/README.md) | inconclusive mechanism: some PnL gains, no configuration passes the full preregistered criterion |
| [Yx26 / C6](../../experiments/r2-20261107-204823z-yx26-robust-target/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx27 / C7](../../experiments/r2-20261107-204823z-yx27-rolling-refit/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx28 / C7](../../experiments/r2-20261107-204823z-yx28-recursive-fit/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx29 / D1](../../experiments/r2-20261107-204823z-yx29-conditional-fair/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx30 / D2](../../experiments/r2-20261107-204823z-yx30-toxic-l2/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx31 / D3](../../experiments/r2-20261107-204823z-yx31-entry-interval/README.md) | supported in this development grid |
| [Yx32 / D3](../../experiments/r2-20261107-204823z-yx32-entry-shift/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx33 / D4](../../experiments/r2-20261107-204823z-yx33-passive-ladder/README.md) | inconclusive mechanism: some PnL gains, no configuration passes the full preregistered criterion |
| [Yx34 / D4](../../experiments/r2-20261107-204823z-yx34-asymmetric-ladder/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx35 / D5](../../experiments/r2-20261107-204823z-yx35-conditional-capacity/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx36 / D5](../../experiments/r2-20261107-204823z-yx36-inventory-target/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx37 / D6](../../experiments/r2-20261107-204823z-yx37-conditional-unwind/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx38 / E1](../../experiments/r2-20261107-204823z-yx38-online-hurdle/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx39 / E1](../../experiments/r2-20261107-204823z-yx39-bandit/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx40 / E2](../../experiments/r2-20261107-204823z-yx40-disagreement-gate/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx41 / E3](../../experiments/r2-20261107-204823z-yx41-uncertainty/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx42 / E4](../../experiments/r2-20261107-204823z-yx42-policy-scheduler/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx43 / F1](../../experiments/r2-20261107-204823z-yx43-snapshot-integrity/README.md) | mechanical integrity supported; economic benefit not evaluated |
| [Yx44 / F1](../../experiments/r2-20261107-204823z-yx44-snapshot-augmentation/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx45 / F2](../../experiments/r2-20261107-204823z-yx45-volume-augmentation/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx46 / F2](../../experiments/r2-20261107-204823z-yx46-path-time-augmentation/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx47 / F3](../../experiments/r2-20261107-204823z-yx47-event-tape-integrity/README.md) | native fixtures supported; R2 strategy stress not evaluated |
| [Yx48 / F3](../../experiments/r2-20261107-204823z-yx48-event-block-bootstrap/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx49 / F3](../../experiments/r2-20261107-204823z-yx49-queue-reactive-generator/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx50 / F4](../../experiments/r2-20261107-204823z-yx50-directional-stresses/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx51 / F4](../../experiments/r2-20261107-204823z-yx51-liquidity-stresses/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx52 / F4](../../experiments/r2-20261107-204823z-yx52-regime-transitions/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx53 / F5](../../experiments/r2-20261107-204823z-yx53-generator-fidelity/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx54 / F5/F7](../../experiments/r2-20261107-204823z-yx54-synthetic-ranking/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx55 / F6](../../experiments/r2-20261107-204823z-yx55-synthetic-training/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx56 / F7](../../experiments/r2-20261107-204823z-yx56-synthetic-confirmation/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx57 / F8](../../experiments/r2-20261107-204823z-yx57-reactive-agents/README.md) | not evaluated; no concrete implementation/fit recipe measured in this first allocation |
| [Yx58 / F verdict](../../experiments/r2-20261107-204823z-yx58-synthetic-verdict/README.md) | partial six-question verdict; economic answers unknown |
| [Yx59 / ranking](../../experiments/r2-20261107-204823z-yx59-method-ranking/README.md) | first-tranche method ranking only |
| [Yx60 / G](../../experiments/r2-20261107-204823z-yx60-composition/README.md) | not evaluated; composition optional after broader independent evidence |
| [Yx61 / artifact](../../experiments/r2-20261107-204823z-yx61-frozen-artifact/README.md) | no new finalist; existing active strategies preserved |

## Synthetic questions

At this checkpoint the six required synthetic questions have these answers:

1. Does existing augmentation improve real OOS? **Unknown**: no fold-local augmentation fit/real score was run.
2. Which transformations should be developed? Mirror/translation pass their current mechanical contracts; duplication-only/reweighting controls and real chronological economics are still required before prioritising them. Volume/path/time changes remain unimplemented here.
3. Can we create replay-compatible alternative tapes? Existing morphed tapes pass native lifecycle fixtures. They reuse historical paths; a new independent queue-reactive generator is not established.
4. Does synthetic ranking predict real robustness? **Unknown**: no matched synthetic-versus-real ranking experiment.
5. Training, testing, both or neither? Mechanical testing is supported by fixtures; economic robustness testing and training benefit remain unconfirmed. This is a limited current scope, not a final F verdict.
6. What must be rejected and why? Treating snapshot rows as an order-ID event tape, concatenating unrelated live books, reusing old labels after time/path changes, and calling transformed R2 data an independent real market violate the checked representation/evaluation contracts. No unmeasured generator is rejected on fictitious PnL.

## Remaining work and limits

Phase 1 still needs causal regime attribution (reuse the concurrent Zx4 diagnostic where applicable), a verified cascade artifact if available, missing fill/queue/markout metrics, and execution/synthetic stresses. Next broad screens require the prefix-fitted hurdle/feature contracts and new model adapters; no full-train shortcut is acceptable. Remaining B/C/D/E/F families keep their initial untested status. Freshness I-TIME, Zx3 risk and current generator mechanics should be reused instead of renamed reruns. No statement is made about future Round 3/4.

Keep the existing baseline. The two supported mechanisms can be candidates for later independent transfer/interaction work, but this partial broad map does not justify a forced combined winner. Final artifact/deployment compliance and frozen confirmation are not established by this checkpoint.

Integration addendum: [main verification](integration-check.json) records 65 passing merged regression tests, four forecast-observer tests and an exact combined-observer native fixture. Concurrent [Zx4](../../experiments/r2-20261107-205019z-zx4-forecast-scale/README.md) now supplies original-HB8 forecast diagnostics; it was completed after this grid was frozen and is not a missing Yx candidate sidecar. Reuse its mechanism evidence without mixing source identities or calling its sampled mid-move labels net fill markouts.
