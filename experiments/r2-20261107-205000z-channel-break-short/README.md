# Causal price-channel breaks with explicit short inventory

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padi142 · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T205035559040Z-2570e374d5ef](../runs/20261107T205035559040Z-2570e374d5ef/outcome.json) | r2-20261107-205000z-channel-break-short-baseline-hb5 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 9994.64 | 45488 | 1009.36 |
| [20261107T205035567126Z-1d96dd4da018](../runs/20261107T205035567126Z-1d96dd4da018/outcome.json) | r2-20261107-205000z-channel-break-short-disabled-parity | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 97133 | 4750 | 250 |
| [20261107T205035573364Z-b8279ed5bf7f](../runs/20261107T205035573364Z-b8279ed5bf7f/outcome.json) | r2-20261107-205000z-channel-break-short-baseline-r2ref | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 27174 | 10738 | 100 |
| [20261107T205035583684Z-0ca2ce7046fc](../runs/20261107T205035583684Z-0ca2ce7046fc/outcome.json) | r2-20261107-205000z-channel-break-short-baseline-vol | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 97133 | 4750 | 250 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-205000z-channel-break-short / 2 |
| Member / model / reasoning effort | Padi142 / gpt-6.1-sol / high |
| Branch | `experiments/r2-20261107-205000z-channel-break-short` |
| Created | 2026-11-07 20:50 UTC |
| Parent | [Volatility-gated HB5](../r2-20261107-202500z-hb5-vol-extension/README.md); [ordinary execution ablations](../r2-20261107-201000z-ordinary-ablations/RESULTS.md) |
| Baseline | `strategies/hybrid_mm_hb5_r2vol.py`, SHA-256 `1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c`; remeasure remotely alongside original HB5 and HB5-R2 |
| Experimental / promoted code | `strategy.py` / none |

## 1. Hypothesis declared before measurement

If a midpoint breaks below the low of an earlier trailing price channel, a bounded short inventory target can monetize continuation during volatility bursts where the parent withdraws quotes. This is a new channel-break signal and explicit inventory target, rather than the parent's volatility-only withdrawal or the separately registered path-efficiency capacity controller. The opposite-side, symmetric, contrarian and protection-only controls distinguish short exposure, generic directionality, mean reversion and simply avoiding long positions.

Success: beat the freshly measured volatility-gated baseline by both 5% and 1000 PnL, win at least 3/5 paired folds, retain at least 4/5 positive folds, total penalty no greater than baseline +500, maximum sampled fold drawdown no greater than 110% of baseline. Choose the highest aggregate satisfying every condition; within 2% prefer smaller position then longer channel. Repeat the selected candidate once without changes; exact fold results must reproduce. Passing this development criterion supports a research candidate only; no automatic active-strategy promotion or organizer submission.

Data: Round 2 public tape SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. The whole tape was previously economically explored. This suite only measures locked train `[67,3600000000)` us; no new validation/test/full replay. Method chosen before measurement: remote HTTP runner, default five expanding folds, initial training fraction 0.375, extra embargo 0. Book/FIFO reconstruct from prefix, account/orders/features reset each fold. Scores cover about [1350,3600) seconds as five reset accounts, not continuous PnL. HB25 OLS refits independently on each fold prefix with its verified feature-history/label purge contract; new channel features have no learned weights or labels. Preserve the parent's `_features` AST exactly. The channel requires complete online warmup within each scoring account.

## 2. Proposed mechanism and frozen budget

Sample market-only midpoint at most once per 100 ms. Maintain monotone channel extrema over observed samples between now minus WINDOW and now minus 250 ms. The recent 250 ms is excluded from the reference channel. No interpolation, future samples or timestamp-specific decisions. Require a full WINDOW of elapsed observed history. A downward crossing of channel low minus BREAK activates a negative target for HOLD; an upward crossing is its mirror. Continuing fresh crossings refresh the hold; when it expires ordinary parent market making resumes. No forced hold-expiry liquidation.

- `CB_DIRECTION=-1`: shorts only; `+1`: longs only; `0`: both; `CB_FADE=True`: reverse the breakout direction as a falsification control.
- `CB_ACTION=0`: exactly disabled parent; `1`: protection only (stop increasing exposure against break); `2`: target with passive quotes; `3`: same target plus IOC entry at touch, spread <=2, no slippage, 200 ms cooldown.
- Target magnitudes 25/75 lots remain within the parent's +/-100 band. A negative target permits actual negative inventory, rather than only selling existing longs. During an active target, the parent forecast IOC is disabled, and passive orders work toward the target, including while the volatility gate otherwise withdraws quotes. On state changes cancel existing passive orders. Both new channel quotes and channel IOC reserve all outstanding same-side quantities, including cancel requests and pending orders, until confirmed. Inherited emergency unwind/fill accounting remains intact. The disabled control retains the parent's original execution policy for exact parity.
- Engine: native, 5 ms latency, public depth 20, penalty-free +/-100, potential position 1000, penalty 10000/s. Fits, source snapshots and native checks belong to the remote runner records.

Frozen first-stage budget: 108 short configurations = WINDOW {1,3,10}s x BREAK {0.5,1,2} ticks x HOLD {0.25,1,3}s x TARGET {25,75} x ACTION {2,3}. An additional 18 each symmetric, long-only and contrarian-short controls use WINDOW {1,3,10}s x BREAK {0.5,1,2} x ACTION {2,3}, HOLD=1s, TARGET=75. Nine protection-only short controls use the same WINDOW/BREAK grid, HOLD=1s. Total 171 channel configurations plus 4 baselines/parity controls = 175 unique uploads / 875 scored folds. At most one unchanged winning-candidate repeat. No adaptive extra tuning. Use at most 16 concurrent uploads on the shared 32-slot service; retain all attempts, parameters, exact source hashes and raw HTTP results. No positive-PnL-only selection.

Failure modes: breakouts may reverse after crossing costs; price sampling may miss brief extrema; entering while the parent withdraws quotes may reintroduce adverse selection. Short-only gains could reflect this particular tape's drift. Five development folds on one exposed public tape do not establish private generalization or statistical significance. The parent already held shorts symmetrically; this tests conditional short targeting.

## 3. Results after running

Not run at registration. Remote access was subsequently supplied through secure input; the health endpoint confirms the registered dataset and five-fold protocol. Preserve all failures and distinguish infrastructure checks from economic measurements. Prediction accuracy is not measured separately: this is a fixed causal policy test; the contrarian policy is the signal-direction control.

### Progress

| UTC / attempt | Member / model / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07 20:50 registration | Padi142 / gpt-6.1-sol / high | Freeze mechanism, 175-configuration budget, fit recipe, risk conditions and train-only plan | not run |

| 2026-11-07 20:49–20:50 preparation repair | Padi142 / gpt-6.1-sol / high | Candidate registry rejected decimal points in generated IDs; use p separators and resume existing immutable controls | No strategies uploaded before repair; 9 unit checks pass; 175 sources/configurations now frozen |

### Baseline checkpoint, 2026-11-07 20:52 UTC

Remote native controls completed: volatility-gated HB5 97133, original HB5 9994.64, HB5-R2 27174. Disabled-overlay parity matches every exported fold metric. Baseline penalty 250, maximum sampled fold drawdown 4750. The user points to approximately 250k on the arena for this exact submitted strategy; the repo records its submission, but not that private result. Neither that reported arena score nor local continuous full-tape 232309 is mixed with the train-only five-fold totals. The 171-configuration grid starts only after this parity check. Local doctor passes after linking the preexisting hash-verified shared dataset into the isolated worktree; no local economic replay was run. GitHub CLI verification: repository private; antoninkriz currently has write access (includes read); no access changes made.

| 2026-11-07 20:52 baselines | Padi142 / gpt-6.1-sol / high | Four remote controls, exact five-fold parity, native backend and engine risk settings verified | Baseline 97133; launch frozen 171-channel grid |
