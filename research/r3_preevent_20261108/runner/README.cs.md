# Lane P: experimenty z pre-jump analýzy na C006 (runner)

Padias / `claude-opus-5-5` / effort neuvedeno, 8. 11. 2026 ~03:00–03:10 UTC. Uživatel zadal: „vymysli pár experimentů a spusť je na remote pipeline“.
Báze: C006 `strategies/hybrid_mm_r3_regime_fv_dmr.py` (`daf1eb82…`, Arena final, public 979 833) + přepínače `P_*` v [`p_base.py`](p_base.py). Všechny vypnuté = C006.
Parita: lokální souvislý replay train P00 = **341 238.56** (C006). Runner WF P00 = **194 618.53**, totéž co dřívější C006 kontrola.
Protokol: runner, 5-fold expanding WF, train `[1095, 3600000000)` µs, počáteční frakce 0.375. Full-tape fáze byla na runneru vypnutá. Pravidlo přijetí (sprint): ≥ +2 % WF, ≥ 3/5 foldů, obě poloviny train lepší, penalizace neroste.

## Hypotézy (z [pre-jump analýzy](../README.cs.md), hodnoty pevně předem)

| skupina | varianty | mechanismus |
| --- | --- | --- |
| Hazard gate | P01–P07 | Kniha před skokem je tenká a spread široký (AUC 0.92 / 0.76). Dřívější vstup do volatile stavu (stažení pasivních kotací) má omezit pasivní fills proti skoku (−56k na train). Spouštěče: spread ≥ 3/4, skok midu v jednom update ≥ 3/5, viditelná hloubka do 20 ticků < 6000/7500 lotů; držení 500 ms (P07 1.5 s). |
| Calm fade | P08–P10 | V calm režimu má oboustranný posun úrovně za 500 ms záporné reziduum vůči forecastu (corr −0.14…−0.19 v obou polovinách). `pred -= k·posun`, k = 0.1/0.25/0.5. |
| Škála forecastu | P11–P13 | Sklon pohybu na forecast je ve volatile 1.41 (podškálovaný) a v calm 0.79 (přeškálovaný). Ekvivalent: VT_TH 0.4/0.35, TAKE_TH 1.05. |

## Výsledky (runner WF)

Joby jsou v [`jobs.txt`](jobs.txt), celé záznamy v [`runner_results.jsonl`](runner_results.jsonl), tabulku vypisuje `table.py`.

| var | WF | Δ vs P00 | Δ % | foldy | penalizace | Δ po foldech |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| P00 | 194 619 | 0 | 0 | — | 410 | |
| P01 spread ≥3 | 173 782 | −20 837 | −10.71 | 2/5 | 310 | −17333 / +1090 / +5072 / −1102 / −8564 |
| P02 spread ≥4 | 180 015 | −14 604 | −7.50 | 2/5 | 410 | −14097 / +2358 / +4978 / −612 / −7231 |
| P03 skok ≥3 | 194 619 | 0 | 0 | 0/5 | 410 | identické |
| P04 skok ≥5 | 194 619 | 0 | 0 | 0/5 | 410 | identické |
| P05 hloubka <6000 | 177 392 | −17 227 | −8.85 | 2/5 | 410 | −14946 / +3025 / +4976 / −1044 / −9238 |
| P06 hloubka <7500 | 169 233 | −25 386 | −13.04 | 2/5 | 414 | −16113 / +2765 / +4781 / −4580 / −12239 |
| P07 spread ≥3, 1.5 s | 169 353 | −25 266 | −12.98 | 2/5 | 310 | −20424 / +1816 / +5175 / −3167 / −8666 |
| P08 fade 0.1 | 194 126 | −493 | −0.25 | 3/5 | 310 | −342 / +65 / +181 / +403 / −800 |
| **P09 fade 0.25** | **196 231** | **+1 612** | **+0.83** | **5/5** | 250 | +303 / +466 / +441 / +232 / +170 |
| P10 fade 0.5 | 185 420 | −9 199 | −4.73 | 0/5 | 360 | −1560 / −1413 / −1318 / −2118 / −2790 |
| P11 VT_TH 0.4 | 192 802 | −1 817 | −0.93 | 1/5 | 360 | +401 / −497 / −601 / −728 / −392 |
| P12 VT_TH 0.35 | 191 093 | −3 526 | −1.81 | 1/5 | 360 | +18 / −345 / −1453 / −1315 / −431 |
| **P13 TAKE_TH 1.05** | **197 635** | **+3 016** | **+1.55** | 3/5 | 310 | −1077 / +2618 / −145 / +733 / +887 |

- **Hazard gate: NE.** Každý dřívější vstup do volatile stavu stojí 7–13 %. Fold 2–3 mírně vyhrává, ostatní výrazně prohrávají: stažení pasivních kotací ve všech hazardních chvílích stojí víc, než ušetří u skoků. P03/P04 jsou identické s kontrolou, protože každý takový skok už spouští stávající RV gate.
- **Volatile škála: NE.** Nižší práh takes ve volatile škodí, i když forecast pohyb podceňuje. Další takes platí spread v řidší knize.
- **Calm fade 0.25 (P09): +0.83 %, 5/5 foldů, nižší penalizace.** Malý, ale konzistentní zisk. Pod prahem 2 %.
- **Calm TAKE_TH 1.05 (P13): +1.55 %, 3/5 foldů.** Pod prahem 2 %.

## Vlny 2–4 (nový tunel, ~03:15–03:40 UTC)

Joby jsou v `jobs2.txt`–`jobs4.txt` a záznamy v `runner_results2.jsonl`–`runner_results4.jsonl`. Báze B = `sprint/laneB/fc75_os100.py` (FLIPCAP 75 + ORDER_SIZE 100), báze H = `sprint/laneB/C5_fc75_os100.py` (+ alarm na skrytý insert). Patch `make_p.py` přidá na libovolnou C006 bázi stejné přepínače P. Kontroly B00 = 196 238 a H00 = 205 466 přesně odpovídají runneru lane B.

| var | báze | změna | WF | Δ vs báze | foldy |
| --- | --- | --- | ---: | ---: | ---: |
| Q10 | C006 | fade 0.15 | 195 853 | +0.63 % | 4/5 |
| Q01 | C006 | fade 0.2 | 196 099 | +0.76 % | 4/5 |
| Q02 | C006 | fade 0.3 | 194 389 | −0.12 % | 2/5 |
| Q03 / Q04 | C006 | fade 0.25, okno 300 ms / 1 s | 195 464 / 191 793 | +0.43 / −1.45 % | 2/5, 1/5 |
| Q05 | C006 | TAKE_TH 0.95 | 194 436 | −0.09 % | 2/5 |
| P_t11 | C006 | TAKE_TH 1.1 | 197 395 | +1.43 % | 4/5 |
| Q06 | C006 | TAKE_TH 1.15 | 197 693 | +1.58 % | 3/5 |
| Q07 | C006 | TAKE_TH 1.3 | 193 780 | −0.43 % | 1/5 |
| Q08 / Q09 | C006 | fade 0.25 + TAKE_TH 1.05 / 1.15 | 194 930 / 195 899 | +0.16 / +0.66 % | 3/5, 4/5 |
| B01 | B | fade 0.25 | 197 701 | +0.75 % | 4/5 |
| **B02** | B | TAKE_TH 1.05 | **200 165** | **+2.00 %** | 4/5 |
| B_t11 / B_t115 / B_t12 | B | TAKE_TH 1.1 / 1.15 / 1.2 | 199 668 / 199 381 / 196 515 | +1.75 / +1.60 / +0.14 % | 4/5, 3/5, 2/5 |
| B03 | B | fade 0.25 + TAKE_TH 1.05 | 197 121 | +0.45 % | 3/5 |
| H01 | H | fade 0.25 | 207 085 | +0.79 % | 4/5 |
| **H02** | H | TAKE_TH 1.05 | **209 549** | **+1.99 %** | 4/5 |
| H_t11 / H_t115 / H_t12 | H | TAKE_TH 1.1 / 1.15 / 1.2 | 209 052 / 208 765 / 205 847 | +1.75 / +1.61 / +0.19 % | 4/5, 3/5, 2/5 |
| H03 | H | fade 0.25 + TAKE_TH 1.05 | 206 600 | +0.55 % | 3/5 |

- **Calm TAKE_TH 1.05–1.15 je plató +1.4–2.0 % na všech třech bázích.** Od 1.2 zisk mizí, 0.95 je nula. Většinu dává fold 2 (+2.3–2.9k); fold 1 je vždy mírně záporný (−0.4…−1.1k). Hranici 2 % atakuje jen na bázích z lane B.
- **Calm fade 0.15–0.25 je plató +0.6–0.8 %, 4–5/5 foldů, s nižší penalizací.** Pod prahem.
- **Fade a TAKE_TH se nesčítají**, protože oba ubírají stejné calm takes podle krátkého momenta.
- **H02 (209 549) je nejvyšší WF na runneru**, +7.7 % nad C006. 4.7 % z toho je ale jediný skok 2617 s z alarmu (H00), samotný TAKE_TH přidává +2.0 %.

Verdikt: nic nepromuji. TAKE_TH 1.05 je nejsilnější nový kandidát (plató, 4/5), ale WF zisk +1.5–2 % je na hraně prahu a fold 1 je konzistentně záporný. Další krok: lokální kontrola obou polovin train (běží) a teprve potom případná registrace.

## Kontrola obou polovin train (souvislý replay, ~04:30 UTC)

Runner souvislý replay nedělá, a místní Mac byl přetížený (load ~180). Proto `padak` (`pelisek`, Debian aarch64, 4 jádra), checkout `d5818bc7` s native enginem, prefix train SHA-256 `792f2dbf…`, 3 replaye souběžně. Parita: P00 = **341 238.56** = C006, H00 = **342 176.56** = C006 +938 jako v lane B. Výsledky (pnl, penalizace, fills) jsou v [`continuous_padak.txt`](continuous_padak.txt). Polovina = kumulativní PnL v 1800 s z `pnl.csv`.

| var | PnL | Δ vs báze | H1 Δ | H2 Δ | penalizace |
| --- | ---: | ---: | ---: | ---: | ---: |
| P00 (C006) | 341 238.56 | — | — | — | 715 |
| P13 TAKE_TH 1.05 | 336 035.53 | −5 203 | −6 320 | +1 117 | 610 |
| P_t11 TAKE_TH 1.1 | 333 219.27 | −8 019 | −7 440 | −579 | 639 |
| Q06 TAKE_TH 1.15 | 330 147.53 | −11 091 | −10 139 | −952 | 410 |
| P09 fade 0.25 | 327 736.17 | −13 502 | −8 669 | −4 833 | 658 |
| B02 (B + TAKE_TH 1.05) | 337 680.03 | −5 005 vs B00 | −6 660 | +1 655 | 605 |
| H02 (H + TAKE_TH 1.05) | 337 172.03 | −5 005 vs H00 | −6 660 | +1 655 | 605 |

**Verdikt lane P: NE, lane zavřen.** Žádný kandidát nesplní předem dané pravidlo obou polovin. TAKE_TH 1.05 ztrácí v H1 6–7k a v H2 získává jen +1.1…1.7k. Fade 0.25 ztrácí v obou polovinách, i když ve WF vyhrál 5/5 foldů. Zisk ve WF (+0.8…2 %) je tedy citlivý na cestu a resety účtu, ne robustní. Pozor: H1 obsahuje fit okno FV/R3 `[0, 1350)`, takže je vůči změnám prahů zaujaté ve prospěch báze. Pravidlo ale platí tak, jak bylo stanoveno. TAKE_TH 1.05 zůstává nejvýš jako volba do R4 poolu k přeměření na nových datech.
