# a6 — volatile-regime momentum beyond the band (VM_POS > 100, OVR_VM)

Agent a6. Scenario: in the gated (volatile) regime, `VM_MODE=1` momentum IOCs push inventory toward
±VM_POS; with `OVR_VM=true` the over-band part is held while the momentum target points the same
way, capped at `OVR_HOLD_US`. `OVR_HOLD_PRED=null` isolates momentum-driven holding from the
forecast-hold (a1's scenario). Runner parity (knobs off): **194 339.53**, penalty 410.

## What was tried

Local screens [0,900) ≈ 25 runs, full train [0,3600) where noted, then two runner rounds (10 configs, 5-fold WF).

| Config | local [0,900) pnl / penalty | runner total_pnl / penalty |
| --- | --- | --- |
| baseline (knobs off) | 74 175 / 265 | 194 339.53 / 410 |
| **control** VM_MODE=1, VM_POS=100 (in-band) | 64 196 / 265 | **147 657.53** / 410 |
| P=120/150/200, T=28, H=100 ms, COOL=200 ms | −103 k…−141 k / 164–183 k | — (killed, penalty-dominated) |
| P=150, T=40, H=50 ms, COOL=2 s | 67 260 / 6 514 | 177 711.00 / 12 971 |
| P=200, T=60, H=50 ms, COOL=2 s | 71 323 / 2 615 (full: 323 261) | 192 152.01 / 1 574 |
| P=300, T=60, H=50 ms, COOL=2 s | 70 595 / 2 615 (full: 321 828) | 192 076.71 / 1 689 |
| P=200, T=60, H=20 ms, COOL=2 s | — | 192 267.66 / 1 265 |
| P=200, T=60, EXEC=1 (passive), H=50 ms | 69 995 / 2 607 | **193 925.48** / 1 070 |
| P=200, T=60, WIN=20 s, H=80 ms | 70 299 / 3 660 | 187 086.27 / 5 966 |
| P=200, T=60, OVR_HOLD_PRED=0.4, H=100 ms | 68 463 / 5 542 | 186 882.60 / 7 036 |
| P=200, T=80, COOL=3 s | — | 194 233.53 / 410 |
| P=200, T=100, COOL=3 s (never fires) | — | 194 339.53 / 410 |

Also screened and discarded at 900 s: VM_TH=60 with P=150/200, VM_NEUTRAL=1, VM_TH=40 + COOL=1–2 s,
WIN=2/5 s, POS=110.

## Best config (does not beat parity)

```json
{"VM_MODE":1,"VM_POS":200,"VM_TH":60,"VM_EXEC":1,"OVR_VM":true,"OVR_HOLD_PRED":null,"OVR_HOLD_US":50000,"VM_COOL_US":2000000}
```
Runner **193 925.48** (−0.21 % vs parity), local [0,900) 69 995. Folds [27 952, 34 859, 64 307, 26 417, 40 391].
Best *active* over-band trade volume: P=200/T=60/H=50 ms/COOL=2 s → 192 152.01, local full train 323 261.

## Verdict — archive; this scenario cannot pay here

The evidence chain is unusually clean (fold-level dose-response):

1. **The signal itself is negative.** In-band momentum alone (VM_POS=100, zero extra penalty) costs
   −46 682 vs parity on the runner. Chasing a ≥28-tick mid move inside the volatility gate systematically
   buys the local top — the gate regime in Round-3 train is mean-reverting after spikes, not trending.
2. **Runner PnL is monotonically decreasing in momentum activity** (folds 1/3/5 pay, 2/4 untouched):
   T=100 (never fires) = parity exactly → T=80 −106 → T=60 (rare, passive entry) −414 → T=60 IOC −2 188
   → T=40 −16 629 → in-band control −46 682. Every over-band rung sits on this slope, not on a
   scenario-specific penalty cliff.
3. **Penalty arithmetic is hopeless on top of that.** A 100-lot over-band excursion held at the
   OVR_HOLD_US=50–100 ms cap costs 500–1 000 ticks·lots per episode; break-even needs ≥5–10 ticks/lot
   of continuation edge *after* entry slippage, and observed post-gate continuation is ≤0 ticks/lot.
   Naive settings (T=28, COOL=200 ms, 150+ lots) burned 164–183 k penalty in 900 s (≈16 s over band).
4. Holding longer never helped: 500 ms → 1 s → ∞ holds all lost more (339 k penalty at H=1 s);
   shorter caps (20 ms) only reduced exposure to the losing trade, and passive entry (EXEC=1) only
   reduced entry slippage — both converge toward parity from below because their value is
   *suppressing the losing signal*, not harvesting an over-band premium.

General lesson for the over-band program: the flat 10/ms penalty is only beatable by signals with a
strong *positive* entry edge; amplifying a signal that loses in-band (VM momentum) makes it lose
faster. If VM momentum is ever used, it should be near-inert (T≥60, COOL≥2 s, passive entry).
