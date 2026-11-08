# Trend proxy implementation handoff

Attribution: Dominik Huml / gpt-6.1-sol / low.

Hypothesis: the benefit of widening passive edges during high trailing path movement may be explained by directional net movement. This worker prepares the mechanism and verifies it; the lead owns registration, refit expanding WF and any economic conclusion. No WF, validation or test replay was run here.

Parent: lead checkout `research-r2-information-first`, `experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py`; SHA-256 `d0dd49d0312a65dbd86162713886daa742ea68f5e288e99d962bb9221577b495`.

`tsl0_volkind0.py` adds `VOL_KIND=0` (default), preserving the parent's path computation. `tsl0_trend80.py` selects `VOL_KIND=1`, `VOL_HI=6.0`, `VOL_EDGE=1.0`, both sides. The net branch keeps timestamped mid changes, retains the latest anchor at or before now−10s, and trims consumed history. Omitting unchanged callback mids preserves the anchor value. Before 10s of history exists, the first observed mid is the anchor, matching the prefix/offline convention. Invalid market touches are skipped as in the parent.

## Verification

Native engine from the read-only lead checkout; its Python environment and data were used. Data SHA-256: `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Explicit settings: public depth 20, accept delay 5ms, max position 100, max potential position 1000, breach penalty 10000/s. Replays were serial.

- Prefix-only market observer: `[67,1350000041)` µs; 491959 valid callbacks, first valid two-sided touch at 23793 µs. As in the parent prefix script, weights run from each valid callback to the next, last to the exclusive end. No trades/orders are sent by this observer. Time-weighted inverse-CDF p80 of net movement = 6.0 ticks.
- Strict `net > 6.0 + 1e-9` time share = 0.1653022231543736. Equality mass = 0.047530568848941704; inclusive share = 0.2128327920033153. Thus 20% is bracketed by strict and inclusive shares. The approximate 0.2 target is limited by discrete tick ties; no threshold retuning or randomized tie rule was introduced.
- F2 `[1800000032,2250000024)`: full result dictionaries exactly equal between parent and `VOL_KIND=0`. Both PnL −8008, fills 647, volume 71046, penalty 0, ending inventory −8.
- Net online vs independent offline searchsorted callback-mid calculation on `[1800000032,1920000032)`: 43554 checked callbacks, max absolute error 0, mismatches 0; includes initial warmup.

`verification.json` records exact results and hashes; `variant.diff` is the diff against the parent. This is bounded feature verification, not evidence of trading benefit. Initial source edits were retained before measurement; final diff captures the measured mechanism (subsequent edits only clarified a comment).

Reproduce from `/tmp` (avoids importing this older worker checkout's simulator ahead of `PYTHONPATH`):

```bash
PYTHONPATH=/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first \
PYTHONDONTWRITEBYTECODE=1 \
/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/.venv/bin/python \
/home/dev/.t3/worktrees/qminers-templated/t3-6328f4bc/research/r2_trend_proxy_20261107/verify.py
```

The script recomputes and writes the prefix-derived constant before serial parity and online checks; it asserts the native backend, CSV identity, exact parity, zero net mismatches and the quantile tie bracket. No lead files are written.
