# D2 implementation verification

Implementation by Dominik Huml / gpt-6.1-sol / low, 2026-11-07.
Base commit: bab68cf4091cff83eeb81186b6ac7e59448bef7d.
Parent: `../../r2-20261107-193000z-information-first/variants/tsl0_vol21.py`.

Hypothesis and mechanism: campaign README D2. These are bounded implementation
checks, not a profitability evaluation or candidate selection. No fitting,
registration, experiment runner, validation/test replay or submission occurred.

RIOC defaults on; off preserves parent behavior. Uses the same local `pred`
variable as takes, after optional clipping. Strict `vsum > VOL_HI` is used.
RIOC has an independent cooldown and order kind. Stats count sends, distinct
filled IOC order IDs, and filled lots (partial matches count once per order).
Inventory changes only in the inherited private-fill path.

Latency ambiguity resolved conservatively: cancel reducing-side passive quotes
and wait until private confirmations remove them before sending the exact
`min(abs(inv), market touch queue)` quantity. While waiting, suppress new quotes
on that side and takes. While RIOC is pending, suppress reducing-side quotes,
takes and unwinds. Opposite-side passive fills can only increase the original
position, so cannot cause an RIOC flip. With no reducing-side resting or pending
orders, the IOC also has no same-side passive exposure competing for the hard
1000 potential-position limit. Safety preparation may delay a qualifying send;
conditions and size are rechecked at the eventual send callback.

Native build and backend assertion passed with Python 3.13.15. Hard-link setup
failed across devices, so the supplied snapshot was copied. Dependencies used
a temporary UV cache because the default cache was read-only.

Verification: `.venv/bin/python -m pytest -q -s tests/test_rioc.py`.
Cold-account native windows rebuild the market prefix, then start strategy
features/account at window start. Explicit engine settings: 5 ms latency,
20-tick public depth, position band 100, potential limit 1000, penalty 10000/s.
Dataset: R2 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`.

- RIOC=0, 1800–1900 s: exact full result parity; PnL 2795,
  149 filled order IDs, 15620 lots.
- RIOC=0, 2000–2100 s: exact full result parity; PnL -15957,
  112 filled order IDs, 12446 lots.
- RIOC=1, 1800–2250 s: 119 sends, 118 filled order IDs,
  286 individual fill events, 8358 lots; 65465 high-volatility callbacks.
  Per-send size bound, per-fill no-flip/reduction and exact inventory delta,
  no RIOC rejection, and no tracked pending-send rejection asserted.
  Total strategy PnL -6167.7, 848 filled IDs, 82096 lots, penalty 614.7.
- Focused synthetic check covers cancel confirmation, no same-side replacement,
  pending-action exclusion, cooldown and both touch directions.

Full pytest stdout is in `RIOC_TEST_OUTPUT.txt`. One unrelated Dash pytest
plugin deprecation warning is expected.

Replays ran serially. Uptime was checked before each batch (load averages
10.76, 9.47, 11.45 at replay starts). Process inspection exposes only the
sandbox PID namespace, so the machine-wide count of heavy processes could not
be independently established; this worker launched only one replay at a time.
