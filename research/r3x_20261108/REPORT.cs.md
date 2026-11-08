# R3x 2026-11-08: párové vyhodnocení, audit rozhodnutí a 10 rychlých experimentů

**Kdo:**
- Dominik Huml, lead a vyhodnocení: `claude-opus-5-5`, effort xhigh.
- Implementace (#2, #3, #7, #10): `gpt-6.1-sol`, reasoning medium.

**Rozsah dat:**
- R3 dataset `1021586b…`. Používá se train [0, 3600) a validation [3600, 4800); validation povolil uživatel.
- Test [4800, 6000) tato práce neotevřela. Čísla z celé pásky jsou převzatá z Matyasových replayů (`experiments/r3-20261108-005800z-r2regime-transfer/full-tape/`).
- Nic se nesubmitovalo.

**Stav doporučení:** tento report doporučený kandidát **nemění**. Kandidátem zůstává **C003**, viz [opravu](../../sprint/R3_CANDIDATE_CORRECTION.cs.md). C006 slouží níže jen jako referenční základ párových srovnání.

## 1. Protokol (jednotný pro všechny linie)

**Harness:** [`harness/eval_cand.py`](harness/eval_cand.py). Každá konfigurace se přehraje na nativním enginu s rozehřátou knihou a čerstvým účtem v těchto oknech:
- train [0, 3600);
- validation [3600, 4800);
- 5 walk-forward foldů [1350 + 450k, +450) pro k = 0 až 4.

**Ověření harnessu:**
- Reprodukuje oficiální WF bajtově: C003 217 012, C005 215 315, C006 221 018.
- Reprodukuje souvislý train C003 330 084,76.

**Referenční C006** (`strategy_C006.py`, sha `daf1eb82…`):

| Okno | PnL |
|---|---:|
| train | 341 238,56 |
| validation | 103 492 |
| WF Σ | 221 018 |
| foldy | 27 644 / 44 552 / 74 093 / 28 172 / 46 557 |

**Verdikt** je fixní a stanovený předem:
- **PASS:** ΔH1 > 0, ΔH2 > 0, Δval > 0, ΔWF ≥ 0 a lepší aspoň ve 3/5 foldech.
- **STRONG:** PASS a navíc párové t ≥ 2 přes 80 minut (60s bloky z train a validation).

**Parita:** každá linie s vypnutým přepínačem musí reprodukovat C006 přesně (`--parity`). Prošla u #2, #3 a #7, u C008 v obou směrech a u faktoriálu.

## 2. Kalibrace a mimo-vzorková kontrola (existující záznamy)

**Kalibrace na Arénu.** joint6 v Aréně dal 862 806, což je 2,01× lokální celé pásky (429 024). Ostatní poměry sedí:
- fills 2,07×;
- objem 2,05×;
- PnL na lot 0,36 proti 0,37.

Aréna se tedy chová jako zhruba 200 minut téhož trhu. Je to odvozené; složení pásky Arény neznáme.

**PnL na [3600, 6000).** Spočteno jako celá páska minus souvislý train. Je to deterministické a kauzální, takže rozdíl odpovídá přesně, až na hranici okna. Validation a test jsou už otevřené, nejde tedy o nedotčený holdout.

| Model | Train 60 min | WF Σ | [3600, 6000) 40 min | proti joint6 |
|---|---:|---:|---:|---:|
| joint6 | 244 986 | 165 590 | 184 038 | — |
| r2-regime (C001) | 316 057 | 206 293 | 192 341 | +4,5 % |
| C004 (guard A+B) | 323 457 | 208 133 | 206 218 | +12,1 % |
| C003 | 330 085 | 217 012 | 216 348 | +17,6 % |
| C002 | ≈333 775 | 215 759 | ≈214 587 | +16,6 % |
| C005 (C003 + guard A+B) | 329 631 | 215 315 | 226 191 | +22,9 % |
| C006 (C003 + DMR) | 341 239 | 221 018 | 224 756 | +22,1 % |
| C007 (C003 + D) | 332 178 | 219 582 | 215 031 | +16,8 % |

Co z toho plyne:
- Výhoda r2-regime proti joint6 je mimo train převážně pryč: +29 % na train, ale jen +4,5 % mimo něj.
- Fair value z cen nových orderů mimo vzorek drží: C003 je proti C001 o +24k lepší.
- **C006 proti C003 mimo train:**
  - [3600, 6000): +8 408. Validation (čerstvý účet) +2 010, takže na test zbývá zhruba +6,4k. Je to přibližné, protože se liší inventář na hranici okna.
  - C006 byl promován dřív, než byl jeho test známý (replay Padi142, commit `64d41450b`). Je to tedy skutečná mimo-vzorková kontrola, ne výběr.
  - Znaménko je kladné ve všech čtyřech segmentech: H1, H2, validation i test.
  - Hrubé párové t přes 120 minut je ≈ 2,0. Odhad vychází z párového SD na 60s blok ≈ 900 z train a validation.
  - Rozhodnutí C003, nebo C006 patří Dominikovi. Tato evidence oslabuje důvod opravy („mimo train jen validation +2,0k“).

## 3. Faktoriál 2³ na C003: DMR × guard A × guard B

Pojmy:
- **DMR:** reziduální člen forecastu z bet A (předzvěst skoku a momentum 1 s a 10 s).
- **Guard A:** ve volatilitě kotovat jen na touchi a nejvýš 50 lotů.
- **Guard B:** stáhnout kotace při předzvěsti skoku (insert ≥ 8 ticků za touchem).

C008 vzniklo 3-way merge (C006 + guard z C005). Parita: guard off = C006 a DMR off = C005, obojí přesně.

| Buňka (DMR, A, B) | Soubor | Train | Val | WF Σ |
|---|---|---:|---:|---:|
| 000 | C003 | 330 085 | 101 482 | 217 012 |
| 100 | C006 | 341 239 | 103 492 | 221 018 |
| 001 | F001 | 329 594 | 101 700 | 216 351 |
| 010 | F010 | 327 005 | 107 634 | 212 843 |
| 011 | C005 | 329 631 | 108 252 | 215 315 |
| 101 | F101 | 340 804 | 103 537 | 220 049 |
| 110 | F110 | 337 330 | 111 354 | 217 240 |
| 111 | C008 | 338 937 | 111 036 | 217 885 |

Hlavní efekty (průměr přes 4 páry):

| Komponenta | Train | Val | WF |
|---|---:|---:|---:|
| DMR | +10 499 | +2 588 | +3 667 |
| Guard A | −2 205 | +7 016 | −2 787 |
| Guard B | +827 | +141 | +372 |

**Jak to číst:**
- DMR je kladné ve všech 12 párech. Páry ale sdílejí stejná data, takže to dokazuje aditivitu efektu, ne jeho zobecnění.
- Čistá mimo-vzorková evidence pro C006 je jen validation +2,0k s nepárovou SE kolem 16k. Výběr přitom proběhl zhruba z 80 variant.
- Oprava doporučení na C003 je proto obhajitelná.

## 4. Audit rozhodnutí C006

Nástroj [`tools/decision_audit.py`](../../tools/decision_audit.py) (#10) reprodukuje čísla níže přesně. Jsou to markouty v ticích na lot. Markout ale **není zisk politiky**, viz `docs(research): record why fill markout is not policy profit`.

| Skupina fillů (train) | Fills | 1 s | 5 s | Σ 5 s | Val, 1 s |
|---|---:|---:|---:|---:|---:|
| Takes (IOC) celkem | 5 703 | +0,81 | +1,10 | +334 088 | +0,87 |
| „Pozdní“ take: cena už jela 2,5–5 ticků naším směrem | 550 | +1,95 | +2,33 | +41 522 | +1,32 |
| Rychlá otočka (do 0,5 s po opačném take) | 1 095 | +1,52 | +2,09 | +117 788 | +1,16 |
| Slabý signál (spodní čtvrtina \|pred\|) | 1 431 | +0,52 | +0,76 | +52 844 | +0,16 |
| Pasivní filly celkem | 3 913 | +0,10 | −0,12 | −31 942 | +0,06 |
| Pasivní fill, který snižuje \|inv\| | 2 816 | +0,10 | −0,18 | −42 016 | — |
| Zastaralá pasivní kotace (pohyb proti ní za 250 ms) | 303 | −0,37 | −1,42 | −44 548 | −0,48 |

**IOC:** 2 157 odeslaných, vyplnilo se 84 % lotů. Nevyplněné loty by měly markout +1,15 za 1 s.

**Skoky ≥20 ticků za 2 s:** C006 stál na správné straně ve 25/32 případů na train a ve 12/13 na validation.

**Závěr:** pozdní vstupy a rychlé otočky nejsou na R3 chyba, jsou to naše nejlepší takes. Lekce „nereagovat na každý pohyb“ z R2 neplatí pro takes. Pro pasivní kotace se ji pokusily převést experimenty #2 a #3 (sekce 5).

## 5. Experimenty (všechno proti C006, stejný harness)

| # | Konfigurace | Δtrain | ΔH1 | ΔH2 | Δval | ΔWF | foldy | t60 | verdikt |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | IOC slip +1 tick (takes i VT) (`X01_slip1`) | −29 678 | −14 084 | −15 594 | −7 894 | −19 696 | 0/5 | −6.47 | FAIL |
| 1 | IOC slip +2 (`X01_slip2`) | −33 539 | −14 733 | −18 806 | −9 244 | −23 438 | 0/5 | −6.40 | FAIL |
| 1 | slip +1 jen volatilní takes (`X01_vslip1`) | −16 438 | −7 197 | −9 241 | −4 633 | −11 688 | 0/5 | −3.80 | FAIL |
| 2-proxy | ENTRY_U −0,5 (`X02_entu05`) | −2 045 | −291 | −1 754 | −623 | −1 729 | 1/5 | −1.63 | FAIL |
| 2-proxy | ENTRY_U −1,0 (`X02_entu10`) | −1 947 | −255 | −1 692 | −1 019 | −1 284 | 2/5 | −1.67 | FAIL |
| 2 | hold \|pred\|≥0,3 (`hold030`) | −25 332 | −18 394 | −6 938 | +462 | −6 707 | 0/5 | −2.29 | FAIL |
| 2 | hold 0,6 / 0,9 / 0,6 jen klid | 0 | 0 | 0 | 0 | 0 | — | — | beze změny (překrývá existující `PULL_TH = 0,6`) |
| 3 | stale 1 tick / 250 ms, hold 100 ms (`s1h100`) | −8 567 | −4 106 | −4 461 | +13 467 | −3 231 | 2/5 | +0.41 | FAIL |
| 3 | stale 1 tick, hold 300 ms (`s1h300`) | −11 312 | −2 295 | −9 017 | +12 563 | −12 301 | 1/5 | +0.08 | FAIL |
| 3 | stale 2 ticky, hold 100 ms (`s2h100`) | −2 683 | −1 773 | −910 | +4 774 | −1 368 | 1/5 | +0.43 | FAIL |
| 3 | stale 2 ticky, hold 300 ms (`s2h300`) | −4 344 | −2 370 | −1 974 | +4 687 | −2 800 | 0/5 | +0.07 | FAIL |
| 3-úzký | stale 3 ticky / 100 ms, 3 / 250 ms, 4 / 100 ms, 5 / 250 ms | −5 až −572 | ≈0 | ≈0 | −66 až +170 | −596 až 0 | ≤1/5 | — | FAIL (spouštěč skoro nevystřelí) |
| 4 | práh takes v klidu 1,0 (`X04_calm100`) | −1 951 | −2 673 | +722 | +360 | +1 641 | 3/5 | −0.45 | FAIL |
| 4 | práh takes v klidu 1,2 (`X04_calm120`) | −16 937 | −13 526 | −3 411 | −1 871 | −3 641 | 1/5 | −3.15 | FAIL |
| 5 | guard A vol>1,1 (`X05_ga110`) | −12 504 | −2 699 | −9 805 | +7 767 | −10 300 | 2/5 | −0.48 | FAIL |
| 5 | guard A vol>1,25 (`X05_ga125`) | −2 943 | −525 | −2 418 | +6 108 | −3 029 | 0/5 | +0.57 | FAIL |
| 5 | guard A vol>1,4 (`X05_ga140`) | −105 | +301 | −406 | +547 | +188 | 3/5 | +0.45 | FAIL |
| 5 | guard A vol>1,5 / 2 / 3 | 0 | 0 | 0 | 0 | 0 | — | — | beze změny (`VG_TH = 1,5` už kotace stahuje) |
| 9 | VT cooldown 0 ms (`X09_vcool0`) | +1 386 | +1 295 | +91 | +277 | +223 | 4/5 | +1.80 | **PASS** |
| 9 | VT cooldown 20 ms (`X09_vcool20`) | +1 359 | +1 268 | +91 | +277 | +223 | 4/5 | +1.79 | **PASS** |
| 9 | take cooldown 100 ms (`X09_tcool100`) | +1 474 | +1 289 | +185 | −254 | +274 | 3/5 | +0.92 | FAIL |

Ostatní linie:
- **#6 (refit FV na celém train):** uzavřelo hlavní vlákno, validation +0,9 % (šum).
- **#8 (ladder filtr v QI):** vypuštěno, protože lane E na C003 už dala −3 720.
- **#7 (gap-pull guard):** výsledek doplní sekce 7.
- **#10:** nástroj z kapitoly 4.

Úplné řádky včetně sha256 jsou v [`summaries/`](summaries/), soubory variant ve [`variants/`](variants/) a výstupy delegátů v [`../r3x_hold/`](../r3x_hold/) a [`../r3x_stale/`](../r3x_stale/).

## 6. Profil ochran pasivních kotací: pojistka

| Varianta | Okno | Δ | Top-3 minutové bloky | Zbytek | Bloky +/− |
|---|---|---:|---:|---:|---|
| stale `s1h100` | val | +13 467 | +14 344 (t≈4320 s: +10 585; t≈3720 s: +4 597) | −877 | 5 / 12 z 20 |
| stale `s1h100` | train | −8 567 | −2 300 | −6 267 | 13 / 38 z 60 |
| guard A (F110) | val | +7 862 | +8 742 (t≈3720 s: +5 399) | −880 | 8 / 9 z 20 |
| guard A (F110) | train | −3 909 | +1 299 | −5 208 | 14 / 36 z 60 |
| C008 (guard A+B) | val | +7 544 | +8 742 | −1 198 | 10 / 10 z 20 |
| C008 (guard A+B) | train | −2 302 | +3 672 | −5 974 | 20 / 37 z 60 |

**Co profil ukazuje:**
- Ochrany v běžných minutách průběžně stojí zhruba 100–150 za minutu.
- Vracejí se jen v 1–2 velkých událostech. Na validation to byly t ≈ 3720 s a ≈ 4320 s; v druhém případě C006 stál na špatné straně a ztratil −10k.
- Úzké spouštěče (≥3 ticky) pojistku nezlevní, protože skoro nevystřelí.

**Vyplatí se, jen když velké skoky na špatné straně přijdou zhruba jednou za 40–60 minut:**
- na train byla taková událost asi 1 za hodinu, na validation 2 za 20 minut;
- na testu je podle Matyasovy celé pásky efekt C005 proti C003 asi +3k.

Jde tedy o rozhodnutí o riziku, ne o prokázané zlepšení.

## 7. #7 gap-pull guard na C006

Gap-pull je hidden-insert guard od LufyCZ portovaný na C006 (worker gpt-6.1-sol medium, [výsledky](../r3x_gappull/RESULTS.cs.md)). Parita `gp_off` sedí přesně.

| Konfigurace | Δtrain | ΔH1 | ΔH2 | Δval | ΔWF | foldy | t60 | verdikt |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `gp_h50` (hold 50 ms) | −5 259 | −3 664 | −1 595 | +15 530 | −2 387 | 0/5 | +0.85 | FAIL |
| `gp_h200` (hold 200 ms) | −9 645 | −3 443 | −6 202 | +15 386 | −20 914 | 1/5 | +0.23 | FAIL |
| `gp_h200m2` (GP_MIN 2) | −1 397 | −1 612 | +215 | +4 666 | −172 | 3/5 | +0.68 | FAIL |
| `gp_h200shift` (placebo, posun o 2 s) | −5 364 | −9 120 | +3 756 | **+16 540** | −471 | 1/5 | +0.77 | FAIL |

**Placebo vydělá na validation stejně jako skutečný guard.** Zisk tedy nedělá přesné načasování před skokem, ale menší pasivní expozice během aktivních epizod. Na R3 kaskádách se skok obvykle rozvíjí ~3,5 s, takže pull posunutý o 2 s pořád spadne do téže epizody.

Pasivní ochrany zkoušené dnes mají všechny stejný profil: validation +4,7k až +16,5k, train −1,4k až −9,6k, WF ≤ 0. Patří sem:
- guard A;
- stale-cancel;
- gap-pull;
- placebo gap-pullu.

## 8. Závěry

1. **Lokální simulace odpovídá Aréně (×2)** a přijaté změny drží mimo vzorek ve směru, s menší velikostí.
2. **Vyvráceno:**
   - agresivnější IOC (slip): t ≈ −6,5;
   - hold pasivní strany pod `PULL_TH`;
   - vyšší práh takes v klidu;
   - úzké stale spouštěče.
3. **Markout ukazuje, kde hledat, ne kolik se vydělá.** Tři „poolové“ hypotézy (#1 +45 až 66k, #2 −42k, #3 −44k) replay nepotvrdil.
4. **Jediný PASS je kratší cooldown ve volatilitě:** +0,4 %, t ≈ 1,8, stejné znaménko ve všech oknech. Je malý a stojí na hraně šumu.
5. **Ochrany pasivních kotací jsou jeden a týž mechanismus:** méně pasivní expozice v aktivních epizodách. Patří sem guard A, stale-cancel, guard A+B, gap-pull i jeho placebo. Na validation vydělávají +5k až +16k, na train ztrácejí −1k až −10k. Načasování spouštěče nehraje roli, jak ukazuje placebo. Je to sázka na typ trhu, ne zlepšení, a o zařazení rozhoduje uživatel. Nejlevnější je `gp_h200m2`: train −1,4k, WF −0,2k, validation +4,7k.
6. **Doporučený kandidát v repu je C003.** C006 vede ve všech segmentech: H1, H2, validation +2,0k i test ≈ +6,4k. Na [3600, 6000) je to +8,4k a párové t ≈ 2 přes 120 minut. Test je pro C006 skutečně mimo vzorek, protože C006 byl vybrán dřív. Finální výběr patří Dominikovi.

## Reprodukce

```bash
# Kandidát proti C006: train, validation a 5 foldů, max 2 procesy
QM_SPRINT=<checkout s native buildem a data/round3.csv> python3 research/r3x_20261108/harness/eval_cand.py --name X --cand <abs.py> --jobs 2
# Parita přepínače
python3 research/r3x_20261108/harness/eval_cand.py --name X_off --cand <abs.py> --parity
# Audit rozhodnutí
.venv/bin/python tools/decision_audit.py --strategy <file.py> --start 0 --end 3600 --out /tmp/audit
```

Skripty jednorázových analýz (faktoriál, párové bloky, audit, skoky) jsou ve [`scripts/`](scripts/).
