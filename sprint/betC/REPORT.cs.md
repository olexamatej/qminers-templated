# ORACLE_DIAGNOSTIC — strop C003

Dominik Huml · gpt-6.1-sol · high. Pouze Round 3 train, souvislý replay; žádná registrace, commit, push ani submit. Žádný kandidát.

## Hypotéza před měřením

If variance-matched perfect 1 s direction delivers only about +20%, execution is limiting; multiples indicate forecast bottleneck. Compare pure oracle, 50/50 blend and volatile-only; test size sensitivity if time permits.

## Mechanismus a ověření

- Přesný snapshot C003: `C003_snapshot.py`; identity dat/kódu v `plan.json` a jednotlivých `receipt.json`.
- FIFO rekonstrukce čistě z `data/round3_train.csv`; každý z 1 439 836 BBO ověřen proti samostatnému native replayi bez obchodů. Žádné duplicitní timestampy.
- Label = mid posledního eventu s časem ≤ t+h minus mid v t, h = 0,5 / 1 / 5 s. Na konci trainu bez úplného horizontu se použije původní pred; žádná data za trainem.
- Oracle nahrazuje base pred pro takes, pull i skew; insert-price FV overlay i ostatní exekuce C003 zůstávají. Varianta jen volatilita používá aktuální stejný volatility gate jako C003.
- Kladné škálování na stejnou směrodatnou odchylku base pred 0,539913; 1 s scale = 0,151316, bez posunu průměru. 50/50 blend není znovu normalizován.
- Native backend potvrzen import assertion. Instrumentovaná baseline i vypnuté oracle reprodukují celý result.json přesně; vypnuté oracle má i bajtově shodnou celou pnl.csv.
- Ověřeny hranice časových lookupů na 1 000 bodech pro každý horizont a shoda rozptylu. Výsledky jsou lokální diagnostika na trainu, bez WF či potvrzení na validation/test.

## Skutečné výsledky

| Varianta | PnL | Δ vs C003 | Δ % | Penalty | Fills |
|---|---:|---:|---:|---:|---:|
| C003 | 330084.76 | +0.00 | +0.00 % | 889.24 | 4794 |
| Oracle vypnutý (kontrola) | 330084.76 | +0.00 | +0.00 % | 889.24 | 4794 |
| Oracle 1 s | 508505.06 | +178420.30 | +54.05 % | 143.94 | 5000 |
| 50/50 oracle 1 s + původní pred | 438837.00 | +108752.24 | +32.95 % | 0.00 | 4793 |
| Oracle 1 s jen volatilita | 436429.76 | +106345.00 | +32.22 % | 939.24 | 4162 |
| Oracle 1 s, TAKE_MAX / ORDER_SIZE 50 | 467310.00 | +137225.24 | +41.57 % | 0.00 | 11493 |
| Oracle 1 s, TAKE_MAX / ORDER_SIZE 400 | 508505.06 | +178420.30 | +54.05 % | 143.94 | 5000 |
| Oracle 0,5 s | 491636.00 | +161551.24 | +48.94 % | 0.00 | 4942 |
| Oracle 5 s | 387868.00 | +57783.24 | +17.51 % | 50.00 | 4809 |

Fills = počet odlišných vyplněných vlastních order IDs, nikoli počet jednotlivých matchů. TAKE_MAX a ORDER_SIZE jsou v bonusu měněny současně; MAX_POS zůstává 100.

## Interpretace

Spíše forecast-bound vůči testovanému sizingu: oracle 1 s přidává 178 420 (+54,1 %) při stejné exekuci, zatímco velikost 400 proti 200 nezmění ani jediný bod PnL a velikost 50 výsledek zhorší. Priorita je lepší forecast/kalibrace, nikoli větší objednávky.

Výsledek +54 % leží mezi předem uvedenými orientačními případy +20 % a řádovým nárůstem; tato diagnostika proto neprokazuje, že forecast je jediný nebo dominantní globální limit. Pásmo ±100 dál omezuje kapacitu a jiné exekuční politiky nebyly testovány. Dokonalá budoucí změna midu v čistě tržním replayi není oracle optimálního jednání v knize ovlivněné našimi obchody.

Oracle 1 s zlepšuje obě poloviny: H1 214 930 vs 139 973 a H2 293 575 vs 190 112. Detailní objemy, half-PnL a zdrojové hashe jsou v `results.json`.

Dokončeno přibližně za 7 minut; maximálně tři vlastní replaye současně, pozorovaný load při dávkách pod 9.
