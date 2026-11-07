# Calm-regime take-profit exits for the insert-fair maker-taker

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padi142 · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T213137426670Z-eed36d1c9e7e](../runs/20261107T213137426670Z-eed36d1c9e7e/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-baseline-vol | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 173027 | 3311 | 250 |
| [20261107T213137429358Z-8fa4ae5135f0](../runs/20261107T213137429358Z-8fa4ae5135f0/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-parent-plain | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 171682 | 3311 | 250 |
| [20261107T213137453253Z-88364fb96fff](../runs/20261107T213137453253Z-88364fb96fff/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k1-t500-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 159842 | 2991 | 207.71 |
| [20261107T213137475226Z-09044c49d904](../runs/20261107T213137475226Z-09044c49d904/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k1-t3000-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 160806 | 2991 | 257.71 |
| [20261107T213137512334Z-f31d552edd70](../runs/20261107T213137512334Z-f31d552edd70/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k1-t500-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 99141.3 | 4925 | 207.71 |
| [20261107T213137513322Z-f270b2ed6125](../runs/20261107T213137513322Z-f270b2ed6125/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k1-t1000-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 93281.3 | 4320 | 257.71 |
| [20261107T213137519311Z-67bc74715108](../runs/20261107T213137519311Z-67bc74715108/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-disabled-parity | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 173027 | 3311 | 250 |
| [20261107T213137593724Z-496578d5e925](../runs/20261107T213137593724Z-496578d5e925/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k1-t1000-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 158961 | 2991 | 257.71 |
| [20261107T213155940330Z-f2e12ef3ad06](../runs/20261107T213155940330Z-f2e12ef3ad06/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k1-t10000-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 155754 | 2811 | 257.71 |
| [20261107T213155940710Z-24312e00fc2c](../runs/20261107T213155940710Z-24312e00fc2c/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k2-t1000-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 123218 | 2971 | 200 |
| [20261107T213155941901Z-9a732c03e7bc](../runs/20261107T213155941901Z-9a732c03e7bc/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k2-t500-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 166273 | 2971 | 200 |
| [20261107T213155942858Z-f5ce835bb730](../runs/20261107T213155942858Z-f5ce835bb730/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k2-t1000-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 163941 | 2971 | 200 |
| [20261107T213155944731Z-e1a8a1a94b1f](../runs/20261107T213155944731Z-e1a8a1a94b1f/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k2-t500-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 130671 | 2971 | 200 |
| [20261107T213155945905Z-664aa467a1e2](../runs/20261107T213155945905Z-664aa467a1e2/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k2-t3000-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 161666 | 2971 | 150 |
| [20261107T213155947636Z-c413148bd9ee](../runs/20261107T213155947636Z-c413148bd9ee/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k1-t3000-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 94927.3 | 4320 | 257.71 |
| [20261107T213155960184Z-239dd088cfd9](../runs/20261107T213155960184Z-239dd088cfd9/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k1-t10000-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 88486.3 | 4320 | 257.71 |
| [20261107T213216641258Z-855a24931850](../runs/20261107T213216641258Z-855a24931850/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k2-t10000-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 105495 | 3251 | 150 |
| [20261107T213216654649Z-c6d43bd672e4](../runs/20261107T213216654649Z-c6d43bd672e4/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k2-t10000-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 149970 | 3251 | 150 |
| [20261107T213216661165Z-aed10c54faba](../runs/20261107T213216661165Z-aed10c54faba/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k3-t500-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 163921 | 3311 | 200 |
| [20261107T213216662124Z-92c78cf2b0ae](../runs/20261107T213216662124Z-92c78cf2b0ae/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k2-t3000-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 118232 | 2971 | 150 |
| [20261107T213216664323Z-d2fc6b8e9573](../runs/20261107T213216664323Z-d2fc6b8e9573/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k3-t1000-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 158978 | 3311 | 200 |
| [20261107T213216750989Z-ceb8739214e3](../runs/20261107T213216750989Z-ceb8739214e3/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k3-t1000-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 128552 | 3311 | 200 |
| [20261107T213216770310Z-411a4ed8e722](../runs/20261107T213216770310Z-411a4ed8e722/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k3-t3000-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 151584 | 3311 | 50 |
| [20261107T213216770589Z-dc13a4526261](../runs/20261107T213216770589Z-dc13a4526261/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k3-t500-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 141221 | 3311 | 200 |
| [20261107T213236488089Z-d75880778637](../runs/20261107T213236488089Z-d75880778637/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k3-t10000-s0 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 129823 | 3408 | 100 |
| [20261107T213236505993Z-f075882329ff](../runs/20261107T213236505993Z-f075882329ff/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k3-t3000-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 116802 | 3311 | 50 |
| [20261107T213236583770Z-8d665529284f](../runs/20261107T213236583770Z-8d665529284f/outcome.json) | r2-20261107-213000z-ifj-calm-take-profit-k3-t10000-s1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 86478 | 3408 | 100 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-213000z-ifj-calm-take-profit / 2 |
| Team member / model / reasoning effort | Padi142 / claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-213000z-ifj-calm-take-profit` |
| Created | 2026-11-07 21:30 UTC |
| Parent | LufyCZ's [insert-fair jump MM](../r2-20261107-205200z-insert-fair-jump-mm/README.md), branch `origin/experiments/r2-20261107-205200z-insert-fair-jump-mm` at `12ac1e59`. Its `strategy.py` has SHA-256 `e5e5fe02…058b` and is byte-identical to the Round 2 submission. Runner WF 171682; with `TAKE_SLIP_TH 1.5` it reaches 173027, the best runner result to date |
| Baseline | parent `strategy.py` + `TAKE_SLIP_TH = 1.5` (`ifj-best`), remeasured on the same runner; plain parent as context; disabled-flag copy for parity |
| Related | [sweep continuation](../r2-20261107-211300z-sweep-continuation/README.md) (archived; lesson: measure fill economics before designing an overlay) |

## 1. Hypothesis (written before any PnL measurement of the new mechanism)

**If** each take filled outside the volatility gate is followed by a passive reducing limit order `TP_K` ticks beyond its fill price, alive for `TP_US`, **then** walk-forward PnL beats `ifj-best`, **because** calm-regime forecast edge peaks within seconds and then fades, while volatile-regime moves trend (so gated takes must keep running).

Diagnostics come from a local Python-engine replay of the parent (e5e5fe02) on the five walk-forward scored windows `[1350, 3600) s`, cold start each ([diagnostics/](diagnostics/)). That reproduces the runner's fold PnL exactly: 31793, 51006, 40462, 23242, 25179 = 171682. **These windows are the benchmark's scored windows, so this evidence is not independent of the benchmark.** It is development evidence on train, used to choose the mechanism; the parent coefficients are out-of-sample there (fit on [0, 1350) s).

- PnL decomposition per fold ([decomp.py](diagnostics/decomp.py)): takes pay the spread (instantaneous edge −72k) and earn it back as carry while gated (+95k). Calm-regime carry is negative in all five folds (−18k total). Passive quote edge is +152k.
- Forecast edge vs horizon ([horizon.py](diagnostics/horizon.py)), calm callbacks with |pred| 0.6–0.9: E[sign·Δmid] +0.70 / +1.12 / +1.35 / +0.85 / +0.18 at 0.5 / 5 / 15 / 30 / 60 s.
- Take-profit proxy ([tp.py](diagnostics/tp.py)): a TP is counted as filled once the mid exceeds `px + sign·(k + 0.5)`; otherwise the 30 s hold markout is used.
  - Ungated takes: k 2 / 1 s gives +1.35 per lot and k 3 / 3 s gives +1.35, against +1.05 for holding.
  - Gated takes: every k/W loses, −1.65 to −3.09 against +1.65 for holding. Hence the scope control.
- Caveats: the proxy ignores the parent's own exits and queue position, and it double-counts nothing it cannot see. The simulator decides.

Success criterion (same hurdle as recent campaigns): aggregate ≥ max(1.05 × baseline, baseline + 1000), ≥3/5 paired fold wins, ≥4/5 positive folds, penalty ≤ baseline + 500, max fold sampled drawdown ≤ 1.10 × baseline. Select the maximum PnL among passing configurations; within 2 % prefer larger `TP_K`, then shorter `TP_US`. Repeat the selected upload once.

Protocol: remote runner, unchanged `expanding-walk-forward-v1`, 5 folds, initial fraction 0.375, train `[67, 3600000000)` µs, dataset `88ff641e…f9f4`. The parent has no FEATS contract, so the runner resolves `fixed` with the literal [0, 1350) s coefficients. No validation/test/full-tape run and no submission.

## 2. Mechanism (proposed, unverified)

- After a fill of a `_TAKE` order while `gated` is false (`TP_SCOPE = 0`), or for any take (`TP_SCOPE = 1`, control), send a LIMIT on the opposite side at `fill_price + sign·TP_K` for the filled quantity, kind `_TP`.
- Normal quoting/cancel logic ignores `_TP` orders, but `_side`, `_take` and `_guard` count them as same-side exposure, unchanged from the parent's handling of non-quote kinds.
- A TP is cancelled when its age exceeds `TP_US`, or when it would no longer reduce |inventory|.
- `TP_K = 0` disables the mechanism exactly.

Frozen grid (24): `TP_K` {1, 2, 3} × `TP_US` {0.5, 1, 3, 10 s} × `TP_SCOPE` {0, 1}, plus `ifj-best`, plain parent and disabled parity = 27 uploads. Stage 2 is at most 12 configurations around a stage-1 leader, run only if a configuration beats the baseline.

## 3. Results

**Decision: archive.** All 27 remote evaluations completed natively with the identical plan. Baseline `ifj-best` **173027** (31808, 52505, 40641, 23242, 24831; penalty 250; max DD 3311); the plain parent is 171682, and the disabled copy equals the baseline on every fold. **0/24 TP configurations beat the baseline.** [Full table](RESULTS.md) and [results.json](results.json); the control rows `baseline-vol` (= `ifj-best`) and `disabled-parity` also appear in the table.

- Ungated-only scope (`s0`): best k2 / 0.5 s at 166273 (−6754, 1/5 wins). Every other setting is −9k to −43k, and longer lifetimes and larger k are worse.
- All-takes scope (`s1`): −32k to −87k. This is consistent with the diagnostic that gated moves trend, so gated takes must not be exited early.

Interpretation (hypothesis): the take-profit proxy treated a TP fill as the end of the trade. In the strategy, the forecast is still aligned after the exit, so the next callbacks re-take the position at a worse price and pay the spread again. The parent's own exits (touch quotes, opposite takes) already monetize calm edge. Lukas's execution policy appears to sit at a genuine local optimum; together with [sweep continuation](../r2-20261107-211300z-sweep-continuation/README.md), two overlays failed for the same reason, because entries and exits are coupled through the forecast.

Reusable: the [diagnostics/](diagnostics/) attribution tools (exact local reproduction of runner folds, PnL = fill edge + regime carry decomposition, horizon profile). Stage 2 was not run, since no configuration beat the baseline. No promotion and no submission.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:30 / registration | Padi142 / claude-opus-5-5 / high | Parent attribution diagnostics on WF windows; register TP hypothesis, grid, criterion | not run |
| 2026-11-07 21:40 / implementation + smoke | Padi142 / claude-opus-5-5 / high | [strategy.py](strategy.py) TP flags on the [parent copy](parent_strategy.py); prefix [600, 900) s smoke ([parity_smoke.py](diagnostics/parity_smoke.py)); 27 candidates by [prepare.py](prepare.py). The baseline upload is named `baseline-vol` for shared tooling and is `ifj-best` | Disabled copy equals parent exactly (15032). Smoke, not the benchmark: k2/1 s 13226, k3/3 s 10052, k2/1 s all-scope 13167, again an early negative sign; suspected re-take churn after TP exits |
| 2026-11-07 21:31–21:33 / grid | Padi142 / claude-opus-5-5 / high | 24 TP configs + 3 controls on the remote runner | 27/27 completed; parity exact; 0/24 beat 173027 (best −6754); archive |
