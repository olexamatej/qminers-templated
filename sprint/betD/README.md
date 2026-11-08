# betD — calm market making on C003

Dominik Huml · gpt-6.1-sol · high. R3 locked train only, continuous native screening. No registration, submit, push, commit or WF performed by this worker. Grid fixed before first replay in `grid.txt`; all 10 attempts below. No adaptive extension.

## Hypothesis → mechanism

C003 often saturates +/-100, preventing two-sided making. Test calm-only inventory skew (0.0015 / 0.003 ticks per lot toward zero; 0.003 toward a forecast-scaled target with pred scale 0.6). Test wider touch admission at spread 1, for side * pred >= -0.10 / -0.25, preserving the existing inventory cap and size. A bigger ORDER_SIZE alone cannot increase admissible size: C003 already uses 200 lots, the full available band.

Verify existing QAWARE at AHEAD_TH 100 / 300: this steps quotes one tick back, rather than canceling them. Separately test actual removal of unsupported quotes behind touch or with >200 market lots ahead. Test one predeclared combination. Inventory skew, touch admission and removal use the existing causal regime gate; the original QAWARE variants retain its original behavior. Offline 25s calm/volatile labels are reporting only, never strategy inputs.

Acceptance fixed before measurement: improve BOTH train halves versus C003, penalty no greater. Disabled overlay must reproduce the original exactly.

## Actual results

| cfg | PnL | Δ | ΔH1 | ΔH2 | calm | vol | penalty | ztrátová okna |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| off | 330,084.76 | 0.00 | 0.00 | 0.00 | 88,343.76 | 241,741.00 | 889.24 | 5/144 |
| skew015 | 325,521.08 | -4,563.68 | -3,880.00 | -683.68 | 88,614.76 | 236,906.32 | 858.92 | 6/144 |
| skew030 | 319,741.08 | -10,343.68 | -7,895.00 | -2,448.68 | 88,796.76 | 230,944.32 | 808.92 | 7/144 |
| target030 | 305,529.71 | -24,555.05 | -10,530.05 | -14,025.00 | 83,724.71 | 221,805.00 | 724.29 | 8/144 |
| join010 | 330,676.76 | 592.00 | 215.00 | 377.00 | 88,933.76 | 241,743.00 | 889.24 | 5/144 |
| join025 | 330,832.76 | 748.00 | 179.00 | 569.00 | 88,597.76 | 242,235.00 | 889.24 | 6/144 |
| qa100 | 307,896.71 | -22,188.05 | -10,802.05 | -11,386.00 | 67,805.71 | 240,091.00 | 624.29 | 8/144 |
| qa300 | 317,593.71 | -12,491.05 | -6,043.05 | -6,448.00 | 76,691.71 | 240,902.00 | 624.29 | 7/144 |
| remove200 | 315,441.71 | -14,643.05 | -5,539.05 | -9,104.00 | 72,594.71 | 242,847.00 | 624.29 | 7/144 |
| combo | 296,841.71 | -33,243.05 | -13,477.05 | -19,766.00 | 72,849.71 | 223,992.00 | 524.29 | 9/144 |

Both join variants pass the mechanical acceptance criterion. Highest total PnL: `join025.py`, +748 (+0.227%), H1 +179, H2 +569, identical penalty 889.24; calm +254, vol +494, losing windows 6/144 versus 5/144.

For the requested calm/stability objective, prefer `join010.py` for lead WF: +592 overall (+0.179%), H1 +215, H2 +377, calm +590 and vol +2, identical penalty and 5/144 losing windows. This is a small continuous-train improvement, not demonstrated WF robustness or a large solution to calm PnL. Both candidates remain available; no further tuning after the fixed grid.

Inventory skew loses in both halves; median |inventory| remains 100 in every tested configuration. Queue filters lose in both halves. The all-overlay combination is worst overall. These outcomes do not support neutralizing inventory or dropping unsupported deep queues at these tested thresholds on C003.

## Verification and evidence

- Native backend asserted: `simulator._engine_native`.
- Disabled overlay: exact full result.json equality AND byte-identical complete pnl.csv versus `sprint/runs/lane2-both-w0.5-f1/`; PnL 330084.76, penalty 889.24.
- All 10 replay processes exited 0; runner limited its own concurrency to 3 and admission at load <11.5. Observed launch load max 8.55; end sample 10.04.
- Every measured strategy hash still equals its pre-run grid hash. All 10 passed AST/compile checks: single class/file under 1 MiB; imports only math and public simulator modules; prohibited names and dunder attributes rejected except permitted __init__. This static check is not an organizer sandbox certification.
- `sprint/windows.py` executed for all variants and base-r2regime; output in `windows.txt`. Precision-preserving identical window calculation is in `summarize.py`; H1/H2 use pnl[1800], pnl[3599]-pnl[1800]. Windows are 25s, calm is the lower 60% realized-volatility windows, as in the supplied script. Calm/vol can move through changed inventory carried between regimes.
- `grid.json`, `parent.diff`, `provenance.json`, `execution.json`, `results.json` and per-run `command.json` / `source.sha256` retain source/data/settings and all outcomes. The active shared checkout advanced through other agents' commits; root and branch were re-inspected and stayed correct. This worker did not commit or alter other lanes.
- Material gap: no WF, validation/test replay or live/organizer sandbox run; lead owns WF. No significance claim from this small train-only delta.
