# Lane G — výsledky

Dominik Huml · gpt-6.1-sol · high

Hypotéza: věk a očekávané přežití touche přidají forecast informaci k C003.
Mechanismus: kauzální první viditelný výskyt ID; Kaplan–Meier scheduled cancel survival fit [0,1350), 262529 cancelů + 118 pravých censorů; medián 322 ms.
OOS [1350,3600), 42601 vzorků po ≥50 ms. Target mid(t+h)−mid(t+5 ms); všechny fit labely <1350 s. C003 = přesné původní feature/FV funkce bez uživatelských obchodů.

| feature | corr 0,5 s | corr 1 s | resid. 0,5 s | resid. 1 s | partial resid. 1 s |
|---|---:|---:|---:|---:|---:|
| old200_ask_minus_bid | 0.1819 | 0.1568 | 0.0072 | 0.0415 | 0.0146 |
| old300_ask_minus_bid | 0.1671 | 0.1493 | 0.0080 | 0.0445 | 0.0211 |
| surv300_imb | 0.0864 | 0.0650 | -0.0054 | 0.0041 | -0.0129 |
| surv500_imb | 0.0809 | 0.0596 | -0.0054 | 0.0023 | -0.0162 |
| surv300_minus_qi | -0.0695 | -0.0765 | 0.0096 | -0.0249 | -0.0129 |
| surv500_minus_qi | -0.0993 | -0.1009 | 0.0056 | -0.0323 | -0.0162 |
| fresh100_qty_imb | 0.2027 | 0.1710 | -0.0141 | 0.0278 | -0.0066 |
| fresh100_count_imb | 0.2294 | 0.1930 | -0.0239 | 0.0257 | -0.0232 |
| touch_youth_imb | 0.1231 | 0.0989 | -0.0057 | 0.0136 | 0.0106 |

Residual corr = corr(feature,target−pred_C003). Partial navíc odstraňuje z feature intercept, pred_C003 a qi s koeficienty fitovanými pouze na prefixu.

| cfg | PnL | Δ | ΔH1 | ΔH2 | penalty |
|---|---:|---:|---:|---:|---:|
| Žádný nový replay — signal gate nesplněn | — | — | — | — | — |

**Verdikt: stop, bez kandidáta.** Maximum absolutní reziduální corr přes oba horizonty je 0,04449 (<0,05); nejlepší věková partial corr je 0,02106. Ponechat `sprint/lane2/both-w0.5-f1.py` (C003, referenční train 330084.76 od zadavatele). Původní C003 jsme neměnili ani nereplayovali. WF neproveden podle zadání.

Pozorování: nový order přežije dalších 0,5 s s pravděpodobností 0,328; již sekundový order 0,469. Lognormální cancel nemá monotonně rostoucí hazard, starý touch tedy není automaticky křehčí. Silné raw corr starých/fresh podílů z velké části opakují C003.

Ověření `uv run python sprint/laneG/verify.py`: PASS; rekonstruovány všechny publikované korelace, kontrola purgingu a OOS labelů, shoda baseline source SHA, native backend. Max pozorovaný slovník věků 175 ID. Výzkumný replay trval 52,58 s. Žádná nová odevzdávaná strategie, proto callback CPU pro private tape neměřen. OOS korelace mají překrývající se labely; nejde o test významnosti.

Soubory: research.py, hazard.json, observations.npz, research.json, verification.json. Žádný commit, push, submit nebo změna mimo lane G.
