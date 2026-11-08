# betA — reziduální R3 forecast k C003

Dominik Huml · gpt-6.1-sol · high. Sprint bez registrace, commitů, pushů a submitu.

Hypotéza: deep-insert přecenění a R3 momentum nesou další informaci nad nezměněným HB25 a filtered insert FV C003. Mechanismus: lineární reziduum přičtené do `pred`, clip ±6 před vahou; původní execution/risk parametry zachovány.

Fit jen [0,1350) s, po 10s warmupu a 5s purgu; poslední label 1349993625 µs. OOS [1350,3600) s, 50ms sampling; target mid(t+1s)−mid(t+5ms). Pozorování a koeficienty jsou v observations.npz / research.json / fits.json. Překrývající se labely nejsou nezávislé vzorky.

Grid osmi konfigurací zafixován 2026-11-08T01:12:18.422303+00:00 před prvním candidate replayem. D=deep100+deep500; DM=D+mom1; DMR=DM+mom10; DV=DM+deep500×hot. Každá sada má váhu 0.5/1.0.

## Signal research

| feature | OOS corr 1s | reziduální corr 1s | OOS corr 5s | reziduální corr 5s |
|---|---:|---:|---:|---:|
| mom1 | 0.1335 | 0.0489 | 0.0355 | 0.0000 |
| mom5 | 0.0328 | -0.0165 | -0.0255 | -0.0458 |
| mom10 | 0.0113 | -0.0353 | -0.0614 | -0.0804 |
| deep100 | 0.1479 | 0.0935 | 0.0536 | 0.0301 |
| deep500 | 0.1949 | 0.1202 | 0.0567 | 0.0245 |
| deep1s | 0.1823 | 0.1107 | 0.0361 | 0.0052 |
| ladder100 | 0.0186 | 0.0092 | 0.0082 | 0.0042 |
| ladder500 | 0.0317 | 0.0157 | 0.0129 | 0.0062 |
| cancel100 | 0.0131 | 0.0098 | 0.0112 | 0.0098 |
| cancel1s | -0.0036 | -0.0175 | 0.0097 | 0.0043 |
| flow1s | 0.1537 | 0.0272 | 0.0294 | -0.0230 |
| mom1_hot | 0.0952 | 0.0395 | 0.0201 | -0.0033 |
| mom5_hot | 0.0190 | -0.0195 | -0.0114 | -0.0271 |
| mom10_hot | 0.0063 | -0.0337 | -0.0443 | -0.0606 |
| deep100_hot | 0.1362 | 0.0860 | 0.0460 | 0.0243 |
| deep500_hot | 0.1759 | 0.1094 | 0.0465 | 0.0178 |
| deep1s_hot | 0.1625 | 0.1010 | 0.0250 | -0.0017 |

Deep sign = −strana orderu; walls ≥1000 vyřazeny. Detekce je z veřejných snapshotů do 20 ticků; cancely jsou proxy ze zmizení/úbytku objednávek po odečtení fills, s filtrem visibility boundary. Ladder používá jen již pozorovaný druhý order za 2ms. Hot = min(2,sqrt(RV10s/10)/3), RV z kauzálních změn midu. Reziduum = budoucí změna − (HB25 pred + C003 FV).

## Kontinuální train replay

| cfg | PnL | Δ | ΔH1 | ΔH2 | penalty |
|---|---:|---:|---:|---:|---:|
| C003/off | 330084.76 | 0 | 0 | 0 | 889.24 |
| D-w0.5 | 332177.76 | +2093.00 | -1139.00 | +3232.00 | 889.24 |
| D-w1 | 327513.93 | -2570.83 | -3215.83 | +645.00 | 1024.07 |
| DM-w0.5 | 331003.76 | +919.00 | -1446.00 | +2365.00 | 889.24 |
| DM-w1 | 325240.93 | -4843.83 | -3558.83 | -1285.00 | 1024.07 |
| DMR-w0.5 | 341238.56 | +11153.80 | +5583.48 | +5570.32 | 715.44 |
| DMR-w1 | 330236.70 | +151.94 | +1503.65 | -1351.71 | 695.30 |
| DV-w0.5 | 331309.76 | +1225.00 | -1065.00 | +2290.00 | 839.24 |
| DV-w1 | 325579.93 | -4504.83 | -3290.83 | -1214.00 | 1024.07 |

Nejlepší: `sprint/betA/DMR-w0.5.py`; Δ +3.38 %, obě půlky ANO, penalty neroste ANO. Dokončeno 8/8 konfigurací.

Ověření: off replay má přesnou shodu result i celého 1s pnl.csv s C003 (330084.76). check.py ověřuje deep směr a expiraci, walls, kauzální ladder, fill/cancel separaci, trade flow, momentum/expiraci a standalone import/API AST scan. Reálné replaye používají native backend. WF ponechán leadovi; tyto výsledky jsou train screening s OOS výběrem features, nikoliv nezávislý finální benchmark.

Verdikt: DMR-w0.5 splňuje pravidlo obou půlek a snižuje penalty, předat leadovi k WF. Cíl +10 % nesplněn (skutečnost +3.38 %); ostatních sedm konfigurací pravidlem neprošlo. Nejdelší skutečný replay 105.82 s. Všechny kontroly ve verification.json PASS.
