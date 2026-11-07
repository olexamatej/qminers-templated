# r0-20261107-114338z-qi-withdrawal — QI filter

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / round / author | r0-20261107-114338z-qi-withdrawal / playground / GPT-6.1 Sol medium |
| Branch | experiments/r0-20261107-114338z-qi-withdrawal |
| Status / decision | completed / archive (economically inconclusive) |
| Parent / baseline | Frozen train-selected plan03 inventory maker hash/soft; own-off control if implementation differs. |
| Code / promoted artifact | [strategy.py](strategy.py), [QI-off](variants/off.py), [generator](batch.py) / none |

## 1. Hypotéza

QI gate improves fill quality and net PnL versus identical inventory-controlled alpha-off maker.

**Baseline:** Frozen train-selected plan03 inventory maker hash/soft; own-off control if implementation differs.

**Parameters and preregistered selection:** qty1/H90,fixed inventory policy,no price skew/IOC/OFI. QI aggregated market-only best depth. side quality=s*QI; three pooled train quantile off/add pairs Q20/Q40,Q30/Q50,Q40/Q60. Callback-weighted fit after5s; choose highest train PnL,tie first pair. Labels mid(t+5ms+h)-mid(t+5ms),h50/250/1000ms,naive zero,purge boundaries. Last causal mid at/before target.

**Success criterion:** correct private ledger, zero penalty, positive aggregate delta and positive delta in BOTH later validation blocks; trading candidate also positive net PnL vs no-trade at qty1; signal needs fill-quality evidence. Failures/sparse evidence archive; no profitability assumed.

**Data/protocol:** [split-plan.json](split-plan.json) fixes hash and40/60/80% chronological boundaries. Bundled sample provenance unknown, previously inspected aggregates; development evidence only. Common5s train warmup; validation uses entire causal prefix, zero prior trading/inventory. Standard isolated-prefix inclusive E plus EOF pending drain; not continuous-live PnL. Final80-100% NEVER run in this batch. Fit/choose only train, freeze before both validation windows; purge post-latency labels. Full file byte hash and prior known endpoints do not inspect final trading outcomes.

## 2. Čo funguje a ako to funguje

**Implemented and technically verified.** Standalone one BaseStrategy subclass, integer orders, market-only aggregated L1, private per-match inventory, pending-send/cancel/modify reservations, H90. Identical baseline/candidate5ms/20tick/100/1000/10000. Core/API verified by source and tests before economics. Source reports remain original and hashes recorded. Plans01/02 are ongoing external prerequisites: validate own equivalent or pin verified output; reuse optional. Helpers may be new/local, final strategy standalone.

Diagnostics: PnL/delta by block, maker/taker matches/volume, filled IDs versus matches, ledger parity, wait/cancel/reject, post-fill markouts with horizons/censoring, TW abs inventory/q95, drawdown sampling, penalty, terminal sweep/EOF, runtime. Signal metrics include causal label/naive predictor. Missing metrics explicitly unknown.

## 3. Výsledky po spustení

**Implementation complete; archive / economically inconclusive.** The user changed priority to functioning prototypes for new data while the existing train batch was active. That already-running batch completed; no further old-sample validation was scheduled. Validation1, validation2 and reserved final are **NOT RUN** for this QI experiment. This is a completed technical prototype with deferred economic validation, not an implementation blocker.

All six completed original CLI runs and their diagnostic replays are preserved in `runs/`; each observer matched every official result field. Own-off exactly matched the frozen plan03 comparator. All runs had zero penalty and all observed matches were maker matches. No IOC or price alpha was added. The fixed train-only rule selected pair1: off=-0.45779334500875657, add=-0.12849162011173185, q1/H90/soft25. The other two threshold losses remain available.

| Run | PnL | Delta vs off | Penalty | Fills/volume | Final I | TW abs I | Max abs I | CLI seconds | 50/250/1000ms markout |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [train-fit](runs/train-fit/result.json) | 0 | — | 0 | 0/0 | 0 | 0.00 | 0 | 7.63 | NA/NA/NA |
| [train-baseline](runs/train-baseline/result.json) | 2619 | 0.0 | 0 | 4236/4236 | -6 | 13.03 | 25 | 25.80 | 0.5788/0.6093/0.6423 |
| [train-off](runs/train-off/result.json) | 2619 | 0.0 | 0 | 4236/4236 | -6 | 13.03 | 25 | 29.34 | 0.5788/0.6093/0.6423 |
| [train-pair1](runs/train-pair1/result.json) | 1515 | -1104.0 | 0 | 1667/1667 | 7 | 11.40 | 25 | 32.40 | 0.7376/0.7873/0.7994 |
| [train-pair2](runs/train-pair2/result.json) | 978 | -1641.0 | 0 | 1115/1115 | 17 | 9.17 | 25 | 28.14 | 0.7350/0.8179/0.8640 |
| [train-pair3](runs/train-pair3/result.json) | 817 | -1802.0 | 0 | 730/730 | 2 | 9.14 | 25 | 44.03 | 0.6890/0.8068/0.8669 |

The QI gate improved train fill quality: selected pair1 post-fill markout rose from0.5788 to0.7376 ticks at50ms,0.6093 to0.7873 at250ms, and0.6423 to0.7994 at1s. However, volume fell from4236 to1667 and net PnL fell by1104. The gate avoided fills, including economically useful ones; better conditional markouts did not offset reduced participation on this development train block. This explanation is a hypothesis supported by measured coverage/volume, not a proof about future tapes. Train signal return correlation at50ms was0.2581, which did not establish a trading gain.

Selected pair1 bid/ask quote coverage was0.688/0.703 versus0.967/0.989 for off; submitted orders5246 versus6534, cancels3585 versus2309, and median ACCEPTED-to-fill wait874160 versus665028.5us. Inventory time-weighted absolute value was11.40 versus13.03; private-time q95/max24/25 and no time outside100. One-second sampled drawdown was131 versus203. EOF sweep PnL contribution was0 for all completed economic runs. Complete lifecycle/side markouts/censoring/observation-age details are in each `diagnostics.json` and [results-summary.json](results-summary.json). Quote coverage remains the declared callback-time approximation.

The economic success criterion is unmet: all train overlays underperformed; both required later QI blocks were not measured. No promotion to `strategies/`, no final-holdout access, no claim of a profitable or robust QI overlay. Positive train PnL against no-trade alone is insufficient. Sample origin remains unknown and prior aggregate inspection was disclosed.

### Reproduction and fresh data

Final standalone prototype SHA-256: `e330e562e0fa85930c71874376280354f646b88dfdb3ac934b7483c304a9cf5a` (`strategy.py` and `candidate.py` are byte-identical to selected `variants/pair1.py`). Its `ACTIVE_START_US=0` is a local configuration placeholder; the measured immutable train snapshot injects5027441us. Every run stores its actual executed snapshot/hash and explicit5ms/20tick/100/1000/10000 settings, command, source/data/lock/code identities, UTC, original metadata/result/PnL curve/stdout/stderr/status and diagnostic parity. `baseline03-selected-raw.py` preserves exact upstream source and `preparation-note.md` preserves a harmless failed textual provenance assertion. No economic run failed.

Existing completed runs can be reproduced by their `command.txt` after rebuilding their prefix files from `split-plan.json`; bulk prefixes remain local ignored logs. For **new data**, first register the new experiment and causal split manifest under the market-experiment workflow. Use a unique run ID; no run directory is overwritten. The local runner accepts the new manifest and explicitly refuses reserved final:

```bash
/home/metju/qminers-templated/.venv/bin/python experiments/r0-20261107-114338z-qi-withdrawal/research.py train experiments/r0-20261107-114338z-qi-withdrawal/no_trade.py NEW-UNIQUE-fit --plan /absolute/new-plan.json --fit
```

The manifest declares exact input path/SHA256, start/end/reserved flags and scoring protocol. Prefix cache names contain the data identity and endpoint to avoid stale reuse. The saved fit diagnostic exposes the three preregistered pooled quantile pairs. `strategy-template.py`, `thresholds.json`, `configuration.json` and `batch.py prepare --soft 25` demonstrate the explicit parameter/source-generation interface; a fresh experiment must point its threshold file at its own train-fit output and preserve all new trials. Existing `batch.py train/validate` intentionally uses fixed run IDs and refuses reruns through directory uniqueness; do not overwrite old evidence. No fresh-data measurement has been run here.

Seven focused synthetic tests pass; source static checks and import/class/size identity are recorded in [technical-checks.json](technical-checks.json). This does not assert server sandbox validation. Run technical tests without consuming market holdout data:

```bash
/home/metju/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r0-20261107-114338z-qi-withdrawal -p 'test_*.py' -v
```

### Recommendation for06/08/10

Retain the QI side gate and off ablation as reusable prototype mechanics. There is no measured QI economic contribution to promote into combined execution/queue models. On fresh data, refit only the registered training distribution, freeze baseline/inventory policy and thresholds, then measure matched later blocks and fill-quality diagnostics. Reserved final remains unavailable until explicit authorization for a frozen shortlist. No push, submission, final-selection change, or private repository/access verification was performed.

### Checkpoints

- `493e2e7`: causal diagnostic runner and no-trade source before train-distribution replay.
- `2e178b6`: standalone QI gate, tests and original immutable fit evidence.
- `e3b748c`: frozen soft25 comparator and all three threshold sources before the existing train economic batch.
- Final report/source/evidence checkpoint: root performs owned-path commit and preserves branch with `--no-ff` merge.

### Frozen parent and implementation detail

Plan03 selected soft25 on train before any validation (`0d6eac6`, raw source SHA-256 `b61ef37ac768bb4a4e4cd2c51446f488b6faa7782c64a927ce891ecb8faec7`, preserved in `baseline03-selected-raw.py`). Original alpha-off technical source is also preserved. Our baseline changes only local activation gating and the soft-cap literal; a comment differs from the selected raw source. Candidate uses identical `_allowed`, `_cancel`, `_reconcile`, private ledger and order sizes. The side gate uses `QI` on bid and `-QI` on ask. Between off/add, an existing quote follows the baseline price reconciliation but new joins are suppressed; an old quote at a changed market price is canceled as in baseline. Pending sends/cancels retain the side slot and reservation until private terminal notification. No price alpha, OFI, flow or IOC.

Train market-only pooled side-quality quantiles after5s: pair1 off=-0.45779334500875657/add=-0.12849162011173185; pair2 off=-0.27175843694493784/add=0; pair3 off=-0.12849162011173185/add=0.12849162011173185. Fit comes solely from original no-trade `train-fit` replay. Positive QI means buy pressure. Empty/crossed/unknown sides suppress both quotes. Filtering own liquidity cannot recover levels already hidden by the shared-book public cutoff.

The local observer wraps identical source on a separate exact-prefix replay and asserts every final official result field and callback inventory/cash parity, including post-EOF ledger. It asserts both H90 reservation bounds at public callbacks. Markouts use volume-weighted signed `(future public market-only mid - fill price)`, censored at window end, with a last-public-at-or-before lookup and per-side breakdown. These diagnose execution quality rather than executable liquidation. Waits run from ACCEPTED, role volume includes EOF private matches, inventory weights use private-event elapsed time, and EOF records exact executable-sweep PnL before/after drain. Quote coverage includes accepted pending-cancel exposure and is a public-callback time approximation. Signal diagnostics split spread1/>1 and QI sign, provide five fixed raw-QI buckets, return correlation, nonzero-return sign accuracy and zero-predictor MSE. No fitted price model is claimed.

Seven focused tests cover market L1 aggregation/symmetry/depth direction, own-only top, unknown side, causal horizon lookup/purge, no-trade observer integration, hysteresis/pending duplication/reservation, partial match accounting, rejected cancel retention and H90. Original organizer/source reports are read-only; their exact hashes and engine source hashes are in `source-references.json`.

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
