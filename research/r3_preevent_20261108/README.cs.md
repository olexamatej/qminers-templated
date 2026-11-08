# R3: order book před skoky a naše reakce

Autor: Matyas (Padias) / `claude-opus-5-5` / effort neuvedeno, 8. 11. 2026.
Data: R3 `1021586b…`, jen train `[0, 3600)` s (prefix `awk $1<3600`, SHA-256 `792f2dbf…`). Validation/test nečteny.
Jde o diagnostiku, ne o důkaz pro strategii. Nic se nepromuje ani neodesílá.

Otázky: (1) reagují C003/C006 na skoky správně, (2) je v knize před skokem signál, který nezachytáváme.
Skoky jsou katalog K10 z [r3_peaks](../r3_peaks_20261108/README.cs.md): 150 pohybů ≥10 ticků za ≤2 s. `ts` je začátek pohybu (poslední extrém před `t0`, známý jen zpětně), `t0` je první callback, kdy pohyb dosáhne K (kauzální).

## Postup

| Krok | Skript | Výstup |
| --- | --- | --- |
| Instrumentovaný native replay: kniha po callbacku (L1, hloubka 3/20 ticků, toky, proxy cancelů a insertů) + `pred`, `fv`, režim, inventář, naše kotace | `scripts/record.py c003\|c006` | scratch `c00x.npz`. Reprodukuje 330 084.76 / 341 238.56 přesně |
| Reakce na skoky, featury před `ts` vs. kontrola, rezidua vůči forecastu | `scripts/analyze.py [... extra]` | `results/analysis.json`, `results/extra.json`, `results/reaction_events.json` |
| Držet směr skoku po `t0`? | `scripts/post.py` | `results/post.txt` |
| Špatná strana po vyprázdnění knihy | `scripts/stuck.py` | `results/stuck.txt` |
| Rozpad fills proti skoku, test forecastu bez selekce | `scripts/against.py` | `results/against.txt` |
| Sklon forecastu podle hazardu (bez labelů událostí) | `scripts/hazard_slope.py` | `results/hazard_slope.txt` |
| Reziduum krátkého momenta podle režimu | `scripts/mom_resid.py` | `results/mom_resid.txt` |

Kontrola = mřížka 50 ms mimo `[ts−3 s, t0+5 s]` všech skoků. Všechny featury jsou kauzální v čase vzorku.

## 1. Reagujeme správně? Benchmark reakce

Podíl skoků, kdy inventář drží směr skoku (`inv·dir > 0`):

| | 0.5 s před `ts` | `ts` | `t0` | `t0`+1 s | forecast správně v `ts` / `t0` |
| --- | ---: | ---: | ---: | ---: | ---: |
| C003 | 46 % | 40 % | 87 % | 57 % | 57 % / 93 % |
| C006 | 50 % | 41 % | 89 % | 57 % | 55 % / 91 % |

- **Na začátku skoku jsme na špatné straně v ~55 % případů a plně proti (−100) v 51–56 %.** Směr před startem je pro model hod mincí.
- **Během pohybu se model otočí.** Kde nebyl srovnán v `ts`, je plně srovnán v mediánu ~1.0 s před `t0` (pohyby trvají medián 1.5 s). Holding PnL v `[ts−0.5 s, t0]` zachytí 70 % (C003) a 76 % (C006) oracle.
- **Po `t0` reaguje model správně.** Kontrafaktuál „držet +100 ve směru skoku H ms po `t0`“ (`post.py`) u skoků, kde už srovnaní jsme, vždy prohrává s tím, co model dělá: −2k (250 ms), −6k (500 ms), −13k (1 s), −44k (2 s) na K10. Kladný rozdíl na 100–500 ms vzniká jen u 10–19 % nesrovnaných skoků, kde by to znamenalo take ve vakuu, a to už podle anatomie r3_peaks nevychází. Pokles srovnání na 57 % v `t0`+1 s je správné vybírání zisku, ne chyba.
- **Uvíznutí na špatné straně (`stuck.py`).** Po doplnění knihy (spread ≤3) ukazuje forecast ve směru skoku v 91–100 % případů. Inventář zůstane špatně jen u 4 skoků K30 (474, 959, 2617, 3407 s). Okamžité srovnání na touch by ale přidalo jen +250 / −100 ticků·lot za 1 / 5 s (C006 +449 / +63): škoda vznikne ve vakuu, než se kniha doplní. Nečinnost modelu je tu správná.

Benchmark PnL v oknech skoků (`[t0−2 s, t0+5 s]`, výhradní atribuce ze scorecardu r3_peaks) podle typu skoku:

| skupina | n | C003 | C006 | r2-regime | joint6 | ifj | laneH-T | oracle 1 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rychlé <300 ms | 8 | −300 | 1 695 | −2 075 | −19 684 | −20 532 | 2 598 | 31 897 |
| 300–1000 ms | 20 | 40 180 | 40 440 | 34 228 | 31 456 | 25 006 | 35 507 | 54 884 |
| pomalé ≥1 s | 122 | 186 216 | 193 030 | 181 063 | 187 880 | 174 983 | 185 563 | 289 692 |
| skrytý insert | 8 | −408 | 2 034 | −9 067 | −16 543 | −29 776 | 12 075 | 47 105 |
| celkem | 150 | 226 096 | 235 165 | 213 216 | 199 652 | 179 457 | 223 668 | 376 473 |
| ztrátové skoky | | 10 | 6 | 12 | 15 | 17 | 8 | 0 |

Mezera C003 k oracle (150k) je ze 69 % v pomalých kaskádách (103k), z 21 % v 8 rychlých vakuových skocích (32k) a z 10 % ve středních (15k).

### Kde přesně ztrácíme (C003, `against.py`)

Změny inventáře proti skoku v `[ts, t0]`, markout k `t0`+1 s:

| typ | forecast | loty | markout | za lot |
| --- | --- | ---: | ---: | ---: |
| pasivní fill | proti skoku | 1 149 | −38.9k | −34 |
| pasivní fill | se skokem | 763 | −17.1k | −22 |
| take | proti skoku | 6 231 | −37.6k | −6 |
| take | se skokem | 53 | −0.8k | −15 |

Mimo skoky má změna inventáře markout +0.35 ticku/lot. Ztrátu nesou (a) pasivní kotace, přes které skok projede (1.9k lotů, −56k), a (b) takes podle forecastu do poklesu těsně před obratem (6.2k lotů, −38k). Bod (a) už řešil guard v lane 4 (WF +0.9 %) a pull na alarm v lane H. Bod (b) je důsledkem bodu 2 níže.

## 2. Je v knize před skokem signál?

**Hazard ano, směr ne.**

Kdy skok přijde (AUC skok do 200 ms vs. kontrola): režim 0.92, pohyb za 1 s 0.83, hloubka do 20 ticků 0.92 (před skokem je kniha tenká: průměr log hloubky 8.4 vs. 9.3), spread 0.76 (1.85 vs. 1.09), tenký touch 0.77, frekvence callbacků 0.72. Volatile režim strategie už pokrývá 89 % pre-jump okamžiků (kontrola 5 %), takže hazard je zachycený.

Kam skok půjde (AUC směru v `ts`−200 ms, 150 skoků, SE ≈ 0.047):

| featura | −1000 ms | −500 | −200 | −50 | reziduum vůči forecastu H1→H2 / H2→H1 |
| --- | ---: | ---: | ---: | ---: | --- |
| touch imbalance | 0.42 | 0.52 | 0.51 | 0.58 | +0.01 / +0.02 |
| imbalance 3 úrovní | 0.47 | 0.50 | 0.51 | 0.52 | 0.00 / −0.03 |
| imbalance 20 ticků | 0.43 | 0.42 | 0.41 | 0.40 | −0.04 / −0.05 |
| signed flow 100 ms | 0.56 | 0.44 | 0.45 | 0.54 | +0.05 / +0.02 |
| cancel imbalance 500 ms | 0.49 | 0.65 | 0.56 | 0.51 | +0.02 / +0.04 |
| úbytek touch 500 ms | 0.41 | 0.57 | 0.53 | 0.56 | 0.00 / 0.00 |
| forecast C006 (`pred+fv`) | 0.48 | 0.43 | 0.36 | 0.45 | — |

- Žádná viditelná featura nedá stabilní směr přes zpoždění. Jednotlivé buňky kolem 0.35 nebo 0.65 jsou mezi ~90 testy na úrovni šumu. Společný ridge model ze všech 11 knižních featur (fit H1, test H2 a naopak) má mimo vzorek AUC 0.44–0.60, tedy kolem 0.5.
- Forecast 200 ms před `ts` ukazuje proti skoku (AUC 0.36). To je selekce, ne chyba: `ts` je z definice lokální extrém, takže cena do něj padá a forecast ten pokles správně předpovídá. Test bez labelů událostí (`hazard_slope.py`) to potvrzuje. Ve volatile režimu je sklon budoucího pohybu na forecast 1.41 (1 s) a 1.82 (2 s), stejně v H1 i H2 a ve všech pásmech hloubky a spreadu. Forecast se ani v tenké knize neotáčí, spíš je podškálovaný.
- Jediné reziduum nad prahem 0.05 v obou polovinách je krátké momentum (pohyb midu za 100–500 ms, korelace −0.06 až −0.09, `mom_resid.py`). Je to **jen calm režim**: korelace −0.07…−0.19, fade edge +0.3 ticku/lot před náklady. Ve volatile je nulové (−0.02…0.00). Nesouvisí se skoky, je menší než půl spreadu a odpovídá mechanismu `X_EXH_FADE` z lane X (f4: +1.6k v souvislém replayi, WF −22, 2/5).

## Závěr

1. Na skoky reagujeme správně ve všem, co je z veřejného streamu vidět. Otočení během pohybu je rychlé a výstup po `t0` je lepší než kontrafaktuální držení. Kniha se po vakuu nevyplatí dohánět.
2. Před startem skoku není ve viditelné knize (L1–L20, toky, cancely, inserty) směrový signál, který bychom nezachytili. Hazard ukazují tenká kniha, spread a frekvence; ten už model má přes volatile režim.
3. Zbývající mezera je (a) 8 rychlých vakuových skoků se skrytým hlubokým insertem (32k, lane H: signál existuje, ale přesnost 6 %) a (b) kvalita forecastu během pomalých kaskád (103k, strop podle betC). Nový lane by měl jít do forecastu během kaskády, ne do signálu před skokem ani do exekuce po něm.

Nové strategické běhy jsem nespouštěl, protože žádná z testovaných změn nebyla dost slibná, aby stála za další WF screen.
