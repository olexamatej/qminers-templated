# R2 runner ledger — 7. 11. 2026

## Rozsah a zdroj

Ledger sjednocuje záznamy v `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/experiments/runs` s časovými prefixy `20261107T18*`, `T19*`, `T20*` a candidate dataset SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Lead checkout `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first` byl čten pouze read-only. Zahrnuto je **62 R2 záznamů**; 5 jiných datasetů z rozsahu časových složek je vynecháno.

`ledger.csv` má jeden řádek na záznam, včetně selhání a requestů bez hotového outcome. `paired.csv` obsahuje pouze hotové `hb25-ols-v1` běhy a srovnává je uvnitř `r2-refit`. `fixed` je označen `fixed-R1-historical` a zůstává jako historie. Žádné běhy nebyly spuštěny.

Fit/protocol pocházejí z `request.json:evaluation`; metriky z `outcome.json`. `lots` = runner `traded_volume`; `max_fold_dd` = maximum `drawdown_sampled` přes dostupné foldy. `fills` je runner počet vyplněných order ID. Duplicita vyžaduje stejný candidate ID a fit i bitově stejné kompletní top-level a per-fold metriky; `duplicate_of` odkazuje na první běh. Dataset/plan/source hashes a `model_available_us` jsou zachovány v ledgeru.

Připravil: **Dominik Huml · gpt-6-luna · xhigh**. Ingest timestamp UTC: 2026-11-07 20:41:49.

## Headline: R2 refit (hb25-ols-v1)

Párová výhra je striktně `Δ fold PnL > 0`; remízy jsou uvedeny v CSV. Foldy jsou vývojové výsledky na R2 train, nikoli důkaz kauzality ani statistické významnosti. Reference: HB5 refit `20261107T183344112005Z-a7af836057c5`; TSL0 refit `20261107T200419379116Z-856547763c07`.

| Run | Candidate | PnL | Δ vs HB5 refit; wins | Δ vs TSL0 refit; wins |
| --- | --- | ---: | ---: | ---: |
| `20261107T183342580805Z-cffb3448ab74` | `r2-20261107-183000z-top-three-v` | 6 522.64 | -3 472.00; 0/5 | -24 974.88; 2/5 |
| `20261107T183343744518Z-877ab4b8f0ec` | `r2-20261107-183000z-top-three-g` | 10 086.13 | +91.49; 2/5 | -21 411.39; 0/5 |
| `20261107T183344112005Z-a7af836057c5` | `r2-20261107-183000z-top-three-hb5` | 9 994.64 | reference | -21 502.88; 3/5 |
| `20261107T200311672107Z-2b87775cc9c5` | `r2-20261107-193000z-information-first-tsl0-cal0` | 17 418.72 | +7 424.08; 2/5 | -14 078.80; 2/5 |
| `20261107T200419369590Z-36bbfc3af02b` | `r2-20261107-193000z-information-first-hb5-cal0` | 4 934.47 | -5 060.17; 1/5 | -26 563.05; 2/5 |
| `20261107T200419379116Z-856547763c07` | `r2-20261107-193000z-information-first-hb5-tsl0` | 31 497.52 | +21 502.88; 2/5 | reference |
| `20261107T200914766696Z-cacbe697918a` | `r2-20261107-193000z-information-first-tsl0-vol21` | 75 271.16 | +65 276.52; 3/5 | +43 773.64; 4/5 |
| `20261107T201043727753Z-2581dacea96a` | `r2-20261107-193000z-information-first-tsl0-vol18` | 65 181.16 | +55 186.52; 2/5 | +33 683.64; 3/5 |
| `20261107T201043749903Z-575900e47ab0` | `r2-20261107-193000z-information-first-tsl0-vol36` | 75 868.16 | +65 873.52; 3/5 | +44 370.64; 3/5 |
| `20261107T201938388318Z-a4d861aef464` | `r2-20261107-193000z-information-first-tsl0-rand20` | 24 497.44 | +14 502.80; 3/5 | -7 000.08; 2/5 |
| `20261107T202128285890Z-5d361cd5c752` | `r2-20261107-193000z-information-first-tsl0-vol21-red` | 67 491.15 | +57 496.51; 3/5 | +35 993.63; 3/5 |
| `20261107T202128294173Z-35f0d29c0168` | `r2-20261107-193000z-information-first-tsl0-vol21-inc` | 39 552.99 | +29 558.35; 3/5 | +8 055.47; 5/5 |
| `20261107T202913430924Z-283e0ac760ad` | `r2-20261107-193000z-information-first-tsl0-e2` | 54 420.87 | +44 426.23; 3/5 | +22 923.35; 4/5 |
| `20261107T202913449699Z-f4362ab1a83e` | `r2-20261107-193000z-information-first-tsl0-e2-vol21` | 83 142.00 | +73 147.36; 3/5 | +51 644.48; 4/5 |
| `20261107T202913449788Z-8c457a36963d` | `r2-20261107-193000z-information-first-tsl0-e2-vol21s1` | 68 657.00 | +58 662.36; 3/5 | +37 159.48; 4/5 |
| `20261107T203153574355Z-022cc5b6d2f3` | `r2-20261107-193000z-information-first-e2-10` | 48 496.63 | +38 501.99; 4/5 | +16 999.11; 5/5 |
| `20261107T203153591851Z-d4a9dd8c5bf4` | `r2-20261107-193000z-information-first-e2-20` | 55 233.79 | +45 239.15; 3/5 | +23 736.27; 4/5 |
| `20261107T203153598964Z-69663c116eac` | `r2-20261107-193000z-information-first-hb5-e2` | 30 682.17 | +20 687.53; 4/5 | -815.35; 3/5 |
| `20261107T203153618504Z-e8bc1853f0eb` | `r2-20261107-193000z-information-first-trend80` | 58 628.03 | +48 633.39; 3/5 | +27 130.51; 3/5 |
| `20261107T203420243873Z-54d732f88709` | `r2-20261107-193000z-information-first-tsl0-noimp` | 56 524.41 | +46 529.77; 4/5 | +25 026.89; 4/5 |
| `20261107T203702510241Z-f76ae8ee306f` | `r2-20261107-193000z-information-first-tsl0-noflip-hi` | 49 032.95 | +39 038.31; 3/5 | +17 535.43; 3/5 |
| `20261107T203857195521Z-9384d1d9921f` | `r2-20261107-193000z-information-first-tsl0-noimp-noflip` | 69 160.35 | +59 165.71; 4/5 | +37 662.83; 4/5 |

`paired.csv` obsahuje per-fold delty pro každé ne-self srovnání refit expanding běhu se shodným evaluation protocol a plan hash vůči oběma povoleným referencím. Selhané, pending a jiné evaluation protokoly nemají párový výsledek.

## Refity s jiným evaluation protokolem

Jde o `hb25-ols-v1`, ale jejich evaluation protocol/plan se liší od expanding WF referencí; proto nejsou v headline ani v paired.csv. Per-fold hodnoty (pokud jsou k dispozici) zůstávají v ledgeru.

| Run | Candidate | Evaluation protocol | Status | Total PnL |
| --- | --- | --- | --- | ---: |
| `20261107T203420218950Z-f2a5f31afd7b` | `r2-20261107-193000z-information-first-tsl0-e2` | purged-kfold-v1 | completed | 78 662.87 |
| `20261107T203420219138Z-8a64a5153a93` | `r2-20261107-193000z-information-first-tsl0-e2-vol21` | purged-kfold-v1 | completed | 118 630.48 |
| `20261107T203420278396Z-1ad9f4ac86ea` | `r2-20261107-193000z-information-first-tsl0-vol21` | purged-kfold-v1 | completed | 122 202.30 |
| `20261107T203420287788Z-d80db8b68069` | `r2-20261107-193000z-information-first-hb5-tsl0` | purged-kfold-v1 | completed | 75 119.06 |
| `20261107T203420301136Z-ee5998f6c1be` | `r2-20261107-193000z-information-first-hb5-fixed` | purged-kfold-v1 | completed | 52 799.06 |
| `20261107T203702487195Z-07a8e40ec06a` | `r2-20261107-193000z-information-first-tsl0-noimp` | purged-kfold-v1 | completed | 98 944.76 |
| `20261107T203702488759Z-2606e9e4d4b5` | `r2-20261107-193000z-information-first-tsl0-noflip-hi` | purged-kfold-v1 | completed | 99 665.06 |
| `20261107T203857191109Z-b9b484338227` | `r2-20261107-193000z-information-first-tsl0-noimp-noflip` | purged-kfold-v1 | completed | 124 420.84 |

## VOL varianty a discovery foldy

Podle revize 6 byl VOL mechanismus zvolen po prohlédnutí diagnostických logů F1–F3; proto jsou F1–F3 označeny discovery foldy a F4–F5 post-discovery částí. Všechny jsou stále stejný exponovaný R2 train, nejde o holdout. Delty níže jsou proti TSL0 se stejným fitem.

### Rozhodovací protokol: refit

| Candidate | Δ total | Δ F1–F3 | Δ F4–F5 | Δ F1 / F2 / F3 / F4 / F5 | wins |
| --- | ---: | ---: | ---: | --- | ---: |
| `r2-20261107-193000z-information-first-trend80` | +27 130.51 | +32 251.51 | -5 121.00 | +2 010.00, +21 144.17, +9 097.34, -2 182.00, -2 939.00 | 3/5 (tie 0) |
| `r2-20261107-193000z-information-first-tsl0-e2-vol21` | +51 644.48 | +52 503.48 | -859.00 | +2 742.84, +37 286.17, +12 474.47, +1 492.00, -2 351.00 | 4/5 (tie 0) |
| `r2-20261107-193000z-information-first-tsl0-e2-vol21s1` | +37 159.48 | +37 984.48 | -825.00 | +1 994.84, +25 521.17, +10 468.47, +1 500.00, -2 325.00 | 4/5 (tie 0) |
| `r2-20261107-193000z-information-first-tsl0-vol18` | +33 683.64 | +37 938.64 | -4 255.00 | +65.00, +26 828.17, +11 045.47, -2 942.00, -1 313.00 | 3/5 (tie 0) |
| `r2-20261107-193000z-information-first-tsl0-vol21` | +43 773.64 | +44 638.64 | -865.00 | +3 677.00, +27 586.17, +13 375.47, -1 623.00, +758.00 | 4/5 (tie 0) |
| `r2-20261107-193000z-information-first-tsl0-vol21-inc` | +8 055.47 | +7 647.47 | +408.00 | +1 538.00, +3 710.00, +2 399.47, +217.00, +191.00 | 5/5 (tie 0) |
| `r2-20261107-193000z-information-first-tsl0-vol21-red` | +35 993.63 | +40 201.63 | -4 208.00 | +4 071.00, +23 142.02, +12 988.61, -1 810.00, -2 398.00 | 3/5 (tie 0) |
| `r2-20261107-193000z-information-first-tsl0-vol36` | +44 370.64 | +46 870.64 | -2 500.00 | +4 135.00, +29 553.17, +13 182.47, -108.00, -2 392.00 | 3/5 (tie 0) |

### Fixed-R1 historical protokol

Pouze historické srovnání proti fixed TSL0 `20261107T195628249786Z-b97c04caa0f2`. Není součástí aktuálního rozhodování.

| Candidate | Δ total | Δ F1–F3 | Δ F4–F5 | Δ F1 / F2 / F3 / F4 / F5 | wins |
| --- | ---: | ---: | ---: | --- | ---: |
| `r2-20261107-193000z-information-first-tsl0-vol18` | +17 534.65 | +21 554.65 | -4 020.00 | -1 210.00, +11 561.65, +11 203.00, +142.00, -4 162.00 | 3/5 (tie 0) |
| `r2-20261107-193000z-information-first-tsl0-vol21` | +22 489.65 | +24 538.65 | -2 049.00 | +2 025.00, +12 403.65, +10 110.00, +361.00, -2 410.00 | 4/5 (tie 0) |
| `r2-20261107-193000z-information-first-tsl0-vol36` | +26 879.65 | +26 049.65 | +830.00 | +1 287.00, +13 953.65, +10 809.00, +1 669.00, -839.00 | 4/5 (tie 0) |

## Fixed-R1 historical run inventory

Fixed běhy zůstávají v ledgeru jako auditní historie; fold PnL a diffy jsou v CSV.

| Run | Candidate | Status | PnL | duplicate_of |
| --- | --- | --- | ---: | --- |
| `20261107T193215469453Z-0e6f17bfe799` | `r2-20261107-193000z-information-first-hb5-fixed` | failed | — | — |
| `20261107T193215504280Z-4e9fae12dfac` | `r2-20261107-193000z-information-first-hb8-ur-th085` | failed | — | — |
| `20261107T193215516076Z-5bc5b75909ea` | `r2-20261107-193000z-information-first-hb8-uonly-th085` | failed | — | — |
| `20261107T193215539361Z-33a0e45cdb16` | `r2-20261107-193000z-information-first-hb8-shipped` | failed | — | — |
| `20261107T193215558228Z-61b6fd905731` | `r2-20261107-193000z-information-first-hb8-ronly-th085` | failed | — | — |
| `20261107T193230405313Z-2219743f3fc6` | `r2-20261107-193000z-information-first-hb8-ronly-th085` | completed | 14 498.87 | — |
| `20261107T193230405380Z-56e89ae94031` | `r2-20261107-193000z-information-first-hb5-fixed` | completed | 14 498.87 | — |
| `20261107T193230469893Z-b22c6cc70358` | `r2-20261107-193000z-information-first-hb8-uonly-th085` | completed | 13 495.87 | — |
| `20261107T193230485059Z-a74229826d35` | `r2-20261107-193000z-information-first-hb8-shipped` | completed | 9 324.23 | — |
| `20261107T193230518496Z-08cd319b1d46` | `r2-20261107-193000z-information-first-hb8-ur-th085` | completed | 8 903.87 | — |
| `20261107T195628230357Z-949dfb2f93e2` | `r2-20261107-193000z-information-first-hb5-cal0` | completed | 25 447.87 | — |
| `20261107T195628235477Z-9c3748aa9b77` | `r2-20261107-193000z-information-first-hb5-oppq0` | completed | 14 103.87 | — |
| `20261107T195628249786Z-b97c04caa0f2` | `r2-20261107-193000z-information-first-hb5-tsl0` | completed | 27 052.35 | — |
| `20261107T195702898932Z-9e1013ab1377` | `r2-20261107-193000z-information-first-hb5-oppq0` | completed | 14 103.87 | `20261107T195628235477Z-9c3748aa9b77` |
| `20261107T195702939875Z-76063101075c` | `r2-20261107-193000z-information-first-hb5-tsl0` | completed | 27 052.35 | `20261107T195628249786Z-b97c04caa0f2` |
| `20261107T195702941161Z-33519dfd54a3` | `r2-20261107-193000z-information-first-hb5-cal0` | completed | 25 447.87 | `20261107T195628230357Z-949dfb2f93e2` |
| `20261107T195721509522Z-23b03c962304` | `r2-20261107-193000z-information-first-hb5-zeropred` | completed | -27 842.10 | — |
| `20261107T195721509694Z-cfb76df3ec60` | `r2-20261107-193000z-information-first-hb5-edgered0` | completed | 14 718.87 | — |
| `20261107T195721517284Z-aca7ee7d5ea0` | `r2-20261107-193000z-information-first-hb5-noskew` | completed | -21 242.16 | — |
| `20261107T195759349413Z-35654b6f5ec5` | `r2-20261107-193000z-information-first-hb5-zeropred` | completed | -27 842.10 | `20261107T195721509522Z-23b03c962304` |
| `20261107T195759389055Z-e2ca34312c5d` | `r2-20261107-193000z-information-first-hb5-noskew` | completed | -21 242.16 | `20261107T195721517284Z-aca7ee7d5ea0` |
| `20261107T195759389136Z-648cd4291256` | `r2-20261107-193000z-information-first-hb5-edgered0` | completed | 14 718.87 | `20261107T195721509694Z-cfb76df3ec60` |
| `20261107T200006509819Z-b38a80e7a648` | `r2-20261107-193000z-information-first-tsl0-cal0` | completed | 39 882.35 | — |
| `20261107T200006509977Z-7942d7b11774` | `r2-20261107-193000z-information-first-g-fixed` | completed | 36 278.97 | — |
| `20261107T200006541291Z-19ced110392f` | `r2-20261107-193000z-information-first-gates0` | completed | 38 815.97 | — |
| `20261107T200152542433Z-bfbd6d936858` | `r2-20261107-193000z-information-first-tc-depth1` | completed | 39 693.35 | — |
| `20261107T200152543792Z-c07f08dd9953` | `r2-20261107-193000z-information-first-tc-depth0` | completed | 27 333.35 | — |
| `20261107T200543668713Z-5aceeae7d5c8` | `r2-20261107-193000z-information-first-tsl0-sizek` | completed | 28 027.06 | — |
| `20261107T200543671846Z-28eccd0cbf74` | `r2-20261107-193000z-information-first-tsl0-size100` | completed | 25 871.35 | — |
| `20261107T200914760734Z-bfdb92a2692a` | `r2-20261107-193000z-information-first-tsl0-vol21` | completed | 49 542.00 | — |
| `20261107T201043729007Z-578727910e56` | `r2-20261107-193000z-information-first-tsl0-vol36` | completed | 53 932.00 | — |
| `20261107T201043729251Z-72e5c9f7b4e1` | `r2-20261107-193000z-information-first-tsl0-vol18` | completed | 44 587.00 | — |

## Nesrovnatelnosti a report audit

1. **Nový scope:** §3a původního reportu nastavuje fixed jako výchozí běhy a refit jako výjimku. Podle aktuálního zadání je rozhodovací benchmark pouze `hb25-ols-v1`; fixed výsledky proto zůstávají v oddělené historické části tohoto ledgeru. Lead report nebyl upravován.

2. **Párové výhry v §3a:** sloupec „Párové výhry“ neuvádí u každého řádku ID referenčního runu; report používá podle varianty HB5, TSL0 nebo TC. Čísla bez konkrétní reference nelze bezpečně spojit do jedné srovnávací tabulky. `paired.csv` explicitně obsahuje ID reference a fit.

3. **Revize 6, VOL21 fixed:** přesné delty proti TSL0 jsou `['+2 025.00', '+12 403.65', '+10 110.00', '+361.00', '-2 410.00']`. Jejich součty jsou F1–F3 +24 538.65 a F4–F5 -2 049.00. Čísla v reportu odpovídají po zaokrouhlení.

4. **Revize 6, VOL21 refit:** proti TSL0 refit je total delta +43 773.64; discovery/post-discovery rozpad je v tabulce výše. Reportem uvedené total a 4/5 paired wins odpovídají raw outcomes.

5. **Revize 7 a 8:** zveřejněné totaly a fold PnL pro RAND20 a VOL21-side varianty souhlasí s raw outcomes po zaokrouhlení; všechny jsou v paired CSV přepočítány proti HB5 i TSL0 refit.

6. **Revize 9:** tři refit běhy A/B/C jsou dokončené a zahrnuté v ledgeru. Reportované C−A fold delty `[+1266, +23354, +5486, −516, −869]` znamenají 3/5 kladných foldů a součet F1/F4/F5 −119; předem dané kritérium 4/5 plus kladný součet tedy neprojde. To je interní srovnání revize 9; paired.csv zůstává omezené na požadované HB5/TSL0 reference.

7. **Předchozí ingest:** 20 řádků z `/tmp/r2-decisions-current-20261107T2008Z/records.csv` bylo zkontrolováno proti raw outcomes; per-fold hodnoty souhlasí, 2 totaly byly v ingestu zaokrouhleny na 2 desetinná místa.

## Omezení

- R2 je filtrován přes candidate dataset ID; jiné datasetové záznamy ze stejných časových složek jsou vynechány.
- Failed a pending řádky mají prázdné metriky; chyba selhání nebo absence outcome je uvedena v `status_detail`.
- Policy diffy vycházejí z dodaných `DIFFS*.txt`; u V/G a shipped HB8 chybí úplný diff proti HB5, což je v ledgeru výslovně označeno.
- Paired wins jsou popisné počty na pěti fold výstupech. Nejsou tvrzením o příčině.

## Doplnění po QA (gpt-6.1-sol / high)

Revize 14 doplněna do ledgeru (celkem 63 záznamů) a párově proti PK A se shodným plánem, fitem, datasetem a execution nastavením. Run `20261107T205417000973Z-ff88833c3cf6`: 95922.48; B−A po blocích [+1674, −1034, +15233, +2302, −915]. Mimo blok 3 je +2027 ve 2/4 kladných blocích: nerozhodné. Původní tabulky výše zachovávají stav původního ingestu.
