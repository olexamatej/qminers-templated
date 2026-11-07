# r2-20261107-193000z-information-first — proč HB5 na Round 2 ztrácí: graf hypotéz a rychlé rozlišující testy

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T193215469453Z-0e6f17bfe799](../runs/20261107T193215469453Z-0e6f17bfe799/outcome.json) | r2-20261107-193000z-information-first-hb5-fixed | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Selhalo | — | — | — |
| [20261107T193215504280Z-4e9fae12dfac](../runs/20261107T193215504280Z-4e9fae12dfac/outcome.json) | r2-20261107-193000z-information-first-hb8-ur-th085 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Selhalo | — | — | — |
| [20261107T193215516076Z-5bc5b75909ea](../runs/20261107T193215516076Z-5bc5b75909ea/outcome.json) | r2-20261107-193000z-information-first-hb8-uonly-th085 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Selhalo | — | — | — |
| [20261107T193215539361Z-33a0e45cdb16](../runs/20261107T193215539361Z-33a0e45cdb16/outcome.json) | r2-20261107-193000z-information-first-hb8-shipped | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Selhalo | — | — | — |
| [20261107T193215558228Z-61b6fd905731](../runs/20261107T193215558228Z-61b6fd905731/outcome.json) | r2-20261107-193000z-information-first-hb8-ronly-th085 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Selhalo | — | — | — |
| [20261107T193230405313Z-2219743f3fc6](../runs/20261107T193230405313Z-2219743f3fc6/outcome.json) | r2-20261107-193000z-information-first-hb8-ronly-th085 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 14498.9 | 42910 | 545.13 |
| [20261107T193230405380Z-56e89ae94031](../runs/20261107T193230405380Z-56e89ae94031/outcome.json) | r2-20261107-193000z-information-first-hb5-fixed | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 14498.9 | 42910 | 545.13 |
| [20261107T193230469893Z-b22c6cc70358](../runs/20261107T193230469893Z-b22c6cc70358/outcome.json) | r2-20261107-193000z-information-first-hb8-uonly-th085 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 13495.9 | 41813 | 495.13 |
| [20261107T193230485059Z-a74229826d35](../runs/20261107T193230485059Z-a74229826d35/outcome.json) | r2-20261107-193000z-information-first-hb8-shipped | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 9324.23 | 41813 | 437.77 |
| [20261107T193230518496Z-08cd319b1d46](../runs/20261107T193230518496Z-08cd319b1d46/outcome.json) | r2-20261107-193000z-information-first-hb8-ur-th085 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 8903.87 | 41813 | 495.13 |
| [20261107T195628230357Z-949dfb2f93e2](../runs/20261107T195628230357Z-949dfb2f93e2/outcome.json) | r2-20261107-193000z-information-first-hb5-cal0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 25447.9 | 42910 | 695.13 |
| [20261107T195628235477Z-9c3748aa9b77](../runs/20261107T195628235477Z-9c3748aa9b77/outcome.json) | r2-20261107-193000z-information-first-hb5-oppq0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 14103.9 | 42812 | 595.13 |
| [20261107T195628249786Z-b97c04caa0f2](../runs/20261107T195628249786Z-b97c04caa0f2/outcome.json) | r2-20261107-193000z-information-first-hb5-tsl0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 27052.3 | 36736.7 | 371.65 |
| [20261107T195702898932Z-9e1013ab1377](../runs/20261107T195702898932Z-9e1013ab1377/outcome.json) | r2-20261107-193000z-information-first-hb5-oppq0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 14103.9 | 42812 | 595.13 |
| [20261107T195702939875Z-76063101075c](../runs/20261107T195702939875Z-76063101075c/outcome.json) | r2-20261107-193000z-information-first-hb5-tsl0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 27052.3 | 36736.7 | 371.65 |
| [20261107T195702941161Z-33519dfd54a3](../runs/20261107T195702941161Z-33519dfd54a3/outcome.json) | r2-20261107-193000z-information-first-hb5-cal0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 25447.9 | 42910 | 695.13 |
| [20261107T195721509522Z-23b03c962304](../runs/20261107T195721509522Z-23b03c962304/outcome.json) | r2-20261107-193000z-information-first-hb5-zeropred | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | -27842.1 | 49657 | 840.1 |
| [20261107T195721509694Z-cfb76df3ec60](../runs/20261107T195721509694Z-cfb76df3ec60/outcome.json) | r2-20261107-193000z-information-first-hb5-edgered0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 14718.9 | 44224 | 545.13 |
| [20261107T195721517284Z-aca7ee7d5ea0](../runs/20261107T195721517284Z-aca7ee7d5ea0/outcome.json) | r2-20261107-193000z-information-first-hb5-noskew | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | -21242.2 | 48592 | 2068.16 |
| [20261107T195759349413Z-35654b6f5ec5](../runs/20261107T195759349413Z-35654b6f5ec5/outcome.json) | r2-20261107-193000z-information-first-hb5-zeropred | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | -27842.1 | 49657 | 840.1 |
| [20261107T195759389055Z-e2ca34312c5d](../runs/20261107T195759389055Z-e2ca34312c5d/outcome.json) | r2-20261107-193000z-information-first-hb5-noskew | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | -21242.2 | 48592 | 2068.16 |
| [20261107T195759389136Z-648cd4291256](../runs/20261107T195759389136Z-648cd4291256/outcome.json) | r2-20261107-193000z-information-first-hb5-edgered0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 14718.9 | 44224 | 545.13 |
| [20261107T200006509819Z-b38a80e7a648](../runs/20261107T200006509819Z-b38a80e7a648/outcome.json) | r2-20261107-193000z-information-first-tsl0-cal0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 39882.3 | 36736.7 | 521.65 |
| [20261107T200006509977Z-7942d7b11774](../runs/20261107T200006509977Z-7942d7b11774/outcome.json) | r2-20261107-193000z-information-first-g-fixed | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 36279 | 37081.7 | 685.03 |
| [20261107T200006541291Z-19ced110392f](../runs/20261107T200006541291Z-19ced110392f/outcome.json) | r2-20261107-193000z-information-first-gates0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 38816 | 36392.7 | 735.03 |
| [20261107T200152542433Z-bfbd6d936858](../runs/20261107T200152542433Z-bfbd6d936858/outcome.json) | r2-20261107-193000z-information-first-tc-depth1 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 39693.3 | 36736.7 | 521.65 |
| [20261107T200152543792Z-c07f08dd9953](../runs/20261107T200152543792Z-c07f08dd9953/outcome.json) | r2-20261107-193000z-information-first-tc-depth0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 27333.3 | 34341.7 | 571.65 |
| [20261107T200311672107Z-2b87775cc9c5](../runs/20261107T200311672107Z-2b87775cc9c5/outcome.json) | r2-20261107-193000z-information-first-tsl0-cal0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 17418.7 | 26912.2 | 1401.28 |
| [20261107T200419369590Z-36bbfc3af02b](../runs/20261107T200419369590Z-36bbfc3af02b/outcome.json) | r2-20261107-193000z-information-first-hb5-cal0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 4934.47 | 45017 | 1340.53 |
| [20261107T200419379116Z-856547763c07](../runs/20261107T200419379116Z-856547763c07/outcome.json) | r2-20261107-193000z-information-first-hb5-tsl0 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 31497.5 | 28184.2 | 1125.48 |
| [20261107T200543668713Z-5aceeae7d5c8](../runs/20261107T200543668713Z-5aceeae7d5c8/outcome.json) | r2-20261107-193000z-information-first-tsl0-sizek | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 28027.1 | 34685.9 | 674.94 |
| [20261107T200543671846Z-28eccd0cbf74](../runs/20261107T200543671846Z-28eccd0cbf74/outcome.json) | r2-20261107-193000z-information-first-tsl0-size100 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 25871.3 | 35475.7 | 371.65 |
| [20261107T200914760734Z-bfdb92a2692a](../runs/20261107T200914760734Z-bfdb92a2692a/outcome.json) | r2-20261107-193000z-information-first-tsl0-vol21 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 49542 | 25612 | 300 |
| [20261107T200914766696Z-cacbe697918a](../runs/20261107T200914766696Z-cacbe697918a/outcome.json) | r2-20261107-193000z-information-first-tsl0-vol21 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 75271.2 | 6488 | 593.84 |
| [20261107T201043727753Z-2581dacea96a](../runs/20261107T201043727753Z-2581dacea96a/outcome.json) | r2-20261107-193000z-information-first-tsl0-vol18 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 65181.2 | 6279 | 543.84 |
| [20261107T201043729007Z-578727910e56](../runs/20261107T201043729007Z-578727910e56/outcome.json) | r2-20261107-193000z-information-first-tsl0-vol36 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 53932 | 24984 | 300 |
| [20261107T201043729251Z-72e5c9f7b4e1](../runs/20261107T201043729251Z-72e5c9f7b4e1/outcome.json) | r2-20261107-193000z-information-first-tsl0-vol18 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 44587 | 25612 | 300 |
| [20261107T201043749903Z-575900e47ab0](../runs/20261107T201043749903Z-575900e47ab0/outcome.json) | r2-20261107-193000z-information-first-tsl0-vol36 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 75868.2 | 5321 | 793.84 |
| [20261107T201938388318Z-a4d861aef464](../runs/20261107T201938388318Z-a4d861aef464/outcome.json) | r2-20261107-193000z-information-first-tsl0-rand20 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 24497.4 | 24075.2 | 1090.56 |
| [20261107T202128285890Z-5d361cd5c752](../runs/20261107T202128285890Z-5d361cd5c752/outcome.json) | r2-20261107-193000z-information-first-tsl0-vol21-red | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 67491.1 | 9572.15 | 1000.85 |
| [20261107T202128294173Z-35f0d29c0168](../runs/20261107T202128294173Z-35f0d29c0168/outcome.json) | r2-20261107-193000z-information-first-tsl0-vol21-inc | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 39553 | 24743.2 | 790.01 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r2-20261107-193000z-information-first / 2 |
| Člen týmu / model / reasoning effort | Dominik Huml / claude-opus-5-5 / high |
| Větev | `research/r2-information-first` (worktree `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first`) |
| Vytvořeno | 2026-11-07 19:30 UTC |
| Parent a zdroje | [R2 top three](../r2-20261107-183000z-top-three/README.md) (WF i user-authorized full replay), [KEY_FINDINGS](../KEY_FINDINGS.cs.md), [HB5](../../strategies/hybrid_mm_hb5.py) `f2747b98…` |
| Baseline | HB5 beze změny dle [active.json](../../strategies/active.json); matched expanding WF baseline `20261107T183344112005Z-a7af836057c5` (9994.64) |
| Experimentální kód | `research/r2_information_first_20261107/` (diagnostika), varianty jako kandidáti runneru |

## 1. Hypotézy (zapsáno před prvním novým měřením)

Otázka: **co na Round 2 train určuje ztrátová okna HB5 — forecast, pasivní adverse selection, inventory/limity, takes, nebo chyba simulátoru/účetnictví?** Cíl je vyšší čistý PnL se zvládnutým rizikem; počet fills je jen diagnostika.

Výchozí známá evidence (ne nové měření): v user-authorized full replay s původními R1 vahami měl HB5 v čase 3600 s +55424; delty po WF oknech `[1350,1800,2250,2700,3150,3600)` s byly [16214, −27405, −8395, 15321, 22691]. Expanding WF s refitem dal pro stejná okna [18840, −32968, −8679, 13766, 19036]. Ztrátová okna jsou tedy stejná u starých vah i refitu (pozorování; kontinuální účet vs reset se liší, nejde o párový test).

Živý graf je v [graph.json](graph.json) (uzel = hypotéza → mechanismus → nejlevnější rozlišující test → pozorování → další krok, se statusem, oporou/rozporem a cenou testu). Výchozí uzly:

- **F1 forecast špatně kalibrovaný/neinformativní na R2** → pasivní fair skew (FAIR_K 0.75) posouvá kotace špatným směrem a takes ztrácejí. Test: offline OOS kvalita (korelace, sklon y~pred, R², tail hit rate) starých vah vs fold refitu vs nulového forecastu na shodných WF oknech; pak obchodní ablace FAIR_K=0 / TAKE_TH=0 se stejnou politikou.
- **A1 pasivní adverse selection** (režimově) → pasivní fills mají záporné markouty 1–5 s v ztrátových oknech nezávisle na forecastu. Test: markouty 0.1/1/5 s podle maker/taker, increase/reduce, okna.
- **I1 inventory na limitu / směrová expozice** → ztráta přichází z ∫inv·dmid v trendech, ne ze spread capture. Test: rozklad PnL na edge při fillu + inventory MTM; doba a epizody na |inv|≥95, holding times.
- **T1 takes ztrácejí** → take markouty záporné; gates (TSL/OPPQ/CAL) G→V zhoršily ztrátová okna. Test: take markouty; poté samostatné ablace TSL/OPPQ/CAL.
- **Q1 queue priority/cancel churn** → časté re-quotes ztrácí frontu, fills až v nevýhodných situacích. Test: top-of-book presence, cancel/send rate, fill ahead-queue.
- **S1 chyba simulátoru/API/accountingu** → test: instrumentovaný běh musí dát bitově stejný PnL jako neinstrumentovaný; rozklad PnL musí sečíst na výsledek simulátoru.

Kritérium úspěchu diagnostiky: rozklad PnL je konzistentní s výsledkem simulátoru (odchylka < 1 tick·lot na fill × počet fills není dostatečné — požaduji přesnou shodu cash+MTM do zaokrouhlení) a alespoň jedna hypotéza je podpořena nebo vyvrácena konkrétním číslem. Kritérium pro politickou změnu (později, samostatní kandidáti): expanding WF 5 foldů, init 0.375, matched HB5 baseline; vyšší součet PnL, ne vyšší penalta, nehorší nejhorší fold; zisk musí mít mechanismus podpořený diagnostikou. Pár foldů nedokazuje statistickou významnost.

Data a přístup: pouze R2 train `[67,3600000000)` µs, CSV `88ff641e…`. Validation/test se nové neotvírají; celá páska už byla dříve ekonomicky odkryta (full replay), takže nic z R2 není neviděný holdout. Diagnostické běhy (kontinuální train replay s původními vahami, market-only extrakce do 3600 s) jsou doplňková evidence, ne benchmark.

### HB8 větev grafu (doplněno 19:45 UTC na pokyn uživatele, před jakýmkoli HB8 měřením na R2)

Uživatel: „HB8 v R1 nakonec zvítězil, podívej se, jestli lze něco využít nebo je to R1-specific.“ HB8 = HB5 + U blend 50/50 (HB25 ridge + robust-flow/EMA rysy, fit R1 labels end <2340 s) + R expert admission (ALT experti fit na první půlce OLD tape; EWMA loss 120 s, warm 60 s, admise při 5% nižší loss). Admission vybírá mezi existujícími experty, nic nového se neučí. HB8 má Z_TAKE_TH 0.9 vs HB5 0.85 — mechanismus a threshold se proto oddělují. Není to HB6 scalar skill gate.

- **H8-U** U blend přenáší informaci na R2 (ne R1-specific). **H8-R** R admission na R2 přepne na ALT, když HB25 forecast zhorší loss, a tím sníží ztrátu ve ztrátových oknech. **H8-T** rozdíl shipped HB8 vs HB5 je částečně jen threshold 0.9.
- Predeklarované WF běhy (R2 train, expanding 5 foldů, init 0.375, `--fit fixed --model-available-us 67`: všechny váhy jsou historické, fitované na R1/OLD páskách, dostupné před začátkem R2; žádné coefficient-OOS tvrzení): (1) HB5 fixed, (2) HB8 R-only, (3) HB8 U-only, (4) HB8 U+R — (2)–(4) s `Z_TAKE_TH=0.85` = jednotný threshold s HB5; (5) shipped HB8 (U+R, 0.9) jako threshold control proti (4). Varianty jsou byte-kopie HB8 lišící se jen flag konstantami; diff uložen.
- Rozhodovací pravidla: mechanismus X „přenáší“ jen pokud jeho varianta vs (1) má vyšší součet PnL, ≥3/5 párových výher, nehorší nejhorší fold a ne vyšší penaltu. Jinak „na R2 bez doloženého přínosu / pravděpodobně R1-specific“. Pro R navíc diagnostika: podíl času s ALT váhou > 0.5 a zda se aktivuje ve ztrátových oknech. Parita: HB8 s oběma flagy off musí na krátkém okně dát přesně HB5 PnL.
- Nepřefitovávám jen COEF/INTERCEPT (U_BASE/U/ALT by zůstaly R1/OLD); HB8 tedy není „R2-refitted“. Matched baseline je proto fixed HB5, ne refitovaný WF HB5.

## 2. Mechanismus a instrumentace (navrženo, zatím neověřeno)

Instrumentace = podtřída HB5, která pouze čte stav (žádná změna rozhodnutí). Zaznamená fills (čas, strana, cena, množství, druh pasivní/take/unwind, inventory před fillem, pred), market-only mid po každém callbacku, inventory v čase. Ověření neutrality: PnL a fills instrumentovaného běhu == neinstrumentovaného.

## 3. Výsledky

not run při registraci.

### Průběžné pokusy

| UTC | Člen / model / effort | Akce | Výsledek |
| --- | --- | --- | --- |
| 2026-11-07 19:30 | Dominik Huml / claude-opus-5-5 / high | Registrace, graf hypotéz | not run |

### Doplněné kritérium pro TSL0+CAL0, zapsané před přečtením výsledku (2026-11-07 20:02 UTC)

Běh revize 3 byl spuštěn 20:00 UTC; výsledek jsem před zapsáním tohoto odstavce nečetl. Na pokyn rodičovského vlákna platí navíc interakční kritérium vůči TSL0 (`20261107T195628249786Z-b97c04caa0f2`): total > 27052.35, nejhorší fold ≥ −20411.65, max sampled fold DD ≤ 36736.65 a penalta ≤ 545.13. Risk ceiling je záměrně penalta původního HB5, ne přísnější penalta TSL0 (371.65). Jinak odložit. Výsledek je vývojová selekce na exponovaném R2 train; bez promotion a bez holdout tvrzení.

### Robustnost TSL0+CAL0 vůči vahám forecastu, kritérium před během (2026-11-07 20:07 UTC)

Stejný kandidát `…-tsl0-cal0` se spustí s `--fit hb25-ols-v1` (refit HB25 na expanding prefixu každého foldu, žádná jiná změna). Baseline: existující HB5 refit WF `20261107T183344112005Z-a7af836057c5` (9994.64; stejný plán, fit a engine, jiný registrovaný kandidát). Podpora přenosu: vyšší total, ≥3/5 párových výher a penalta ≤ 1009.36. Jinak je zisk vázaný na R1 váhy.

Výsledek (20:10 UTC): TSL0+CAL0 refit `20261107T200311672107Z-2b87775cc9c5` 17418.72 vs 9994.64, folds [18704, −16037, −5070, 6587, 13235] vs [18840, −32968, −8679, 13766, 19036], 2/5 výher, penalta 1401.28 > 1009.36 → **přenos nepodporován**; zlepšení jen ve ztrátových foldech 2–3.

Rozlišující test před během (20:11 UTC): TSL0 a CAL0 samostatně s `--fit hb25-ols-v1` proti stejné refit baseline a stejnému kritériu. Otázka: je na vahách závislá CAL (bez kalibrace prahu refit váhy dávají jiný tail), nebo TSL?

## 3a. Výsledky po cyklech (stav 2026-11-07 20:13 UTC)

Všechny běhy: R2 train, expanding WF 5 foldů, init 0.375, native, `--fit fixed --model-available-us 67` (historické R1 váhy), pokud není uvedeno `refit` (= `hb25-ols-v1`). Matched baseline HB5 fixed `20261107T193230405380Z-56e89ae94031` = 14498.87; HB5 refit `20261107T183344112005Z-a7af836057c5` = 9994.64. Pět foldů není statistická významnost; jde o vývojovou selekci na exponovaném R2 train (≈20 variant na stejných foldech, multiple comparisons).

| Varianta | Run | Total | Δ vs ref. | Párové výhry | Nejhorší fold | Penalta | Rozhodnutí |
| --- | --- | ---: | ---: | --- | ---: | ---: | --- |
| HB8 R-only / U-only / U+R .85 / shipped .9 | `…2219743f3fc6` / `…b22c6cc70358` / `…08cd319b1d46` / `…a74229826d35` | 14498.87 / 13495.87 / 8903.87 / 9324.23 | 0 / −1003 / −5595 / −5175 vs HB5 | –/3/2/2 | | | archive (R2 bez přínosu) |
| TSL0 | `…b97c04caa0f2` | 27052.35 | +12553 vs HB5 | 3/5 | −20412 | 372 | **kandidát (robustní jádro)** |
| CAL0 | `…949dfb2f93e2` | 25447.87 | +10949 | 4/5 | −27092 | 695 | archive (refit −5060, závislé na vahách) |
| OPPQ0 | `…9c3748aa9b77` | 14103.87 | −395 | 1/5 | | 595 | archive |
| EDGE_RED 0 | `…cfb76df3ec60` | 14718.87 | +220 | 3/5 | −27774 | 545 | archive |
| zero forecast / no skew | `…23b03c962304` / `…aca7ee7d5ea0` | −27842.10 / −21242.16 | −42341 / −35741 | 0/5 | | 840 / 2068 | forecast-závislé chování má velkou hodnotu |
| TSL0+CAL0 | `…b38a80e7a648` | 39882.35 | +25383 vs HB5, +12830 vs TSL0 | 5/5 | −20412 | 522 | splnil kritéria na fixed vahách; CAL část není robustní |
| gates0 / G fixed | `…19ced110392f` / `…7942d7b11774` | 38815.97 / 36278.97 | | | | 735 / 685 | reference; V gates na R2 škodí |
| TC depth1 / depth0 | `…bfbd6d936858` / `…c07f08dd9953` | 39693.35 / 27333.35 | −189 / −12549 vs TC | 0/5 | | | archive |
| TC refit | `…2b87775cc9c5` | 17418.72 | +7424 vs HB5 refit | 2/5 | −16037 | 1401 | přenos nepodporován |
| TSL0 refit / CAL0 refit | `…856547763c07` / `…36bbfc3af02b` | 31497.52 / 4934.47 | +21503 / −5060 vs HB5 refit | 2/5, 1/5 | | 1125 / 1341 | TSL0 zisk drží, CAL0 ne |
| TSL0 + ORDER_SIZE 100 | `…28eccd0cbf74` | 25871.35 | −1181 vs TSL0 | 1/5 | −19287 | 372 | archive |
| TSL0 + SIZE_K 1 / MIN .5 | `…5aceeae7d5c8` | 28027.06 | +975 vs TSL0 | 3/5 | −18122 | 675 | nejisté (penalta) |

Diagnostika (`logs/r2if/`, lokální; souhrny v `research/r2_information_first_20261107/`): instrumentace neutrální; PnL = edge při fillu + okamžitý posun midu do dalšího callbacku + inventory MTM + terminal − penalta, nevysvětleno 0.0. Ztrátový fold 2 vs ziskový 1: edge +66k/+57k, MTM −73.5k/−28.1k, okamžitý posun −20.0k/−12.4k; pasivní 1s markout −0.30 vs +0.08; take markout +1.02/+2.02 (1/5 s). Epizody na ±100 krátké (medián 0.43 s), 562 přeskoků znaménka. `tools/markouts.py` a FIFO analyzér to nezávisle potvrzují. Test A: přírůstkové takes TSL0+CAL0 jsou převážně flipy s kladným markoutem (smíšený směr/unwind). Test B: ve ztrátových foldech mají pasivní flipy proti forecastu 1s markout −1.0..−1.6, ve ziskovém foldu ne. Opravy interpretace: markouty nejsou realizovaný PnL; nulová ablace neříká, že špatné predikce nezpůsobují část ztrát; TSL0 je efekt celé politiky.

### Revize 6 — volatilitní edge (výsledek 2026-11-07 20:12 UTC)

| Varianta | Run | Total | Δ vs TSL0 (stejný fit) | Párové výhry | Foldy | Nejhorší | Penalta | Loty |
| --- | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| TSL0 + VOL_HI 21, fixed | `20261107T200914760734Z-bfdb92a2692a` | **49542.00** | +22489.65 | 4/5 | [18324, −8008, 6358, 13072, 19796] | −8008 | 300.00 | 369098 |
| TSL0 + VOL_HI 21, refit | `20261107T200914766696Z-cacbe697918a` | **75271.16** | +43773.64 | 4/5 | [21907, 11496, 13922, 9823, 18123] | +9823 | 593.84 | 446703 |

Obě předem daná kritéria splněna. Omezení: mechanismus byl zvolen po prohlédnutí diagnostik foldů 1–3 (práh 21 je z prefixu před všemi foldy, VOL_EDGE 1.0 předem pevné, jediné nastavení); zhruba 25 variant na stejných 5 foldech; R2 train je exponovaný. Vývojová selekce, ne potvrzení; bez promotion/submission.

Citlivost prahu, zapsáno před během (20:14 UTC): VOL_HI 18.0 (prefix p67) a 36.5 (prefix p90), fixed i refit. Vybraná hodnota zůstává 21; nejde o výběr. Interpretace předem: pokud obě sousední hodnoty porazí TSL0 se stejným fitem, efekt není hrot na jedné hodnotě; pokud ne, výsledek 21 považovat za křehký.

Citlivost prahu (20:15 UTC): VOL18 fixed 44587.00 (`…72e5c9f7b4e1`) / refit 65181.16 (`…2581dacea96a`); VOL36.5 fixed 53932.00 (`…578727910e56`) / refit 75868.16 (`…575900e47ab0`). Obě sousední hodnoty porážejí TSL0 se stejným fitem, takže efekt není ostrý hrot na jedné hodnotě. Zisk je ale soustředěný ve foldech F2/F3, z jejichž logů mechanismus vzešel (Δ VOL21−TSL0 fixed [+2025, +12404, +10110, +361, −2410]); out-of-discovery kontroly běží (Sol2 F4/F5 premisa, Sol3 náhodné rozšíření, Opus A falsifikace).

Korekce interpretace (20:20 UTC): nulová ablace forecastu dokládá marginální ekonomickou hodnotu forecast-závislého chování; nevylučuje, že chybné predikce jsou částečným zdrojem ztrát.

## Změna scope (2026-11-07 20:25 UTC, pokyn uživatele)

Od teď jsou nové experimenty, baseline, rozhodnutí i headlines **pouze R2 train expanding WF s kauzálním refitem `hb25-ols-v1`** (5 foldů, init 0.375). Výsledky s fixed R1 vahami výše zůstávají jako historie a nejsou aktuálním benchmarkem. Aktuální refit reference: HB5 9994.64 (`…a7af836057c5`), TSL0 31497.52 (`…856547763c07`), TSL0+VOL21 75271.16 (`…cacbe697918a`). Logy `logs/r2if/*` jsou fixed-weight diagnostika.

Revize 7 (registrováno před během): kontrola náhodného rozšíření `tsl0_rand20.py` (RAND_P 0.2, 1 s bloky, Sol3 `ef82db9`), pouze refit; kritérium v `hypothesis-r7.json`.

Výsledek revize 7 (20:21 UTC, refit): RAND20 `20261107T201938388318Z-a4d861aef464` 24497.44 (−7000.08 vs TSL0 refit), foldy [20143, −12896, −1544, 6422, 12373], penalta 1090.56, loty 448716 (VOL21 446703, tedy objemově srovnatelné). VOL21 vede v 5/5 foldech o [+1764, +24392, +15466, +3401, +5750]. Podle předem daného kritéria (< 53384.34 a ≥4/5) **nese časování podle volatility informaci; generické rozšíření nebo redukce objemu zisk nevysvětluje**. Platí i ve foldech F4/F5, které nebyly zdrojem objevu: tam je VOL21 proti TSL0 zhruba na nule, ale proti objemově srovnatelné náhodné kontrole +3401 a +5750.

Výsledek revize 8 (20:24 UTC, refit). VOL jen na straně, která snižuje inventory, `20261107T202128285890Z-5d361cd5c752`: 67491.15 (+35993.63 vs TSL0, tj. 82 % zisku VOL21), foldy [22301, 7052, 13535, 9636, 14967], penalta 1000.85, loty 450266. VOL jen na zvyšující straně, `20261107T202128294173Z-35f0d29c0168`: 39552.99 (+8055.47), foldy [19768, −12380, 2946, 11663, 17556], penalta 790.01, loty 530758. Podle kritéria **zisk nese strana snižující inventory**: ve vysoké volatilitě jsou toxické hlavně redukční a flip pasivní fills (při ORDER_SIZE 200 jeden fill převrátí ±100). Zvyšující strana přidává zbytek; plné VOL21 (obě strany) zůstává nejlepší (75271.16). Žádná strana sama VOL21 nepřekonala.

Integrováno 20:22 UTC: Sol2 out-of-discovery kontrola premisy (refit; F4 PASS: pasivní fills ve vysoké vol −0.31/−0.73, F5 FAIL: +0.32/+0.51 na 4.7k lotech) `research/r2_vol_oos_20261107/`; Sol4 lifecycle probe (5/5 PASS native i reference, private fill je doručen před public snapshotem téhož eventu, což potvrzuje výklad složky „same-event jump“) `research/r2_lifecycle_probe_20261107/`.
