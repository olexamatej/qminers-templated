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

Druhá vlna (sousedé P09/P13 a jejich kombinace, `Q01`–`Q10`) nešla odeslat, protože tunel runneru spadl (Cloudflare 1033). Proto běží lokálně jako souvislé replaye train, viz níže.
