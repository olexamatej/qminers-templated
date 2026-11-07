# Opus F: ověření předregistrace R2 kandidátů a protokol jednorázového potvrzení na validation

| Pole | Hodnota |
| --- | --- |
| Kdo / model / effort | Dominik Huml / `claude-opus-5-5` / xhigh, role Opus verifier (review sub-agent) |
| Datum | 2026-11-07 |
| Zdroj | lead checkout `research-r2-information-first` @ `15334b52`, jen čten. Tento worktree je na stejném commitu. |
| Data | R2 `88ff641e…cfb9f4`, jen train `[67, 3600000000)` µs (runner records, `pnl.csv` foldů train) |
| Co jsem neotevřel | validation ani test, ani per-second `pnl.csv` full replayů HB5/V/G. Nic jsem nespustil na páske, nic nesubmitoval. |
| Evidence | `collect_runs.py` → `runs.json` (59 runů kampaně), `recompute_criteria.py` → `criteria.txt`, `k1_blocks.py` → `k1_blocks.txt` |

Reprodukce (z kořene repozitáře):

```bash
D=research/r2_opus_f_protocol_20261107
python3 -I $D/collect_runs.py "$PWD" $D/runs.json
python3 -I $D/recompute_criteria.py $D/runs.json
python3 -I $D/k1_blocks.py "$PWD/experiments/runs"
```

## 0. Shrnutí pro leada a uživatele

1. **Pořadí registrace je v pořádku u všech čtyř revizí.** Každý posuzovaný run byl spuštěn z commitu, který kritérium registroval, a bez sledovaných lokálních změn. Kritérium uložené v `request.json` se shoduje s registrem a platí `hypothesis.created_utc < candidate.created_utc < run.created_utc`. Verdikty v README odpovídají raw outcomes: r6 PASS/PASS, r9 FAIL, r12 INCONCLUSIVE s PK přenosem a r13 PASS.
2. **Registrace před během ale neznamená registraci naslepo.** U r9 byl výsledek A i kontrast VOL21−A předem znám z okenních replayů Opus A. U r12 lead 20 s před registrací integroval F2 replay NOFLIP od Sol6 (ΔF2 +9936). Komponenty kandidáta r13 byly vybrány právě proto, že prošly PK bloky 1–2, takže kontrola K1 na těchto blocích není nezávislá. Mechanismus r6 vznikl z logů F1–F3, což report přiznává.
3. **Na stejném R2 train proběhlo zhruba 77 ekonomických vyhodnocení,** z toho asi 46 různých politik na totožných refit foldech. K1 navíc není maximum: vybral ho filtr kontrol mimo discovery, který vznikl až během hledání.
4. **Zisk K1 nad TSL0 (+37663) tvoří z 97 % pět 60s bloků.** I jeho část ve F4–F5 (+11453) stojí ze 68 % na jediném 60s bloku ve F4 (+7805). Tentýž blok dává +7781 samotné MAX_IMPROVE 0. Část NOFLIP přidává zisk jen ve F2 a mimo něj je nulová až záporná (F1 −3112, F4+F5 −418). Hlavně však snižuje riziko: nejhorší fold se zlepší z −11607 na +662 a maximální DD z 23150 na 13540.
5. **Doporučení: zmrazit K1** (TSL0 + MAX_IMPROVE 0 + NOFLIP_HI) s jedním kauzálním HB25 refitem na celém train. Na validation ho jednou spustit spolu s párovými kontrolami TSL0 a HB5, které používají stejné koeficienty. Hranice PASS, NEUTRAL a HARM jsou v §3.3 a musí být commitnuté před otevřením. Výsledek validation nepůjde brát jako nestranný OOS (§3.6). Otevřít validation smí rozhodnout jen uživatel.

## 1. Časová razítka a přepočet (úkol 1)

Zdroj: `experiments/hypotheses/r2-20261107-193000z-information-first/r*.json` (`created_utc`), `git log`, `experiments/runs/<id>/request.json` (`created_utc`, `git.head`, `git.tracked_changes`, `hypothesis.success_criterion`).

| Revize | Hypothesis `created_utc` | Registrační commit (čas) | Run | Candidate → run `created_utc` | `git.head` runu | Lokální změny |
| --- | --- | --- | --- | --- | --- | --- |
| r6 | 20:09:14.398 | `4cbca836` (20:09:14) | `…bfdb92a2692a` fixed, `…cacbe697918a` refit | 20:09:14.520 → 20:09:14.760 / .766 | `4cbca836` | žádné |
| r6, citlivost | (r6) | `51c6f819` (20:10:43), text v README | `…2581dacea96a`, `…575900e47ab0` (+fixed) | 20:10:43.3 → 20:10:43.7 | `51c6f819` | žádné |
| r9 | 20:29:12.687 | `427f2684` (20:29:13) | `…283e0ac760ad` A, `…8c457a36963d` B, `…f4362ab1a83e` C | 20:29:12.8–13.1 → 20:29:13.43–.45 | `427f2684` | žádné |
| r12 | 20:37:02.012 | `b3ffc1c2` (20:37:02) | `…f76ae8ee306f` exp., `…2606e9e4d4b5` PK, `…07a8e40ec06a` PK noimp | 20:37:02.139 → 20:37:02.49–.51 | `b3ffc1c2` | žádné |
| r13 | 20:38:56.781 | `e951a28b` (20:38:57) | `…9384d1d9921f` exp. (K1), `…b9b484338227` PK | 20:38:56.926 → 20:38:57.191 / .195 | `e951a28b` | žádné |

Důkaz pořadí: SHA commitu závisí na jeho obsahu. Run, jehož `request.json` zaznamenal `git.head` = registrační commit a prázdné `tracked_changes`, tedy vznikl z checkoutu, ve kterém registrované kritérium už bylo. To platí bez ohledu na sekundovou přesnost času commitu. U všech dvanácti runů výše se `hypothesis.success_criterion` v requestu shoduje s registrem (`criteria.txt`, první blok).

### Přepočet verdiktů z `folds/*/metrics.pnl`

| Revize | Registrované kritérium | Přepočet | Verdikt README | Shoda |
| --- | --- | --- | --- | --- |
| r6 fixed | VOL21 vs TSL0 fixed: vyšší total, ≥3/5, nejhorší fold ≥ −20411.65, penalta ≤ 545.13 | 49542.00 > 27052.35; Δ [+2025, +12404, +10110, +361, −2410] → 4/5; nejhorší −8008; penalta 300.00 | PASS | ano |
| r6 refit | VOL21 vs TSL0 refit: vyšší total, ≥3/5, penalta ≤ 1125.48 | 75271.16 > 31497.52; Δ [+3677, +27586, +13375, −1623, +758] → 4/5; penalta 593.84 | PASS | ano |
| r9 | C − A > 0 v ≥4/5 foldech **a** Σ(F1, F4, F5) > 0 | Δ [+1266, +23354, +5486, −516, −869] → 3/5; Σ = −119 | FAIL | ano |
| r12 | dB ≥ 21596.18 a ≥4/5 → PASS; dB ≤ 10798.09 → FAIL; jinak nerozhodné; F4+F5 ≥ −2000 | dB = 17535.43, 3/5; F4+F5 = −843 | nerozhodné; F4+F5 OK | ano |
| r12 PK | NOFLIP a NOIMP vs PK TSL0 kladné v blocích 1 i 2 | NOFLIP +7438 / +1135; NOIMP +3398 / +2967 | přenos | ano |
| r13 | total > max(56524.41, 49032.95) **a** ≥3/5 vs noimp **a** PK > PK TSL0 v blocích 1, 2 | 69160.35; Δ vs noimp [−3112, +12269, +3897, +113, −531] → 3/5; PK +8091 / +2411 | PASS | ano |

Ostatní čísla v README (`+37662.83 vs TSL0`, `F1 −5565`, `všech 5 foldů kladných, nejhorší +662`, C − TSL0 a VOL21 − A `+809`) sedí na haléř. Ledger Luna1 (62 R2 records) také sedí.

### Co čísla neříkají a v reportu chybí nebo je nepřesné

- **r9 není slepá registrace.** Kritérium je commitnuté před WF runem, ale `change_reason` cituje okenní replaye Opus A s výsledkem A (+22923 přesně reprodukováno WF) i kontrastem VOL21−A (+809 na F1+F4+F5). Lead pak zaregistroval jiný kontrast (C−A) a ten neprošel. README to přiznává a správně se řídí registrovanou verzí, takže jde o poctivé, ale ne slepé hodnocení.
- **r12 je částečně odslepená.** Sol6 commit `8ea90f13` (20:36:42) obsahuje F2 replay NOFLIP s PnL −6154 proti TSL0 −16090, tedy ΔF2 +9936. Výsledek registrace `b3ffc1c2` vznikl 20 s poté. Největší fold byl tedy předem znám a vyšel shodně. Výsledek byl přesto nerozhodný, takže zkreslení nepomohlo k PASS, ale mělo by být v reportu uvedeno.
- **Kritérium r13 nemá rizikovou podmínku.** Revize r1–r6 hlídaly penaltu i nejhorší fold, r8 jen penaltu, r7 a r9–r13 ani jedno. Riziková podmínka tak z kritérií zmizela právě v době, kdy vznikali dnešní kandidáti. K1 by je stejně splnil: penalta 996.65 je pod 1125.48 u TSL0 a nejhorší fold je +662. Proti noimp má ale penaltu vyšší (996.65 vs 902.59).
- **PK kontrola r13 není nezávislá.** Revize r13 byla zvolena právě proto, že obě komponenty byly kladné v PK blocích 1–2 (`change_reason` r13). Kladné bloky 1–2 u K1 jsou proto z velké části mechanickým důsledkem výběru.
- **Časové štítky v textu README nesedí s receipts.** „Citlivost prahu, zapsáno před během (20:14 UTC)“ je ve skutečnosti commit `51c6f819` z 20:10:43, run 20:10:43.7. Pořadí je správně, chybí jen štítek. Nadpis „Revize 13 … 20:44“ následuje po „Revize 12 … 20:46“, přičemž runy jsou z 20:37 a 20:38. Platí receipts. Citlivost prahu VOL18/36 je registrovaná jen textem README ve stejném commitu, ne vlastní revizí hypotézy. Je to slabší forma registrace, ale před během.

## 2. Kolik se toho na R2 train zkoušelo a co to znamená pro K1 (úkol 2)

| Zdroj | Počet | Poznámka |
| --- | ---: | --- |
| Runner records na R2 (`88ff641e`), segment `train` | 62 | 5 je selhaných startů 19:32:15, později zopakovaných |
| z toho různých (candidate, fit, protokol) | 51 | expanding fixed 21, expanding refit 22 (19 information-first + HB5/V/G z parent), purged K-fold refit 8 |
| různých zdrojů strategií (kandidátů) | 37 | 34 information-first + 3 top-three |
| Opus A, okenní refit replaye mimo runner | 11 | all_s2, inv, rset×5 seedů, vol_s1, vol_s2, trend, chop (`vol` je paritní kopie VOL21). all_s2 a trend byly později registrovány jako tsl0-e2 a trend80. |
| Opus D, refit replaye | 13 nových | e15ni, e15s2, e15s3, fk0, fk075, fk0e15, g2, g2c, pull40/70/100, qi0, qi0e15 (b0, e15 = parita) |
| Sol10/Sol6, jen F2 replaye | 2 + 1 | a_noflip, a_volred; NOFLIP F2 (stejná politika jako r12) |
| Opus B rozklad | 0 nových | replaye HB5/TSL0/VOL21 jen pro rozklad PnL |
| **Celkem ekonomických vyhodnocení na stejném train** | **≈ 77** | z toho ≈ 46 různých politik na totožných refit fold modelech (22 expanding refit + 9 Opus A + 13 Opus D + 2 Sol10) |

Rozpracované placebo testy (`t3/edge2-placebo-test`, `t3/verify-k1-placebo`) nejsou v `15334b52` a do počtu nejsou zahrnuty.

Co z toho plyne pro K1:

- **Výběr K1 není výběr maxima.** C (83142), VOL36.5 (75868) i VOL21 (75271) mají vyšší expanding total. K1 vybral filtr „prošlo kontrolou mimo discovery“, jenže ten filtr i jeho bloky (PK 1–2) vznikly během hledání. Je to slabší winner's curse než u C, ale ne nulový.
- **V train už není čistý fold.** VOL a NOFLIP vznikly z logů F1–F3 a MAX_IMPROVE 0 (r11) až po známých výsledcích EDGE2 variant ve všech pěti foldech. PK bloky 1–2 pak posloužily k výběru r13.
- **Zisk stojí na několika epizodách** (`k1_blocks.txt`, 60s bloky, nezávislost neplatí). Rozdíl K1 − TSL0 = +37663 tvoří z 97 % pět bloků: F2 dvakrát po ~+8.9k, F4 jeden +7805, F3 +5872 a +5158. Kladných je 25 ze 40 bloků. Ve F4–F5 je součet +11453, kladných 10/16, ale bez jediného bloku F4 (2760–2820 s) zůstává jen ~+3.6k za 15 min.
- **Rozklad komponent:**

| Kontrast (refit expanding) | Δ total | ΔF1 | ΔF2 | ΔF3 | ΔF4+F5 | Nejhorší fold | Max DD | Penalta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| noimp − TSL0 | +25027 | −2454 | +4483 | +11126 | **+11871** | −11607 | 23150 | 902.59 |
| NOFLIP − TSL0 | +17535 | +2797 | +9936 | +5645 | −843 | −6154 | 17652 | 1316.05 |
| K1 − noimp (= přínos NOFLIP v K1) | +12636 | −3112 | **+12269** | +3897 | −418 | +662 | 13540 | 996.65 |
| K1 − TSL0 | +37663 | −5566 | +16752 | +15023 | +11453 | +662 | 13540 | 996.65 |
| VOL21 − TSL0 | +43774 | +3677 | +27586 | +13375 | −865 | +9823 | 6488 | 593.84 |
| C − TSL0 | +51644 | +2743 | +37286 | +12474 | −859 | +12938 | 4916 | 350.00 |

  Mimo discovery (F4–F5) má podporu jen složka MAX_IMPROVE 0, a i ta hlavně díky jednomu bloku. NOFLIP je pojistka pro toxické epizody typu F2. Stejně se chovají VOL21 a C, jejichž ΔF4+F5 ≈ −0.9k.
- **Velikost efektu.** Po hrubé korekci na K ≈ 50–77 variant není žádný kontrast této rodiny statisticky prokázaný. Opus C vyčíslil pro VOL21 − TSL0 Bonferroni p ≈ 0.38 při K=35. Pro K1 jsem bootstrap nepočítal, struktura je ale stejná: pár epizod a malé efektivní N. **Na train je K1 vývojová selekce, ne potvrzení.**

## 3. Navrhovaný protokol pro uživatele (úkol 3)

### 3.1 Volba kandidáta: K1

Doporučuji **K1 = `tsl0_noimp_noflip.py`** (zdroj `0c8f58b7…`; proti `tsl0_noflip_hi.py` se liší jen `MAX_IMPROVE = 0`).

| | K1 | VOL21 | C = EDGE2 1.5 + VOL21 |
| --- | --- | --- | --- |
| Registrované kritérium | r13 PASS | r6 PASS (fixed i refit) | r9 **FAIL** |
| Expanding total | 69160 | 75271 | 83142 |
| Δ vs TSL0 ve F4+F5 (mimo discovery) | **+11453** (10/16 bloků kladných) | −865 (3/11) | −859 |
| PK vs PK TSL0, bloky 1 / 2 | +8091 / +2411 (5/5 bloků) | +15552 / **−2237** | (C − A) +5684 / −820 |
| Nejhorší fold / max DD / penalta | +662 / 13540 / 997 | +9823 / 6488 / 594 | +12938 / 4916 / 350 |
| Hlavní slabina | obě složky post-hoc; PK 1–2 použity k výběru; F4 zisk = 1 blok | zisk jen F2/F3 (63 % ve 2 blocích F2); pojistka bez edge | maximum po další selekci; EDGE2 se chová jako škrcení účasti (pull70 ≈ A, Opus D) |

Proč ne VOL21: je to jediný kandidát s čistě registrovaným a slepším PASS (r6). Jeho zisk ale celý leží ve foldech, ze kterých mechanismus vznikl. Ve F4–F5 i v PK bloku 2 je záporný, takže je to sázka, že validation bude obsahovat toxickou epizodu. Když ji obsahovat nebude, VOL21 tam podle train stojí ~1–4k na 15 min.

Proč ne C: neprošlo vlastní předem dané kritérium. Je to maximum ze ~46 politik a jeho náskok je ve F2. Opus D navíc ukázal, že statické EDGE2 se chová jako škrcení pasivní účasti při spreadu ≥2: náhodné stažení 70 % dává +25.8k proti +22.9k u A.

Proč K1: je to jediný kandidát s kladnou Δ proti TSL0 ve F4–F5, ve všech pěti expanding foldech a ve všech pěti PK blocích. Zároveň přidává pojistku NOFLIP pro epizody typu F2, která snižuje nejhorší fold a DD. Na validation tak testuje oba mechanismy, které rodina nabízí: běžný režim (MAX_IMPROVE 0) i toxické epizody (NOFLIP). Výhrada: kdyby uživatel chtěl nejjednodušší politiku s nejlepším poměrem podpory k počtu post-hoc složek, byla by to samotná noimp. K1 proti ní ve F4–F5 neztrácí (−418) a výrazně snižuje riziko ve F2. **Validation běží jen jednou s jedním kandidátem**, noimp tam proto nepouštím ani jako kontrolu. Svádělo by to k výběru podle validation.

Pokud placebo test K1 (`t3/verify-k1-placebo`) doběhne před zmrazením a jeho **předem registrované** kritérium K1 vyvrátí, rozhodne lead s uživatelem před zmrazením. Po zmrazení se nic nemění.

### 3.2 Zmrazení před otevřením (vše commitnout dřív, než se spustí první validation run)

1. **Koeficienty:** jeden kauzální refit `hb25-ols-v1` na celém train `[67, 3600000000)` µs, tedy „6. fold“ stejného receptu, který měřilo WF. Artefakt připravil Sol12 v `t3-6672820c/research/r2_frozen_candidates_20261107/`. V době mého čtení (20:54 UTC) byl **necommitnutý** a tyto hashe jsem z něj přečetl:
   - `fit.json` `88dee4f9a9bde9170dbef15a6aa9b2304014c109f12f81bfc9b7e6bb3bd45366` (1290711 řádků, rank 26, intercept 0.034226161340865514, mask `95b1af98…`, max information_end 3599995512 < 3600000000)
   - `k1_frozen.py` `964a2d5ebff7fcee0dfc0fdd66bdda113be6d2b6f66f4dd15d4bb9cfdb6f265d`
   - `tsl0_frozen.py` `adacfb15b6f9f809fc3a1d2bf8f1c5c7edd51586c7e12f36f74561a4a3323cc9`
   - `hb5_frozen.py` `30c853cdf2dae57655d7fbce0fda0e26c5c0308cde2928cc363d20345d677c05`

   Diffy proti zdrojům mění jen literály `COEF` a `INTERCEPT`. Ověřil jsem to nezávisle u všech tří souborů: po vynulování těchto dvou přiřazení je AST zmrazeného souboru a zdroje (`0c8f58b7`, `b8670795`, `f2747b98`) shodný. Po commitu artefaktu musí lead hashe ověřit znovu. Neplatí per-fold koeficienty (fold 5 končí 3150 s) ani R1 fixed váhy, protože scope je refit. Na validation se nic nerefituje ani neadaptuje. Komentář „fit on Round 1 train“ v zmrazeném souboru je zastaralý. Opravit ho lze jen **před** zmrazením a s novým hashem, jinak ponechat.
2. **Registrace:** nová revize hypotézy (r14, „frozen one-shot validation“) přes `experiment.py hypothesis --file`. V `success_criterion` musí být doslova pravidla z §3.3 a tři SHA souborů plus `fit.json`. Kandidáti se registrují přes `experiment.py candidate --file`, každý s cestou na commitnutý zmrazený soubor a `params {}`. Zmrazit lze jen kandidáta, ne WF batch; runner `--from` na WF run odmítne.
3. **Mechanický řetězec runneru** (`experiment_tools/runner.py`: validation vyžaduje rodiče na `train`):
   ```bash
   # pro každý z K1, TSL0, HB5 (stejný HEAD bez lokálních změn, native backend ověřen assertem):
   uv run python experiment.py run --config <frozen-candidate.json> --split train --legacy-replay
   uv run python experiment.py run --from <ten-train-run-id> --split validation
   ```
   Train legacy replay se zmrazenými koeficienty je **in-sample**, protože koeficienty viděly celý train. Slouží jen jako mechanický předpoklad a kontrola běhu, **ne jako evidence**, a jeho PnL se nesmí použít k žádnému rozhodnutí. Tři validation runy se spustí najednou až po commitu revize r14.
4. **Účet:** `flat-cold-start-market-history-eof-drain-v1`, stejně jako u WF foldů. Studený účet se startuje v 3600 s s rekonstrukcí knihy z prefixu, na 4800 s proběhne EOF drain. Nastavení soutěže je 5 ms, 20 ticků, ±100, 1000 a 10 000/s.
5. **Opakování:** jeden běh na konfiguraci. Opakovat se smí jen při selhání infrastruktury (timeout stroje, chybějící cache), a to jednou se stejným bundlem, se záznamem důvodu. Jakákoli změna kódu znamená nového kandidáta, který už pod tento protokol nespadá.

### 3.3 Pravidla rozhodnutí (stanovená předem)

Značení: Δ1 = PnL(K1) − PnL(TSL0), Δ2 = PnL(K1) − PnL(HB5). Všechny tři runy používají stejný `fit.json`, segment validation `[3600000000, 4800000000)` µs a PnL už po odečtení penalty. Verdikty se vyhodnocují v tomto pořadí:

| Verdikt | Podmínka | Odůvodnění hranice |
| --- | --- | --- |
| **INVALID** | Kterýkoli ze tří runů selže, nesedí hash zdroje nebo dat, backend není `simulator._engine_native`, nebo se liší env či bundle. | Bez platných párových kontrol nelze rozhodnout. Opakovat jen podle §3.2.5. Pokud K1 selže kvůli vlastnímu kódu (výjimka nebo timeout), je to blocker pro submission, ne „fail mechanismu“. |
| **HARM** | Δ1 ≤ −6000 **nebo** Δ2 ≤ −7000 **nebo** penalta(K1) > penalta(TSL0) + 1500 | Nejhorší train fold Δ1 je −5566 a Δ2 −6175 (na 450 s), zaokrouhleno dolů na tisíce. Horší výsledek v delším okně (1200 s) nesouhlasí s chováním na train. Rozdíl penalt 1500 odpovídá 0.15 s mimo ±100 navíc; na train je penalta K1 ≤ 315 na fold. |
| **PASS** | Δ1 ≥ +3000 **a** Δ2 ≥ 0 **a** penalta(K1) ≤ penalta(TSL0) + 500 | Δ1 je z train v F4–F5 asi +12.7 /s, tj. ~+15k na 1200 s, a práh +3000 je ~20 % toho. Mimo epizody je |Δ1| v 60s blocích většinou < 500, takže šum 20 bloků je řádově ±2k. Δ2 ≥ 0: K1 nesmí prohrát s incumbentem. |
| **NEUTRAL** | Vše ostatní | Validation nepřidává podporu ani vyvrácení. |

Diagnostika zapsaná předem je jen popisná a verdikt nemění:

- Δ1 a Δ2 v 60s blocích a počet „epizodních“ bloků s |Δ1| ≥ 2000. Na train jich bylo 9 ze 40, tedy ~0.22 na blok. Pokud jich bude 0 a |Δ1| < 3000, verdikt dostane štítek „bez epizody, neinformativní“.
- Podíl času se spreadem ≥2 a podíl času s trailing 10 s Σ|Δmid| > 21 (duty VOL flagu) na market-only datech validation. Pro srovnání train: spread ≥2 byl ve F1–F5 12.6 / 24.0 / 13.8 / 8.2 / 7.9 % času.
- Absolutní PnL všech tří. Pokud bude K1 záporný i při PASS, dostane štítek „relativně lepší, absolutně ztrátový“.

Předem dané důsledky:

- **PASS:** K1 zůstává výzkumným doporučením pro rozhodnutí o submission. Promotion ani submission se tím automaticky neschvalují. Test `[4800, 6000)` zůstává zavřený, dokud uživatel výslovně nepovolí `experiment.py final --from <validation-run>`.
- **NEUTRAL:** doporučení stojí jen na train evidenci (§2). Nic se neladí.
- **HARM:** K1 nedoporučovat proti lepší kontrole. Opravy se nehledají na validation. Každý nový nápad se vrací na train s novou revizí a validation je pro tuto rodinu spotřebovaná.
- Po přečtení výsledku se nemění konstanty, koeficienty ani výběr. Další kandidát na stejné validation by byl hodnocený na datech, která tým viděl (§3.6).

### 3.4 Párové kontroly

- **TSL0** (`tsl0_frozen.py`) je primární kontrola. Odpovídá bázi, ke které byly MAX_IMPROVE 0 i NOFLIP přidány, a koeficienty má stejné.
- **HB5** (`hb5_frozen.py`) je incumbent a odpovídá R1 submitnuté logice, tentokrát s R2 koeficienty. Je to jiný artefakt než HB5 ve full replayi, který měl R1 váhy a souvislý účet.
- Bez párových kontrol absolutní PnL K1 na 20 min nic neříká. Všechny tři runy musí mít stejný bundle environment a stejné engine settings.

### 3.5 Co validation může ukázat

- Že K1 v jiném úseku pásky **systematicky neškodí** proti TSL0 a HB5 (HARM test).
- Pokud validation obsahuje epizodu se širokým spreadem nebo vysokou volatilitou, zda NOFLIP a MAX_IMPROVE 0 reagují stejným směrem jako na train.
- Že zmrazený artefakt běží end-to-end s full-train koeficienty.

### 3.6 Co validation `[3600, 4800)` s prokázat nemůže

- **Není to neviděný holdout.** Full replay HB5/V/G (parent `r2-20261107-183000z-top-three`, 18:43 UTC, autorizovaný uživatelem) prošel celou pásku. HB5 měl v 3600 s +55424 a na konci −57925, tedy přibližně −113k za `[3600, 6000)` (validation a test dohromady, souvislý účet, R1 váhy). Per-second `pnl.csv` těchto replayů je v repu. Tým tedy ví, že zbytek pásky je pro HB5 nepřátelský, a výzkum „oprav ztrátové režimy“ tím mohl být motivován. PASS politiky, která snižuje expozici v toxických epizodách, je proto částečně očekávatelný.
- **Žádná statistická významnost.** Jde o jedno 20min okno s pravděpodobně 0–2 epizodami. Na train rozhoduje pět minut o 97 % efektu. Velikost zisku z validation odhadnout nejde.
- **Neměří stejné modely jako WF.** Koeficienty z celého train jsou „6. fold“ receptu, ne žádný z měřených fold modelů. Validation tedy testuje recept, ne konkrétní čísla z WF.
- **Nejde o soutěžní podmínky.** Studený start a EOF drain se liší od souvislého soutěžního účtu, R2 public se liší od private tape a lokální engine se liší od serveru (shoda se serverem není ověřena).
- **Neautorizuje promotion, submission ani otevření testu.**

## 4. Co patří do rozhodnutí o submission mimo tento výzkum (úkol 4)

Tyto body výzkum neřeší a rozhoduje o nich uživatel:

1. **Limit 10 submissions na kolo, jedna evaluace najednou.** Kolik submissions pro R2 zbývá, jsem neověřoval. Je třeba zkontrolovat dashboard. Po timeoutu před opakováním nejdřív dashboard, aby nevznikla duplicitní evaluace. Final je výchozí poslední úspěšný submit, případně ho uživatel vybere explicitně a výběr ověří.
2. **Runtime 15 min, 1 CPU, 2 GB.** Lokálně Sol9 naměřil pro VOL21 na celém train (3600 s) 35.1 s v native a 39.5 s v reference enginu, RSS ~50 MB. Pro K1 to ověřené není, jeho kód je ale stejné třídy (32 kB). Délka private tape a rychlost serveru nejsou známé, takže rezervu je třeba ověřit odhadem na nejhorší případ, ne z lokálního native času.
3. **Importy.** K1, TSL0 i HB5 obsahují `from math import ceil, floor, log1p, tanh`. Pravidla uvádějí „restricted Python 3.13 standard library“ a výčet zakázaných modulů, který není úplným allowlistem. `math` v něm není ani zakázaný, ani výslovně povolený. Sol9 to proti literálnímu seznamu ze zadání vedl jako FAIL, statická kontrola Sol12 jako PASS. HB5 se stejným importem byl podle leada v R1 submitnut. **Ověřit na dashboardu, že tato R1 submission skutečně proběhla úspěšně (evaluace dokončena, ne jen upload).** Kdyby se `math` měl odstranit, je to změna kódu. Musí se udělat **před** zmrazením, s bitovou paritou na train, a jinak jde o nového kandidáta.
4. **Riziko inventory.** K1 má ve všech foldech `abs_inventory_q50 = 100`: polovinu času sedí na limitu a penalta je 0–315 na 450 s. Na private tape s jinou dynamikou může penalta (10 000/s) růst. Jde o rizikové rozhodnutí, ne o výzkumný výsledek.
5. **Sandbox, tokeny, final.** Lokální backtest nedokazuje přijetí sandboxem. Token se nesmí commitnout ani dát do promptu. `submit_strategy.py` spouští skutečnou evaluaci. Výzkum, PASS na validation ani tento protokol submission neautorizují.
6. **Vztah k R1 finálu a celkovému skóre** (0.8·z1 + 1.0·z2 + …, PnL ≤ 0 se počítá jako 0) je strategické rozhodnutí uživatele, ne výsledek R2 train.
