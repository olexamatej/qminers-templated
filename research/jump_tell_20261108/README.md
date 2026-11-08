# Jump tell and the Round 2 winner — evidence

Author: LufyCZ / claude-opus-5-5 / xhigh, 2026-11-07/08 UTC. Summary for strategy authors: [FUTURE_STRATEGIES.md](../../experiments/FUTURE_STRATEGIES.md).
Follow-up experiment: [r3-20261108-001600z-jump-guard](../../experiments/r3-20261108-001600z-jump-guard/README.md).

## Data and access

| Input | Identity | Scope used |
| --- | --- | --- |
| Arena Round 2 leaderboard curves, 59 teams, 25 s points, 0–12000 s, supplied by the user | [evidence/round2_pnl.json](evidence/round2_pnl.json), SHA-256 `c028f621337e9ee4379f3d0f52dea4a09239cf5c66feed9b44de9f19bb01f15c` | Whole file |
| Round 2 public tape (archived, already fully explored before this work) | CSV `88ff641e…` (`data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz`) | Whole tape, descriptive only |
| Round 3 public tape | CSV `1021586b…` | **Train rows only, `Time < 3600`**; validation/test not read |

The leaderboard curves contain only PnL, with no fills, inventory or code. Statements about competitor inventory are inference.
`results/leaderboard_vs_local_r2.txt` shows the leaderboard tape is **not** the local R2 file (correlation of 25 s local mid range with peer PnL dispersion is −0.03).

## Scripts and outputs

The scripts were run ad hoc from a scratch directory and are kept verbatim. Their absolute paths point at the local scratch directory and the shared R2 snapshot cache: `load.py`/`dump.py` build `tape.pkl` from the R2 snapshot CSV and `r2work/r2_l1.npz`. Each output below was regenerated from the listed script.

| Question | Script | Output |
| --- | --- | --- |
| Leaderboard ranking and Delfini excess by 25 s interval | `lb.py`, `lb2.py`, `lb3.py` | `leaderboard_*.txt` |
| What a jump looks like at the order level | `anat.py` | `r2_anatomy_*.txt` |
| Do large cancels ("wall pulls") predict jumps? | `whale.py` | `r2_whale_cancels.txt` |
| Stale liquidity takeable at each event vs. at the first visible move (IOC +5 ms, cap 1000, edge ≥3 vs. mid 1 s after) | `snipe.py`, `report.py` | `r2_snipe_vs_visible.txt` |
| Thin-side taker event study | `feat.py`, `thin.py` | `r2_thin_taker.txt` |
| Hidden (≥20 ticks behind own best) inserts as a jump tell | `far.py`, `far2.py` | `r2_hidden_inserts.txt`, `r2_hidden_insert_lead.txt` |
| Same tell on R3 train | `r3tell.py` | `r3_train_hidden_inserts.txt` |

## Findings

1. **The edge is concentrated.** Delfini scored 1.875M against a 1.02M peer median (ranks 2–20).
   - The single 2900–2925 s interval: +148k against a +9k peer median.
   - Their top 10 intervals hold 47% of the edge.
   - They had 4 negative intervals out of 480, against 17 for #2 and 20 for us.
2. **The penalty is flat:** 10,000/s whenever |inventory| > 100, independent of size (`simulator/simulator.py`, `_accrue_breach_penalty`).
3. **Visible reaction is too late.** At the first touch move ≥5 ticks, takeable stale liquidity was 0 lots in 16 of 18 R2 jumps (≥15 ticks in 100 ms).
4. **Jumps are quote replacement, not sweeps.** The generator cancels the stale side and posts the new level, often first outside the 20-tick window.
5. **No usable edge from large cancels or thin-side taking:**
   - Large cancels: signed drift 0.2–0.5 ticks.
   - Thin-side taking: −0.5 to −1.7 ticks per lot from the touch.
6. **Hidden inserts are a precise tell.**
   - R2: 29/29 were followed by a same-direction jump; 10/18 jumps had one.
   - R3 train: 30/30, covering 8/11 jumps.
   - Insert IDs are consecutive in both rounds.
   - The R3 coverage window is [jump start − 0.3 s, + 0.15 s]; R2 uses [start − 0.3 s, 80% completion].
7. **Lead time is mostly too short to take liquidity.**
   - It is enough on the largest R2 jump: about 114k of 117k takeable with 1,000 lots.
   - In most other alarmed jumps less than 8k is takeable.
   - The thinner-side direction rule was wrong in 4 of 10 alarmed jumps.

Not established here:

- How to separate hidden inserts from non-crossing IOCs. The rate itself was checked afterwards on R3 train: 32.3 non-trading IOC IDs and 0.5 hidden inserts per minute, so a plain gap alarm is ~1.5% precise; ≥3 unexplained IDs within 30 ms gives ~23%, covering 10/29 (`results/r3_train_gap_classes.txt`).
- Any trading PnL.
- Delfini's actual mechanism.
