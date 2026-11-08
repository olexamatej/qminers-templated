# K1: cílený výběr oproti náhodnému omezení účasti

**K1 zatím nemá platný PASS.** Původní společné placebo nesplnilo předregistrovanou
shodu objemu. Samostatný `MAX_IMPROVE=0` prošel, samostatný `NOFLIP_HI` má také
neplatný matching. Výsledek neopravňuje povýšit K1 jako prokázaný výběrový mechanismus.
Neprokazuje ani to, že K1 pouze škrtí účast: rozhodující srovnání zůstalo neprůkazné.

## Hypotéza a postup před měřením

K1 kombinuje HB5, `TSL_MIN_US=0`, `MAX_IMPROVE=0` a `NOFLIP_HI=1`.
Otázkou bylo, zda vyřazuje horší příležitosti účinněji než náhodné stažení kotací
ve stejných stavech a podobném objemu. [PREREG.md](PREREG.md) stanovuje kalibraci,
deset testovacích seedů a rozhodovací prahy. Commit `63e61bbe` předchází placebům.
[AMENDMENT_A1.md](AMENDMENT_A1.md), commit `00b1ce7d`, předchází A1 kalibraci i testu.

Původní zdroj je varianta `tsl0_noimp_noflip.py` z lead commitu `15334b52`.
`k1p.py` přidává pouze placebo. Při jeho vypnutí odpovídá AST původnímu K1.
Placebo používá splitmix64 nad sekundovým blokem, seedem a odděleným saltem.
Při spreadu alespoň 2 stahuje obě pasivní strany; při `vsum>21` stahuje redukční
stranu. Nerozhoduje podle umístění kotace ani objemu přesahu přes flat.
Implementace a skutečné parametry jsou zachovány v `k1p.diff`, `jobs_*.json`
a jednotlivých `results/*__*.json`.

Všechny replaye zůstaly v R2 train `[67,3600000000)` µs, data SHA-256
`88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`.
WF používá pět expanding foldů, initial fraction 0.375, reset účtu a refit
`hb25-ols-v1` z odpovídajícího prefixu. F1–F5 jsou přesně okna v `run.py`.
PK je doplňkový purged K-fold; jeho fit může obsahovat budoucí bloky, a proto
není dalším forward-only benchmarkem. Validation ani test se neotevřely.

| Etapa | Člen | Model | Effort | Skutečný rozsah |
| --- | --- | --- | --- | --- |
| Předregistrace, implementace a původní placeba | Dominik Huml | claude-opus-5-5 | xhigh | Referenční replaye, seed 0, seedy 1–10, dodatek A1 |
| Převzetí po API 429 | Dominik Huml | gpt-6.1-sol | high | Dokončení souhrnu původních seedů, 100 A1 kalibračních foldů, audit a tento report |

## Pozorované výsledky

### Původní seedy 1–10

Všechny delty jsou součty proti TSL0 na stejných oknech. PASS vyžaduje překonat
maximum placeba a medián alespoň o 5 000 ve WF, 2 000 ve F4+F5 nebo 3 200 v PK1+2.
Nejprve ale musí platit matching. Původní souhrn zachovává
[verdicts.json](results/verdicts.json).

| Srovnání | Kandidát Δ | Medián placeba Δ | Maximum placeba Δ | Rozdíl proti mediánu | Interpretace |
| --- | ---: | ---: | ---: | ---: | --- |
| K1, WF F1–F5 | 37 662.83 | 32 795.78 | 37 629.64 | 4 867.05 | **MATCHING_INVALID** |
| MAX_IMPROVE 0, WF | 25 026.89 | 4 264.00 | 16 944.47 | 20 762.89 | **PASS** |
| NOFLIP_HI, WF | 17 535.43 | 30 514.46 | 37 204.05 | −12 979.03 | **MATCHING_INVALID** |
| K1, F4+F5 | 11 452.92 | −1 445.00 | 4 209.00 | 12 897.92 | Nominální PASS, pouze popisně |
| K1, PK bloky 1–2 | 10 501.67 | 7 893.41 | 11 962.00 | 2 608.26 | Nominálně nerozhodné, pouze popisně |

Shoda objemu se kontroluje přes medián součtů deseti seedů, tolerance ±10 %:

| Placebo | Veličina | Cíl lotů | Medián lotů | Odchylka |
| --- | --- | ---: | ---: | ---: |
| Joint | Spread ≥2, pasivní | 56 469 | 53 247 | −5.71 % |
| Joint | Vysoká vol, redukční pasivní | 42 325 | 47 859 | +13.07 % |
| Improve | Spread ≥2, pasivní | 75 539 | 76 620.5 | +1.43 % |
| Flip | Vysoká vol, redukční pasivní | 44 901 | 49 583.5 | +10.43 % |

Joint a flip ponechaly více redukčních lotů ve vysoké volatilitě, než dovoluje
pravidlo. Ekonomické pořadí těchto variant tedy není platnou odpovědí na
objemově srovnanou otázku. Ani bez této vady by původní joint nesplnil rezervu
5 000 nad mediánem: chybí 132.95. Deset seedů je citlivost na randomizaci jedné
tržní pásky; není to deset nezávislých trhů ani test statistické významnosti.

Referenční absolutní výsledky:

| Varianta | PnL | Obchodované loty | Filled order IDs | Penalizace |
| --- | ---: | ---: | ---: | ---: |
| TSL0 | 31 497.52 | 548 824 | 5 296 | 1 125.48 |
| MAX_IMPROVE 0 | 56 524.41 | 538 272 | 5 082 | 902.59 |
| NOFLIP_HI | 49 032.95 | 495 266 | 5 270 | 1 316.05 |
| K1 | 69 160.35 | 486 912 | 5 052 | 996.65 |

K1 delty po foldech jsou `[−5565.50, +16751.96, +15023.45, +8309.92, +3143.00]`.
Samotný NOFLIP má ve F4+F5 součet −843, zatímco MAX_IMPROVE má +11 870.92.
To podporuje samostatné čtení obou složek. F4+F5 jsou pozdější okna stejné
vývojové pásky. PK bloky 1–2 už ovlivnily výběr složek K1, jak zjistil audit
Opus F v lead reportu; nelze je vydávat za nezávislou kontrolu mimo discovery.

### Které skupiny fillů zmizely

[Úplná tabulka](results/fills_table.md) obsahuje loty a markouty po 1, 5 a 30 s.
Při spreadu ≥2 má TSL0 36 445 lotů z objednávek umístěných uvnitř spreadu.
Jejich součet markoutů je −34 025 po 1 s, −29 599 po 5 s a −109 115 po
30 s (−2.99 tick/lot). MAX_IMPROVE i K1 mají tuto skupinu nulovou.

Pasivní flip-excess ve vysoké volatilitě klesá z 42 899 lotů u TSL0 na
312 u NOFLIP a 144 u K1. TSL0 skupina má markouty −34 799, −42 272 a
−90 322 (−2.11 tick/lot po 30 s). Zbylé loty potvrzují, že 5ms cancel/modify
latence dovoluje určitý přesah. Vysokovolační redukční loty celkem klesají
z 101 522 na 42 325 u K1; jejich zbývající průměrný 30s markout je dokonce
horší (−2.91 proti −1.77). Nelze tedy z pouhého poklesu počtu flipů odvodit
lepší výběr všech zbývajících redukcí.

Tyto skupiny nejsou párováním totožných příležitostí mezi dvěma replayi.
Změna politiky mění inventory i následující fills. Markout není realizovaný PnL
a součet záporných markoutů odstraněné skupiny není příspěvkem k PnL.

### A1 zůstává neúplné

Předchozí Opus vytvořil 150 kalibračních jobů, ale před pádem nezačaly.
Po převzetí byly spuštěny v již existujícím harnessu. Po novém pokynu o remote
runneru byl zastaven pouze dispečer PID 196648; osm aktivních workerů doběhlo.
Skutečný soupis je v [dispatch_stop.json](results/dispatch_stop.json).
Výsledkem je **100 ze 150** kalibračních foldů. Žádný testovací seed 21–30 neběžel.

V kompletních kalibračních buňkách mají mediány M2/MV tyto hodnoty. PnL těchto
kalibračních seedů se pro výběr ani závěr nepoužilo:

| p2 | pv | Kompletní seedy | M2 | MV |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0.55 | 11–15 | 56 258 | 43 296 |
| 0 | 0.60 | 11–15 | 52 868 | 37 545 |
| 0 | 0.65 | 11–15 | 49 942 | 33 585 |
| 0.05 | 0.55 | 11–15 | 53 879 | 41 708 |
| 0.05 | 0.60 | Nezahájeno | — | — |
| 0.05 | 0.65 | Nezahájeno | — | — |

Z neúplné joint mřížky se nevybírá vítěz a A1 nedostává verdikt.
Nový místní ekonomický běh nebyl po zastavení dispečeru zahájen.

Remote `/health` je dostupné a potvrzuje dataset i expanding pětifoldový protokol
([uložená odpověď](results/remote_health.json)). Pročetl jsem `runner/README.md`
a `runner/service.py` z lokálního `origin/main`. Upload API přijímá jedinou
strategii a vrací standardní fold metriky; neposkytuje naše fill buckety M2/MV
ani PK okna. Shoda základního `/health` není ověření shody evaluatoru.
Remote job zde nebyl odeslán, takže **neexistuje nový upload SHA ani matched
server baseline**. Historické lokální výsledky se za serverové nevydávají.
Dokončení A1 vyžaduje povolený způsob získání stejných bucketů a ověření
evaluatoru se serverovou baseline. Další sweep ani změnu runneru tento report
nezahajuje. Tajná URL není součástí evidence.

## Kontrola evidence a materiální omezení

Spusť `python3 research/r2_opus_e_k1_20261107/verify_evidence.py` z kořene tohoto
checkoutu. Audit znovu porovnává skutečné runner outcomes a uložené replaye,
AST kandidáta, seedové masky a hranice každého zaznamenaného okna. Výsledek:
**24/24 shod PnL na haléř**, shodný původní K1 bez placebo větví, deset různých
masek i deset různých PnL průběhů pro každé placebo. SHA zdrojů jsou v
[verification.json](results/verification.json). To ověřuje uloženou evidenci,
nikoli novou ziskovost nebo shodu vzdáleného evaluatoru. `catalog --check`
vrací `{"stale": []}`. Kontrola native importu uspěla v pracovním adresáři leadu;
vlastní checkout nemá native build a pro ekonomické běhy se nepoužil.

Zdrojové runner ID pro WF: TSL0 `20261107T200419379116Z-856547763c07`, noimp
`20261107T203420243873Z-54d732f88709`, noflip
`20261107T203702510241Z-f76ae8ee306f`, K1
`20261107T203857195521Z-9384d1d9921f`. V zadání a předregistraci byla prohozena
identita PK běhů: **TSL0 je `20261107T203420287788Z-d80db8b68069`, K1 je
`20261107T203857191109Z-b9b484338227`**. Audit používá správné identity a ověřil
shodu koeficientů i interceptu obou PK fitů pro bloky 1–2.

Další meze původního návrhu:

- Matching je pouze přes součet pěti foldů. Nevyrovnává každý fold, stranu,
  přesný spread ani intenzitu volatility. Výsledné stavy jsou navíc ovlivněné
  předchozími náhodnými zásahy a inventory. PASS pro MAX_IMPROVE platí vůči
  tomuto konkrétnímu agregátně srovnanému placebu.
- `kind` objednávky označuje její umístění vůči touch při odeslání. Tabulka
  současně používá spread těsně před fillem. Nejde přesně o klasifikaci ceny
  fillu vůči touch v okamžiku fillu.
- `run.py` pro horizont za koncem foldu použije poslední dostupný mid. Část
  hodnot označených 30s tedy má kratší horizont. Z agregátů nelze opravit
  jejich počet ani zkreslení bez nových raw časových záznamů.
- `summarize.py` umí vydat nominální verdikt i z neúplného počtu seedů a
  nekaskáduje neplatný joint matching do F4+F5. Finální audit vyžaduje všech
  deset původních seedů a report uvádí tato dvě okna pouze popisně.

Rozhodnutí: zachovat původní mechanismy a výsledky jako vývojovou evidenci.
MAX_IMPROVE má podporu vůči popsanému placebu. K1 ani NOFLIP touto prací
nejsou potvrzeny; A1 zůstává nedokončené. Registraci a případnou integraci
tohoto worker branch do hlavní kampaně vlastní lead. Nic nebylo submitováno.
