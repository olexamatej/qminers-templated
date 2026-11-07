# r2-20261107-193000z-information-first — proč HB5 na Round 2 ztrácí: graf hypotéz a rychlé rozlišující testy

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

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
