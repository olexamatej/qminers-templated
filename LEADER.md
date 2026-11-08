# ★ Current R4 leader on the hidden Arena tape

| | |
|---|---|
| File | `strategies/fair_value_rider_final.py` (sha256 `a08a55df5eb079ef1b1653f61c03d5ab91fbff130bae7fae98cde6cda31c8933`) |
| Arena | evaluation `8d7d3434-c96a-401b-8b47-7a31ee47fc1b`, PUBLIC, **1,910,024.17**, **isFinal** (submitted 2026-11-08 09:19 UTC) |
| Previous final | `fair_value_rider.py`, evaluation `68cd9d40`, 1,898,001.53 → +12,023 |
| Local full R4 TRAIN | 1,276,214.57 (parent 1,271,398.70); R3 guard 615,655 (parent 605,006) |
| Tag | `r4-arena-leader-1910024` |

What it is: `fair_value_rider.py` @ `3a1fba15f` (order-placement forecast + 1000-lot jump rides) with three changes —
ride direction taken from the side that actually closed the spread, `RIDE_TIMEOUT_US` 150 → 90 ms, `VT_COOL_US` 50 → 20 ms.
Evidence and rejected alternatives: `main:sprint/r4/grind/final/README.md`.

Update this file and the tag when a submission beats 1,910,024.17 on the Arena.
