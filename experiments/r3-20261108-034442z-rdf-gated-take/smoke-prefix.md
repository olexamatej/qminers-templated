# RDF / CRX smoke validation

Only `/tmp/qm_smoke/r3_prefix400k.csv` replayed, with native simulator, 5 ms latency, depth 20, position band 100, potential cap 1000, and penalty 10000/s. No fitting, tuning, walk-forward, validation/test access, or promotion.

| Run | Parameters | PnL | Fills | Lots | Penalty |
|---|---|---:|---:|---:|---:|
| parent | defaults | 73982.05 | 1371 | 165190 | 314.95 |
| rdf_off | defaults | 73982.05 | 1371 | 165190 | 314.95 |
| crx_off | defaults | 73982.05 | 1371 | 165190 | 314.95 |
| rdf_plus | RDF_W_TAKE=0.25 | 74892.05 | 1366 | 163798 | 314.95 |
| rdf_minus | RDF_W_TAKE=-0.25 | 75420.05 | 1363 | 163656 | 314.95 |
| rdf_delay | RDF_W_TAKE=0.25, RDF_DELAY_US=2000000 | 74396.05 | 1367 | 164366 | 314.95 |
| crx_on | CRX_MODE=1 | 56041.05 | 1651 | 175330 | 314.95 |
| crx_old | CRX_MODE=1, CRX_SIG=1, S_IN=0.5, S_OUT=0.1 | 69961.05 | 1568 | 173042 | 314.95 |
| crx_hold | CRX_MODE=1, CRX_HOLD=1 | 72564.05 | 1346 | 156434 | 314.95 |

Both disabled variants match every parent result field and the complete ordered action hash:

`a1af1165654af4b46ce0fa8c3ba06ac5985cfc530257560261d60681bf128bc0` (10,291 actions, including timestamps, sends, cancels, and modifications).

## RDF diagnostics

Pairs below are **bid / ask**. Counters are lifetime totals; resets clear feature history and open episodes, not diagnostics. Depletions count trade-kind events only. Refills count only open episodes. Added/removed count eligible gated threshold decisions, not executed orders.

| Run | Depletions B/A | Refills B/A | Acceptances B/A | Timeouts B/A | Refill latency sum, microseconds B/A | Added / removed | Nonzero / valid callbacks | RDF min / max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| rdf_plus | 610 / 589 | 163 / 147 | 414 / 416 | 9 / 7 | 10812160 / 10596084 | 339 / 241 | 166660 / 399911 | -1.249974 / 1.249648 |
| rdf_minus | 609 / 590 | 161 / 146 | 415 / 418 | 9 / 7 | 10502590 / 10717161 | 161 / 421 | 166317 / 399911 | -1.249974 / 1.249648 |
| rdf_delay | 608 / 593 | 162 / 149 | 413 / 418 | 9 / 7 | 10653230 / 10527358 | 251 / 383 | 166732 / 399911 | -1.249974 / 1.249648 |
| crx_on | 646 / 611 | 189 / 159 | 416 / 425 | 8 / 7 | 12267404 / 10838650 | 0 / 0 | 169303 / 399911 | -1.249974 / 1.249648 |
| crx_old | 610 / 603 | 163 / 156 | 410 / 419 | 8 / 6 | 10634219 / 11623441 | 0 / 0 | 167693 / 399911 | -1.249974 / 1.249648 |
| crx_hold | 623 / 596 | 171 / 146 | 414 / 422 | 8 / 7 | 11266776 / 9451645 | 0 / 0 | 167153 / 399911 | -1.249974 / 1.249648 |

Positive RDF: 1,199 trade depletions over approximately 1,011 seconds (1.19/s); refill means 66.33 ms bid and 72.08 ms ask. The majority of episodes end in acceptance. This stricter trade-depletion count need not match the design’s several-per-second general refill frequency.

## CRX diagnostics

Flatten counts are controller exits by reason, including HOLD transitions that intentionally send no flatten IOC. Initial FLAT may also close inventory inherited at gate entry. Exhaustion and timeout override flips; persistent strong opposite signals wait for a direct flip, while weaker exit signals flatten immediately.

| Run | Entries | Flips | Exit: s_out | Exit: exhaustion | Exit: timeout | Gated callbacks | CRX IOCs |
|---|---:|---:|---:|---:|---:|---:|---:|
| crx_on | 344 | 33 | 319 | 17 | 0 | 100383 | 522 |
| crx_old | 386 | 19 | 359 | 16 | 0 | 100395 | 440 |
| crx_hold | 345 | 31 | 321 | 16 | 0 | 100522 | 217 |

## Checks

- `checks.py`: AST/import/forbidden-access checks; identical RDF helper ASTs across files; parent FV, take, passive, guard, unwind and private handlers unchanged.
- Synthetic RDF checks: both sides, maker ownership, cancel-kind option, independent ID watermark, old-ID price freshness, continuation, acceptance, timeout, window boundaries, pointer compaction, delayed sampling, invalid-book and gap resets.
- Synthetic CRX checks: persistence in callbacks and time, interrupted confirmations, direct flips, s_out/exhaustion/timeout exits, exhaustion re-entry block, market-taker flow and depth normalization, target/flatten sizing, pending take, cooldown, passive exposure, HOLD, spread/touch/unwind filters, gated replacement, old-signal mode, gate exit, and calm parity.
- `smoke.py`: constructor-default copies under this directory, explicit competition config, full result/stats JSON and action hashes. All nine replays used the same supplied smoke tape.

## Interpretation and scope

No requested feature was omitted. The direct-flip/exit overlap is resolved as stated above. Trailing windows use `(now-window, now]`, matching parent pointer trimming. The user-requested separate RDF watermark replaces the design document’s stale suggestion to reuse FV’s watermark. CRX standalone mode is outside the requested implementation.

The negative RDF sign outperformed the positive sign on this prefix. All CRX variants underperformed the parent. These smoke tests establish implementation activity and disabled parity; they do not validate the proposed alpha or authorize promotion.

Full unrounded values and all stats are in each sibling `<run>.json`. Only the two authorized strategy files were modified in the repository; scripts, copies, and reports are under `/tmp/qm_codex/`.
