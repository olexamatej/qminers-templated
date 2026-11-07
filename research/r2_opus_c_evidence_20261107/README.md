# Opus C — síla důkazu a selekční riziko pro R2 kandidáty (TSL0+VOL21 a příbuzné)

Kdo: Dominik Huml / claude-opus-5-5 / reasoning effort high, 2026-11-07. Role: aktivní ověřovatel.
Zdroj: lead checkout `research/r2-information-first` jen čten (zadání @ 3e6313e; během práce se posunul na
`cddbf91f` s revizí 9, jejíž tři runy jsem zahrnul). Data `88ff641e…`, jen R2 train `[67, 3600000000)` µs.
Nic z validation/test jsem neotevřel ani nečetl (ani per-second PnL full replaye).

Skripty (spouštět `L/.venv/bin/python -I <script> L/experiments/runs` z tohoto adresáře):

- `receipts.py` → `receipts.json`: všechny runy přepočtené z `folds/<k>/outcome.json` + `pnl.csv`.
- `blocks.py` → `blocks.csv`, `blocks.txt`: párové rozdíly per-second PnL v blocích 30/60/150 s,
  bootstrap stratifikovaný po foldech + kruhový moving-block bootstrap uvnitř foldů, znaménkový test, lag-1 autokorelace.
- `multtest.py` → `multtest.txt`: SE/z, Bonferroni přes K variant, poloha dominantních bloků.

**Bloky nejsou nezávislé** (inventory se přenáší přes hranice bloků, režimy přetrvávají; lag-1 autokorelace
60 s bloků u VOL21−TSL0 je 0.40). Všechny CI a p-hodnoty níže jsou orientační a spíš příliš optimistické.

## 1. Raw receipts (úkol 1) — sedí

Všech 42 dokončených WF runů na R2 (`receipts.json`) má `plan_sha256 4f4e3444…`, dataset `88ff641e…`,
segment `train`, backend `simulator._engine_native`, `tracked_changes` prázdné. Poslední hodnota `pnl.csv`
se ve všech foldech rovná `metrics.pnl` (PnL je už po odečtení penalty). Refit runy mají `fit hb25-ols-v1`,
`model_available_us 0`; fixed `--fit fixed`, `model_available_us 67`.

| Run | Varianta | Σ fold PnL | Penalta | Foldy F1..F5 |
| --- | --- | ---: | ---: | --- |
| `…a7af836057c5` | HB5 refit | 9994.64 | 1009.36 | 18840, −32968, −8679, 13766, 19036 |
| `…856547763c07` | TSL0 refit | 31497.52 | 1125.48 | 18230, −16090, 547, 11446, 17365 |
| `…cacbe697918a` | TSL0+VOL21 refit | 75271.16 | 593.84 | 21907, 11496, 13922, 9823, 18123 |
| `…2581dacea96a` | VOL18 refit | 65181.16 | 543.84 | |
| `…575900e47ab0` | VOL36.5 refit | 75868.16 | 793.84 | |
| `…a4d861aef464` | RAND20 refit | 24497.44 | 1090.56 | 20143, −12896, −1544, 6422, 12373 |
| `…5d361cd5c752` | VOL red-only | 67491.15 | 1000.85 | 22301, 7052, 13535, 9636, 14967 |
| `…35f0d29c0168` | VOL inc-only | 39552.99 | 790.01 | |
| `…2b87775cc9c5` | TSL0+CAL0 refit | 17418.72 | 1401.28 | |
| `…36bbfc3af02b` | CAL0 refit | 4934.47 | 1340.53 | |
| `…283e0ac760ad` | rev 9 A: TSL0+EDGE2 1.5 | 54420.87 | 745.13 | 19707, −2158, 7535, 13454, 15883 |
| `…f4362ab1a83e` | rev 9 C: A+VOL21 | 83142.00 | 350.00 | 20973, 21196, 13021, 12938, 15014 |
| `…8c457a36963d` | rev 9 B: A+VOL21 jen spread 1 | 68657.00 | 300.00 | |

Fit: koeficienty refitu jsou v každém foldu shodné napříč všemi refit runy po 856547763c07 (stejný `mask_sha256`).
HB5 refit baseline (`…a7af836057c5`, starší `experiment.py`) má koeficienty odlišné jen na úrovni ~1e-15
(max |Δcoef| se zaokrouhlí na 0.0, korelace 1.0) — věcně stejný fit, ne bitově.

## 2. Selekční riziko (úkol 2)

Párové rozdíly z per-second `pnl.csv`, 60 s bloky (8 bloků/fold, poslední 30 s + terminál):

| Pár | Rozsah | Δ | 95% CI (strat.) | 95% CI (MBB) | P(Δ≤0) | kladné bloky |
| --- | --- | ---: | --- | --- | ---: | --- |
| VOL21−TSL0 | F1–F5 | +43774 | [+9.9k, +84.0k] | [+13.2k, +79.6k] | 0.002 | 14/30 (sign p 0.71) |
| VOL21−TSL0 | **F4–F5** | **−865** | [−6.3k, +5.5k] | [−5.9k, +5.6k] | 0.63 | 3/11 |
| RED−TSL0 | F1–F5 | +35994 | [+5.4k, +72.2k] | [+8.5k, +67.2k] | 0.006 | 16/31 |
| RED−TSL0 | **F4–F5** | **−4208** | [−8.4k, −0.7k] | [−7.5k, −1.1k] | 0.99 | 3/12 |
| VOL36.5−TSL0 | F4–F5 | −2500 | [−5.4k, −0.2k] | | 1.00 | 0/6 |
| VOL18−TSL0 | F4–F5 | −4255 | [−9.2k, +1.0k] | | 0.94 | 2/14 |
| VOL21−RAND20 | F1–F5 | +50774 | [+21.4k, +85.7k] | [+24.7k, +82.2k] | 0.000 | 27/40 (sign p 0.02) |
| VOL21−RAND20 | F4–F5 | +9151 | [+1.0k, +18.4k] | | 0.013 | 11/16 |
| RAND20−TSL0 | F4–F5 | −10016 | [−17.1k, −5.1k] | | 1.00 | 1/16 |
| TSL0−HB5 | F1–F5 | +21503 | [+0.4k, +45.7k] | | 0.023 | 19/38 |
| TSL0−HB5 | **F4–F5** | **−3991** | [−7.3k, −0.8k] | | 0.99 | 4/14 |
| C−A (VOL gating nad EDGE2) | F1–F5 | +28721 | [+5.7k, +55.1k] | | 0.005 | 13/28 |
| C−A | F4–F5 | −1385 | [−2.7k, −0.2k] | | 0.99 | 1/9 |
| A−TSL0 (static EDGE2) | F4–F5 | +526 | [−9.7k, +14.6k] | | 0.50 | 4/16 |

Hlavní zjištění:

1. **Zisk VOL21 je jedna až dvě epizody.** 60s bloky VOL21−TSL0 ve F2: `[53, −329, −711, 1627, 16244, 11444, −742, 0]`.
   Dva sousední bloky F2 (≈ 2040–2160 s tapu) dávají 27.7k = 63 % celého +43.8k; top-3 bloky 74 %, top-5 95 %;
   bez top-5 bloků zbývá +2.0k z 37.5 min. Kladných je jen 14 z 30 nenulových bloků (sign test nic).
   Totéž platí pro RED (top-5 = 107 %, zbytek −2.4k), EDGE2 A (top-5 = 126 %, zbytek −6.1k) i C−A (top-5 = 100 %).
   Efektivní počet nezávislých pozorování je řádově 2–3 toxické epizody, ne 5 foldů a ne 37 bloků.
2. **Mimo discovery foldy (F4–F5) nemá žádná varianta z rodiny prokázaný zisk nad TSL0.** VOL21 −865,
   VOL36.5 −2500 a RED −4208 (oba CI pod nulou), VOL18 −4255; C−A −1385. Ani TSL0 nad HB5 (−3991, CI pod nulou).
   Konzistentní obraz: změny snižují expozici v toxických epizodách F2/F3 a v klidných foldech stojí 1–4k / 900 s.
   Ekonomicky to je „pojistka“ s malou prémií, ne prokázaný edge v běžném režimu.
3. **Kontrola RAND20 je slabší, než report uvádí.** VOL21−RAND20 v F4–F5 (+9.2k) je dáno tím, že RAND20 tam
   proti TSL0 ztrácí −10.0k: RAND má pevnou duty 0.2, VOL21 ve F4/F5 jen ~0.13 (Opus A), a RAND tam obchoduje
   75.1k/71.0k lotů proti 84.0k/79.8k u VOL21 (ve F2 naopak 116.7k vs 89.7k). Objem je srovnatelný jen v součtu.
   1s bloky navíc vynucují re-quote churn (ztráta fronty). Opus A duty-matched 10s random (5 seedů) dává
   ve F4 průměr +958 (rozsah −2858…+5721) proti VOL21 −1623 — VOL21 tam není lepší než náhoda.
   RAND20 tedy vyvrací „libovolné rozšíření s duty 0.2 kdykoli“, ne „rozšíření v ztrátových foldech“.
4. **Korekce na mnohonásobné testování (hrubě).** Na identickém plánu je 36 různých (zdroj, fit) registrovaných
   WF konfigurací (21 fixed, 15 refit) + ~14 okenních replay politik Opus A + V/G/HB5 refit z parent experimentu,
   tj. K ≈ 35–50. Normální aproximace bootstrapového SE (60 s): VOL21−TSL0 z = 2.29, p₁ = 0.011 →
   Bonferroni K=35: 0.38; VOL36.5 0.30; RED 0.64; VOL21−RAND20 z = 3.05 → 0.040 (K=35), 0.057 (K=50).
   Bonferroni je konzervativní pro korelované varianty, ale bloková SE je naopak optimistická (autokorelace)
   a hlavní zkreslení — mechanismus vybraný z logů F1–F3 a hodnocený na stejných F2/F3 — žádná korekce
   nezachytí. Jediný čistší test uvnitř train (F4–F5) je nulový.
5. **Citlivost na váhy forecastu.** Zisk VOL21 nad TSL0: fixed +22.5k, refit +43.8k; CAL0 fixed +10.9k → refit −5.1k.
   Perturbace fitu mění „Δ variant“ o ~20k, tj. srovnatelně s celým efektem, který je mimo F2/F3 nulový.

## 3. Je VOL21 (nebo red-only) frozen candidate pro validation? (úkol 3)

Verdikt: **VOL21 lze zmrazit jako jediného kandidáta pro samostatné potvrzení, ale jen s explicitním výkladem,
že validation testuje „pojistku pro toxické epizody“, ne prokázaný zisk.** Red-only nedoporučuji
(mimo discovery škodí: −4208, CI pod nulou; další post-hoc rozdělení). Rev 9 C (A+VOL21, 83142) nedoporučuji
jako náhradu: je to maximum po další selekci, C−A nesplnilo předem dané kritérium (3/5 foldů, F1+F4+F5 = −119)
a A samo je post-hoc z replayů Opus A. Volba maxima z ~40 variant je přesně winner's curse.

Rozhodnout musí uživatel: validation `[3600, 4800)` s je dle pravidel zavřená. **Není to čistý holdout**:
full replay HB5/V/G (parent `r2-20261107-183000z-top-three`, 18:43 UTC) odkryl ekonomiku validation+test
(HB5 +55424 v 3600 s → −57925 v 6000 s, tj. ~−113k za zbytek pásky) a jejich `pnl.csv` je v repu.
Tým tedy ví, že zbytek pásky je pro HB5 nepřátelský, a výzkum „oprav ztrátové režimy“ tím mohl být motivován.
Pass politiky snižující expozici v toxických epizodách je proto částečně očekávatelný a slabší důkaz než
na neviděných datech.

Doporučení k předložení uživateli (vše zapsat a commitnout před otevřením):

1. **Co zmrazit:** `experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py`
   sha256 `d0dd49d0312a65dbd86162713886daa742ea68f5e288e99d962bb9221577b495` beze změny konstant
   (TSL0, VOL_HI 21.0, VOL_WIN 10 s, VOL_EDGE 1.0, obě strany). Žádná další úprava po přečtení této zprávy.
2. **Koeficienty:** jeden kauzální refit `hb25-ols-v1` na celém train `[67, 3600000000)` µs (stejná funkce jako
   fold fity, tj. „6. fold“ expanding plánu), uložený jako artefakt s sha256 coef/intercept/mask **před** během.
   Ne per-fold koeficienty (fold 5 končí na 3150 s, byl by to jiný a horší recipe než ten, který byl měřen);
   ne R1 fixed váhy (scope je refit). Na validation žádné refitování ani adaptace prahu.
3. **Párové kontroly se stejným artefaktem koeficientů a stejným resetem účtu** (flat cold start v 3600 s,
   EOF drain v 4800 s, jako ve WF foldech): TSL0 (primární srovnání) a HB5 (incumbent). Bez párové kontroly
   absolutní PnL nic neříká.
4. **Pass/fail předem:**
   - PASS: PnL(VOL21) − PnL(TSL0) > 0 **a** penalta VOL21 ≤ penalta TSL0 + 250.
   - HARM (fail): Δ < −3000 (≈ dolní 95% mez F4–F5 přeškálovaná na 1200 s je −7k; −3000 je přísnější práh
     „pojistka je dražší než v klidných foldech train“).
   - Diagnostika zapsaná předem: duty VOL flagu na validation a Δ ve flag-on vs flag-off intervalech.
     Pokud duty < 0.15 a |Δ| < 3000, výsledek je **neinformativní** (žádná toxická epizoda), ne „fail“ ani „pass“.
   - Jen jeden běh; po přečtení se nic neladí; test `[4800, 6000)` zůstává rezervovaný.
5. **Co validation (ne)prokáže:** jedno 20min okno s pravděpodobně 0–2 toxickými epizodami. PASS je slučitelný
   s mechanismem, ale neodhadne velikost (train ukazuje, že 2 minuty rozhodují o >60 % efektu) a kvůli
   předchozímu odkrytí ji nelze brát jako nestranné OOS. Δ ≈ 0 je očekávatelné v klidu a nic nevyvrací.
   Prokázat lze hlavně: (a) že VOL21 v jiné části pásky systematicky neškodí, (b) v případě toxické epizody,
   že flag reaguje a ušetří. Statistickou významnost validation nedá. Neautorizuje promotion ani submission.

## 4. Chyby a nesrovnalosti v reportu leada (úkol 4)

1. **TSL0 refit nesplnil vlastní předem dané kritérium, report ho přesto vede jako robustní jádro.** Text 20:11 UTC:
   TSL0 a CAL0 refit „proti stejné refit baseline a stejnému kritériu“ (vyšší total, ≥3/5 párových výher,
   penalta ≤ 1009.36). TSL0 refit: 2/5 výher (jen F2, F3) a penalta 1125.48 > 1009.36 → stejně jako TC refit
   „přenos nepodporován“. Report píše „TSL0 zisk drží“ a v tabulce „kandidát (robustní jádro)“.
   TSL0 je přitom báze všech VOL srovnání; mimo F2/F3 je TSL0−HB5 −3991 (CI pod nulou).
2. **Rev 8 „zisk nese strana snižující inventory“** platí jen v součtu: RED−TSL0 ve F4/F5 −1810/−2398
   (−4208, CI pod nulou), celý zisk RED je z F1–F3 (top-5 bloků = 107 %).
3. **Rev 7 „platí i ve F4/F5 … proti objemově srovnatelné náhodné kontrole +3401 a +5750“** — per fold není
   objemově srovnatelná (viz §2 bod 3); kladný rozdíl je ztráta RAND20 (−10.0k vs TSL0), ne zisk VOL21 (−865).
   Závěr „časování podle volatility nese informaci“ je podložen jen F2/F3 (discovery) a slabou kontrolou.
4. **Počet variant** je v reportu ≈20 / „zhruba 25“; registrovaných různých konfigurací na stejném plánu je 36
   (+ ~14 replay politik Opus A, + parent V/G/HB5) — pro selekční korekci uvádět K ≈ 35–50.
5. **Rev 9 výsledek** (runy existují, v README @ cddbf91f nejsou vyhodnocené): C−A = [+1266, +23354, +5486, −516, −869]
   → 3/5 a F1+F4+F5 = −119 → podle předem daného kritéria vol gating **nemá** samostatný přínos nad statickým
   EDGE2 1.5 a pravidlo říká preferovat jednodušší A. Report by to měl zapsat dřív, než se C (83142) stane headline.
6. **Generovaná sekce katalogu** v hlavičce README tvrdí „neuvedeno“ a „nejsou uložené vývojové běhy“, ačkoli
   pod `experiments/runs` je 42 runů s tímto hypothesis id — katalog není obnovený / runy nejsou propojené
   (`python experiment.py catalog --check` by měl selhat; nespouštěl jsem, L je read-only).
7. Hypotéza r7 cituje „User scope 20:25 UTC“, ale request runu RAND20 je vytvořen 20:19:38 UTC a commit
   `c7bb8767` (scope switch) má 20:19:38 — časové údaje v textu („20:25“, „20:21“) nesedí s receipts.
8. Drobnost: HB5 refit baseline není bitově stejný fit jako pozdější refit runy (rozdíl ~1e-15; neovlivňuje závěr),
   tvrzení „stejný plán, fit a engine“ je věcně v pořádku.

Ověřeno správně: všechny ostatní uvedené totals, foldy a penalty refit referencí; fixed Δ VOL21−TSL0
[+2025, +12404, +10110, +361, −2410]; RAND20 objem 448716 vs 446703; 4/5 výher VOL21 nad TSL0 refit;
Opus A parita okenních replayů s WF (VOL21 foldy shodné).

## Shrnutí pro rozhodnutí

- Raw čísla sedí; problém není účetnictví, ale síla důkazu.
- Zisk celé rodiny (TSL0, VOL*, RED, EDGE2) pochází z ~2–3 epizod v F2/F3, ze kterých byl mechanismus odvozen;
  na F4–F5 je nulový až mírně záporný. Po hrubé korekci na ~35–50 variant není VOL21−TSL0 významné (p_Bonf ≈ 0.4).
- VOL21 je obhajitelný jako jediný zmrazený kandidát s pojistným výkladem a předem daným PASS/HARM/neinformativní
  pravidlem; red-only a rev 9 C ne. Otevření validation je rozhodnutí uživatele a validation není čistý holdout.
