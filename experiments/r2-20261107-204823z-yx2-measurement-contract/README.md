# Yx2 — measurement-contract — nepotvrdené

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Stav práce přebíráme z [evidence kampaně](../../research/yx_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](../../research/yx_20261107/queue.json) |
| Měření | [Hotovo](../../research/yx_20261107/surface.json) |
| Vyhodnocení | [Běží](../../research/yx_20261107/CHECKPOINT.md) |
| Začlenění | [Začleněno](../../research/yx_20261107/CHECKPOINT.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T205633829843Z-da36bc2021a1](../runs/20261107T205633829843Z-da36bc2021a1/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-hb5 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 14498.9 | 42910 | 545.13 |
| [20261107T205633830088Z-505de24686ba](../runs/20261107T205633830088Z-505de24686ba/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-hb8-copy | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 9324.23 | 41813 | 437.77 |
| [20261107T205633831860Z-3f964c04c523](../runs/20261107T205633831860Z-3f964c04c523/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-hb8-off | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 9324.23 | 41813 | 437.77 |
| [20261107T205633856166Z-afaa45400868](../runs/20261107T205633856166Z-afaa45400868/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 9324.23 | 41813 | 437.77 |
| [20261107T205644657768Z-cc76d80d250d](../runs/20261107T205644657768Z-cc76d80d250d/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-hb5-copy | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 14498.9 | 42910 | 545.13 |
| [20261107T205654439755Z-8f58700c1361](../runs/20261107T205654439755Z-8f58700c1361/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-hb5-auto | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 9994.64 | 45488 | 1009.36 |
| [20261107T205654440094Z-3bda2454b899](../runs/20261107T205654440094Z-3bda2454b899/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-hb5-r2ref | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 32702.9 | 15795 | 395.13 |
| [20261107T205654440473Z-00eb8c0d2f65](../runs/20261107T205654440473Z-00eb8c0d2f65/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-hb5-strict | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -4440 | 43588 | 0 |
| [20261107T212646098963Z-4a88f933b710](../runs/20261107T212646098963Z-4a88f933b710/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-T2-hb5 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 14498.9 | 42910 | 545.13 |
| [20261107T212646099186Z-a05f3a3f6af6](../runs/20261107T212646099186Z-a05f3a3f6af6/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-T2-hb8 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 9324.23 | 41813 | 437.77 |
| [20261107T212646124010Z-9591332bf28c](../runs/20261107T212646124010Z-9591332bf28c/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-T2-hb5-r2ref | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 32702.9 | 15795 | 395.13 |
| [20261107T212646150059Z-02acc9500bb0](../runs/20261107T212646150059Z-02acc9500bb0/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-T2-hb5-strict | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -4440 | 43588 | 0 |
| [20261107T212657651617Z-5d66c0838038](../runs/20261107T212657651617Z-5d66c0838038/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-T2-policy | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -4440 | 43588 | 0 |
| [20261107T212657654645Z-9a9131342a1d](../runs/20261107T212657654645Z-9a9131342a1d/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-T2-ladder | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -16745 | 32382 | 0 |
| [20261107T212657857799Z-6748e4517a57](../runs/20261107T212657857799Z-6748e4517a57/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-T2-ladder-copy | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | -16745 | 32382 | 0 |
| [20261107T212706244149Z-096c3445ed79](../runs/20261107T212706244149Z-096c3445ed79/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-T2-static-50 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 17602 | 19486 | 0 |
| [20261107T212707648870Z-2aae9b53e1be](../runs/20261107T212707648870Z-2aae9b53e1be/outcome.json) | r2-20261107-204823z-yx2-measurement-contract-T2-static-75 | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train / walk-forward | Dokončeno | 8118 | 31681 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204823z-yx2-measurement-contract / 2 |
| Member / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Created | 2026-11-07T20:48:23.639021+00:00 |
| Branch | experiments/r2-20261107-204823z-yx2-measurement-contract (shared first-tranche implementation; each family keeps its own immutable identity) |
| Parent / scope | [Campaign contract](../../research/yx_20261107/README.md); HB5/HB8 are controls, independent probe where stated |

## 1. Hypothesis

Compact measurement preserves actions and PnL while separating order-type activity.

Round 2 locked train [67,3600000000) us; SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Primary benchmark: experiment.py run, five expanding folds, initial .375, zero extra embargo, fresh account/orders/online state per fold; market/FIFO reconstructed from original prefix without strategy. Fixed original R1 models use --fit fixed --model-available-us 67, justified by HB8 import/Zx1 and HB5 source provenance; no offline coefficient-OOS claim. Explicit HB5 auto control alone uses fold-local HB25 OLS, complete information intervals, 60s nominal history and +1.005s target endpoint. Scoring resets are not continuous deployment. All of R2 was previously exposed; this task opens no validation/test/full tape. Remote native runner only for economic measurements. One thread per numeric library, 900s candidate deadline. Default improvement criterion: >=1% aggregate PnL, >=4/5 positive paired deltas, no larger penalty or worse worst-fold PnL vs declared parent; drawdown deterioration >5% is a disclosed tradeoff. No active promotion, push or submission is authorized. A maximum selected on this public development grid is not an independent confirmation.

## 2. Mechanism and declared design

Proposed, unverified. Extend existing ExecutionObserver only; parity off/on and remote source/environment-compatible HB5, HB8 and isolated-carrier controls.

Main new candidate allocation: 0; controls and stress/crash batches separately budgeted in the existing campaign runtime. Every error and timeout remains evidence. Unsupported metrics are unavailable, never zero. All immutable candidate settings must be published before measurement.

## 3. Actual results

Not run at registration. Decision pending; no family-wide conclusion is implied by one configuration. Source/environment/data/plan hashes and exact fit are owned by runner records. See runtime.json for live workflow state; generated catalog is the only status view.

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07T20:48:23.639021+00:00 / registration | LufyCZ / gpt-6-astra / xhigh | Reserve user ID and freeze stated scope | not run |

### Remote measurement contract verified — 2026-11-07T21:07:40.726921+00:00

Nine controls, all completed. Unchanged fixed HB8/HB5 reproduce 9324.23 / 14498.87. HB5 auto is explicitly a different fold-local HB25 fit and gives 9994.64. Strict HB5 probe is -4440; passive touch probe -19907. The contextual fixed HB5-R2 reference is 32702.87. No control was replaced after seeing results.

[Control parity](../../research/yx_20261107/control-parity.json) verifies exact SimulationResult/PnL-curve equality off/on for HB8, and exact action/private digests for both default probe copies. All 65 runs' sidecar filled lots equal engine traded volume in all 370 folds. [Every source and output hash was verified by summarize.py](../../research/yx_20261107/summarize.py). Archive SHA-256: 1190d7a0d80d2f9601890304bd366acf08aa62234f79d43fda66d90b1cbff403.

HB8 off/on evaluator wall time 19.077434/19.075083s; elapsed launcher time 20.376664/20.381476s. Difference is below 0.02%, from one concurrent pair, so this does not establish zero overhead or an improvement. Native restore used a warm source-keyed cache; no cold build cost or single-CPU deployment claim. Full observed evaluator range is 8.38–32.09s; maximum worker RSS 830172 KiB is a worker process high-water mark, not total concurrent batch memory.

Local corrected native regression suite: 65 passed. Python-reference checks: 6 passed. Remote native preflight: 27 passed and doctor ready. Original discovery-path mistakes and the preflight import failure are retained in audit.json; zero economic attempts were lost. Optional observer keeps its existing flag; no engine or active-strategy modification. Full queue state, matured markouts, forecast curves and callback mean/p95 remain unavailable. Yx2's broader diagnostic scope is therefore only partially complete.

### Planned revision2: remaining compact execution diagnostics

Compact observer telemetry preserves action/private traces and PnL while correctly measuring actual fill role, FIFO queue state and pending exposure. Technical hypothesis only. Read current engine._trades[-1] synchronously at its private fill callback (trade is appended before notify), and the same native/Python price-level FIFO before the completed maker is removed. Market-only ahead/behind use exact ID and remaining quantities; takers have no resting queue position. Keep submission type separate from maker/taker. Pending cancels reserve remaining until ack; rejected modify retains live quantity. Integrate inventory occupancy and pending-cancel lots over score timestamps, not prefix warmup. Time public strategy callbacks and sample every100th duration for p95; report sample count and measurement scope. Net fill markout remains sign*(market-only mid(fill+1s)-fill price), no second spread deduction, immutable EOF exclusion. Report prior-public-mid fill edge with its stale-mid limitation, not guaranteed captured spread. Terminal liquidation adjustment is an accounting valuation bridge, not an actual fill or causal sleeve profit. Engine read-only observer; no engine/order policy changes.

Native/reference mechanical role/queue/cancel/modify/time-accounting checks pass; full existing evaluator and observer parity tests retain exact action/private digests and PnL. Quantify wall overhead on fresh matched controls before economic interpretation. No PnL improvement claim or new public grid in this technical revision.

Registered 2026-11-07T21:56:52.578783+00:00 by LufyCZ / gpt-6-astra / xhigh. Not implemented or measured at this registration. Existing tranche evidence remains unchanged.
