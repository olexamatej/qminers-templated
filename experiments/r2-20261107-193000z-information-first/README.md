# r2-20261107-193000z-information-first — proč HB5 na Round 2 ztrácí: graf hypotéz a rychlé rozlišující testy

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · claude-opus-5-5 · high; Dominik Huml · claude-opus-5-5 · xhigh.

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
| [20261107T202913430924Z-283e0ac760ad](../runs/20261107T202913430924Z-283e0ac760ad/outcome.json) | r2-20261107-193000z-information-first-tsl0-e2 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 54420.9 | 13190 | 745.13 |
| [20261107T202913449699Z-f4362ab1a83e](../runs/20261107T202913449699Z-f4362ab1a83e/outcome.json) | r2-20261107-193000z-information-first-tsl0-e2-vol21 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 83142 | 4916 | 350 |
| [20261107T202913449788Z-8c457a36963d](../runs/20261107T202913449788Z-8c457a36963d/outcome.json) | r2-20261107-193000z-information-first-tsl0-e2-vol21s1 | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 68657 | 6279 | 300 |
| [20261107T203153574355Z-022cc5b6d2f3](../runs/20261107T203153574355Z-022cc5b6d2f3/outcome.json) | r2-20261107-193000z-information-first-e2-10 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 48496.6 | 18791.2 | 1010.37 |
| [20261107T203153591851Z-d4a9dd8c5bf4](../runs/20261107T203153591851Z-d4a9dd8c5bf4/outcome.json) | r2-20261107-193000z-information-first-e2-20 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 55233.8 | 12788.1 | 753.21 |
| [20261107T203153598964Z-69663c116eac](../runs/20261107T203153598964Z-69663c116eac/outcome.json) | r2-20261107-193000z-information-first-hb5-e2 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 30682.2 | 31977 | 619.83 |
| [20261107T203153618504Z-e8bc1853f0eb](../runs/20261107T203153618504Z-e8bc1853f0eb/outcome.json) | r2-20261107-193000z-information-first-trend80 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 58628 | 10034 | 938.97 |
| [20261107T203420218950Z-f2a5f31afd7b](../runs/20261107T203420218950Z-f2a5f31afd7b/outcome.json) | r2-20261107-193000z-information-first-tsl0-e2 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 78662.9 | 14441.6 | 1055.13 |
| [20261107T203420219138Z-8a64a5153a93](../runs/20261107T203420219138Z-8a64a5153a93/outcome.json) | r2-20261107-193000z-information-first-tsl0-e2-vol21 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 118630 | 6207 | 795.52 |
| [20261107T203420243873Z-54d732f88709](../runs/20261107T203420243873Z-54d732f88709/outcome.json) | r2-20261107-193000z-information-first-tsl0-noimp | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 56524.4 | 23150.2 | 902.59 |
| [20261107T203420278396Z-1ad9f4ac86ea](../runs/20261107T203420278396Z-1ad9f4ac86ea/outcome.json) | r2-20261107-193000z-information-first-tsl0-vol21 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 122202 | 7135 | 1339.7 |
| [20261107T203420287788Z-d80db8b68069](../runs/20261107T203420287788Z-d80db8b68069/outcome.json) | r2-20261107-193000z-information-first-hb5-tsl0 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 75119.1 | 25413.5 | 1728.94 |
| [20261107T203420301136Z-ee5998f6c1be](../runs/20261107T203420301136Z-ee5998f6c1be/outcome.json) | r2-20261107-193000z-information-first-hb5-fixed | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 52799.1 | 42217 | 1059.94 |
| [20261107T203702487195Z-07a8e40ec06a](../runs/20261107T203702487195Z-07a8e40ec06a/outcome.json) | r2-20261107-193000z-information-first-tsl0-noimp | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 98944.8 | 20177.5 | 1083.24 |
| [20261107T203702488759Z-2606e9e4d4b5](../runs/20261107T203702488759Z-2606e9e4d4b5/outcome.json) | r2-20261107-193000z-information-first-tsl0-noflip-hi | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 99665.1 | 15543 | 2145.94 |
| [20261107T203702510241Z-f76ae8ee306f](../runs/20261107T203702510241Z-f76ae8ee306f/outcome.json) | r2-20261107-193000z-information-first-tsl0-noflip-hi | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 49032.9 | 17652 | 1316.05 |
| [20261107T203857191109Z-b9b484338227](../runs/20261107T203857191109Z-b9b484338227/outcome.json) | r2-20261107-193000z-information-first-tsl0-noimp-noflip | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 124421 | 9585 | 1119.16 |
| [20261107T203857195521Z-9384d1d9921f](../runs/20261107T203857195521Z-9384d1d9921f/outcome.json) | r2-20261107-193000z-information-first-tsl0-noimp-noflip | Dominik Huml · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 69160.3 | 13540.2 | 996.65 |
| [20261107T205417000973Z-ff88833c3cf6](../runs/20261107T205417000973Z-ff88833c3cf6/outcome.json) | r2-20261107-193000z-information-first-tsl0-e2-vol21s1-r14 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train / walk-forward | Dokončeno | 95922.5 | 7135 | 745.52 |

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
| TSL0 refit / CAL0 refit | `…856547763c07` / `…36bbfc3af02b` | 31497.52 / 4934.47 | +21503 / −5060 vs HB5 refit | 2/5, 1/5 | | 1125 / 1341 | TSL0 má vyšší součet, ale refit kritérium nesplnil; CAL0 ne |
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

### Revize 9: statické EDGE2 vs volatilitní gating (výsledek 20:33 UTC, R2 refit)

| Varianta | Run | Total | Δ vs TSL0 | Foldy | Penalta | Max fold DD | Loty |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| A = TSL0 + EDGE2 1.5 | `20261107T202913430924Z-283e0ac760ad` | 54420.87 | +22923.35 | [19707, −2158, 7535, 13454, 15883] | 745.13 | 13190 | 430383 |
| B = A + VOL21 jen spread 1 | `20261107T202913449788Z-8c457a36963d` | 68657.00 | +37159.48 | [20225, 9431, 11015, 12946, 15040] | 300.00 | 6279 | 387227 |
| C = A + VOL21 všude | `20261107T202913449699Z-f4362ab1a83e` | **83142.00** | +51644.48 | [20973, 21196, 13021, 12938, 15014] | 350.00 | 4916 | 367590 |

A reprodukuje refit okenní replay Opus A (+22923) přesně. C − A po foldech je [+1266, +23354, +5486, −516, −869]: kladné ve 3/5 foldech a součet přes F1, F4 a F5 je −119. Předem dané kritérium (≥4/5 a součet přes F1, F4, F5 > 0) **neprošlo**. Samostatný přínos volatilitního gatingu nad statickým EDGE2 mimo discovery foldy F2/F3 tedy není doložen a podle pravidla preferuji jednodušší A. C má nejvyšší PnL a výrazně nižší riziko (nejhorší fold +12938, DD 4916), ale jeho náskok před A je soustředěn ve F2. EDGE2 1.5 je také post-hoc nález (Opus A, jedna hodnota) a na stejných 5 foldech jsme testovali kolem 40 variant.

**Nesrovnalost v kritériu revize 9 (zapsáno 20:35 UTC).** Opus A formuloval kritérium jako „VOL21 − A > 0 v ≥4/5 foldech a součet přes F1, F4, F5 > 0“, tedy volatilitní gating *místo* statického EDGE2. Lead ho do `hypothesis-r9.json` zaregistroval jako **C − A**, tedy gating *navíc k* EDGE2. Výsledky:
- **Registrované C − A:** [+1266, +23354, +5486, −516, −869], 3/5 foldů, součet přes F1, F4, F5 −119. **Neprošlo.**
- **Původní formulace VOL21 − A:** [+2200, +13654, +6387, −3631, +2240], 4/5 foldů, součet přes F1, F4, F5 +809. Prošlo hraničně a přesně podle predikce z replayů Opus A.

Rozhoduje registrované kritérium, takže samostatný přínos gatingu nad EDGE2 není doložen. Jako náhrada statického EDGE2 vychází gating hraničně lépe a jeho přínos je soustředěn ve F2.

### Revize 10: robustnost EDGE2 (výsledek 20:36 UTC, R2 refit)

| Varianta | Run | Total | Δ vs ref. | Δ po foldech | Penalta | Max fold DD |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| TSL0 + EDGE2 1.0 | `20261107T203153574355Z-022cc5b6d2f3` | 48496.63 | +16999.11 vs TSL0 | [+1713, +6979, +3941, +3563, +803] | 1010.37 | 18791 |
| TSL0 + EDGE2 2.0 | `20261107T203153591851Z-d4a9dd8c5bf4` | 55233.79 | +23736.27 vs TSL0 | [+2274, +15257, +8422, +1299, −3516] | 753.21 | 12788 |
| HB5 + EDGE2 1.5 (bez TSL0) | `20261107T203153598964Z-69663c116eac` | 30682.17 | +20687.53 vs HB5 | [+2408, +10753, +7052, +1711, −1237] | 619.83 | 31977 |
| TSL0 + trend80 (WF) | `20261107T203153618504Z-e8bc1853f0eb` | 58628.03 | +27130.51 vs TSL0 | [+2010, +21144, +9097, −2182, −2939] | 938.97 | 10034 |

Předem daná kritéria:
- **Robustnost: prošla.** EDGE2 1.0 i 2.0 přidávají ≥ 11461.68; EDGE2 1.0 zlepšuje všech 5 foldů včetně F4 a F5.
- **Nezávislost na TSL0: prošla.** +20688 je v pásmu ±50 % kolem +22923, efekty TSL0 a EDGE2 jsou přibližně aditivní.
- **Trend80:** WF přesně reprodukuje okenní replay Opus A (+27131).

Integrováno: Sol8 refit logy F1–F5 pro HB5, TSL0, VOL21 a VOL21red (20/20 shodných s WF, mimo git v `/home/dev/.t3/r2-refit-logs-20261107/`, manifest v `research/r2_refit_logs_20261107/`); Sol9 technická připravenost (`research/r2_candidate_ready_20261107/`: runtime celého train 39.5 s v reference enginu a 35.1 s native, RSS ~50 MB). Sol9 označil `import math` jako FAIL vůči literálnímu seznamu ze zadání; HB5 se stejným importem byl v R1 submitnut, serverový allowlist ale tato práce neověřila.

### Revize 11: purged K-fold mimo discovery okna + MAX_IMPROVE 0 (výsledek 20:40 UTC, R2 refit)

Purged K-fold je doplňková diagnostika (fit používá i budoucí bloky), srovnání jsou párová při stejném fitu bloku. Bloky: [67,720), [720,1440), [1440,2160), [2160,2880), [2880,3600) s; bloky 1–2 leží v prefixu, na kterém jsme tyto varianty dosud nehodnotili.

| PK varianta | Run | Total | Bloky |
| --- | --- | ---: | --- |
| HB5 | `20261107T203420301136Z-ee5998f6c1be` | 52799.06 | [5692, 31395, −15931, 2749, 28894] |
| TSL0 | `20261107T203420287788Z-d80db8b68069` | 75119.06 | [13975, 25009, 3401, 6686, 26048] |
| A (TSL0+EDGE2 1.5) | `20261107T203420218950Z-f2a5f31afd7b` | 78662.87 | [26583, 15273, 11672, 7460, 17675] |
| C (A+VOL21) | `20261107T203420219138Z-8a64a5153a93` | 118630.48 | [32267, 14453, 45060, 9981, 16870] |
| TSL0+VOL21 | `20261107T203420278396Z-1ad9f4ac86ea` | 122202.30 | [29527, 22772, 32630, 15220, 22054] |

Rozdíly v blocích 1 / 2: A−TSL0 +12608 / −9736; C−A +5684 / −820; VOL21−TSL0 +15552 / −2237; TSL0−HB5 +8283 / −6386. Podle předem daného čtení (kladné v obou blocích) **se přenos mimo discovery okna neprokázal pro žádnou z politik**. Blok 1 je pro všechny výrazně kladný, blok 2 pro všechny záporný. V součtech přes všechny bloky pořadí VOL21 > C > A > TSL0 > HB5 drží.

MAX_IMPROVE 0 (expanding WF) `20261107T203420243873Z-54d732f88709`: 56524.41, tj. +25026.89 vs TSL0; foldy [15777, −11607, 11673, 19643, 21039], Δ po foldech [−2454, +4483, +11126, +8197, +3674]; penalta 902.59. Kritérium (≥ 50 % zisku A) **prošlo**: zisk EDGE2 vysvětluje především to, že kotace nezlepšujeme dovnitř širokého spreadu. Na rozdíl od EDGE2 1.5 pomáhá i ve F4 a F5. Jde o post-hoc test mechanismu, ne o předem vybraného kandidáta.

### Opravy reportu podle Opus C (audit `research/r2_opus_c_evidence_20261107/`, worker b1d96234), 20:41 UTC

1. **TSL0 refit nesplnil vlastní předem dané kritérium** (2/5 párových výher, penalta 1125.48 > 1009.36). Označení „robustní jádro“ výše bylo nepřesné: TSL0 má vyšší součet s refit vahami (+21503), ale formálně neprošel. Ve F4+F5 je proti HB5 −3991.
2. „Zisk VOL nese strana snižující inventory“ platí jen v součtu. Ve F4 a F5 je red-only proti TSL0 záporné.
3. RAND20 je objemově srovnatelný jen v součtu. Ve F4 a F5 rozšiřuje častěji (0.2 vs ~0.13) a obchoduje o 11 % méně lotů, takže tamní výhra VOL21 nad RAND20 je slabší důkaz.
4. Počet testovaných variant na stejném plánu je 36 registrovaných, s replay politikami Opus A asi 50 (dříve uvedeno ~20–40).
5. Bloková analýza (60s bloky, autokorelace 0.40, intervaly optimistické): VOL21−TSL0 +43774, ale 63 % zisku tvoří dva sousední bloky ve F2 (~2040–2160 s); ve F4–F5 VOL21 −865 [−6.3k, +5.5k]. Bonferroni p ≈ 0.38 (VOL21−TSL0).
6. Časová značka: změnu scope jsem v textu uvedl ve 20:25 UTC. Pokyn ve skutečnosti přišel před registrací RAND20, ta je z 20:19 UTC (`hypothesis-r7`, run 20:19:38). Platí časy v commitech a záznamech runů.

### Revize 12: NOFLIP a purged K-fold (výsledek 20:46 UTC, R2 refit)

| Varianta | Run | Total | Δ vs ref. | Δ po foldech/blocích | Penalta |
| --- | --- | ---: | ---: | --- | ---: |
| NOFLIP_HI (expanding) | `20261107T203702510241Z-f76ae8ee306f` | 49032.95 | +17535.43 vs TSL0 | [+2797, +9936, +5645, −626, −217] | 1316.05 |
| NOFLIP_HI (PK) | `20261107T203702488759Z-2606e9e4d4b5` | 99665.06 | +24546.00 vs PK TSL0 | [+7438, +1135, +12881, +4270, −1178] | 2145.94 |
| MAX_IMPROVE 0 (PK) | `20261107T203702487195Z-07a8e40ec06a` | 98944.76 | +23825.70 vs PK TSL0 | [+3398, +2967, +822, +16520, +119] | 1083.24 |

NOFLIP podle kritéria Opus B: ΔB = +17535 leží mezi hranicemi FAIL (≤ +10797) a PASS (≥ +21596) a vyhrává ve 3/5 foldech, výsledek je tedy **nerozhodný**. Kontrola F4+F5 (−843 ≥ −2000) prošla. Zákaz flipu ve vysoké volatilitě vysvětluje asi polovinu zisku red-only (+35994); zbytek dělá rozšíření redukční strany i bez flipu. V purged K-fold jsou NOFLIP i MAX_IMPROVE 0 kladné v obou prefixových blocích 1–2. Jako jediné dvě politiky tak splnily předem dané čtení přenosu mimo discovery. MAX_IMPROVE 0 je kladný ve všech 5 PK blocích a ve 4/5 expanding foldech (včetně F4 a F5). Oba nápady ale vznikly až po prohlédnutí výsledků na stejném train.

### Revize 13: MAX_IMPROVE 0 + NOFLIP_HI (výsledek 20:44 UTC, R2 refit)

| Varianta | Run | Total | Δ vs ref. | Foldy / bloky | Penalta | Max fold DD |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| TSL0+MAX_IMPROVE 0+NOFLIP (expanding) | `20261107T203857195521Z-9384d1d9921f` | **69160.35** | +12635.94 vs MAX_IMPROVE 0; +37662.83 vs TSL0 | [12665, 662, 15570, 19756, 20508] | 996.65 | 13540 |
| totéž (purged K-fold) | `20261107T203857191109Z-b9b484338227` | 124420.84 | +49301.78 vs PK TSL0 | [22065, 27420, 17350, 31268, 26318] | 1119.16 | 9585 |

Předem dané kritérium **prošlo**:
- total 69160 > max(56524, 49033);
- proti MAX_IMPROVE 0 vyhrává 3/5 foldů (Δ [−3112, +12269, +3897, +113, −531]);
- v PK je lepší než PK TSL0 v obou prefixových blocích (+8091, +2411), ve skutečnosti ve všech 5 blocích.

Všech 5 expanding foldů je kladných (nejhorší +662). Proti TSL0 vyhrává 4/5 foldů (F1 −5565). Celkově je kombinace nižší než C (83142), ale C neprošlo kontrolami mimo discovery okna, kdežto tato kombinace ano.

Omezení: oba mechanismy vznikly po prohlédnutí výsledků na stejném R2 train (celkem ~45 variant); PK je doplňková diagnostika s fitem z budoucích bloků. Vývojová selekce, ne potvrzení.

### Revize 14: volatilitní gating při spreadu 1 mimo epizodu ve F2 (výsledek 20:57 UTC, purged K-fold, R2 refit)

Návrh přišel z kampaně toxicity (`research/r2-toxicity-model` 4ceb64ea). Její Opus-B rozložil VOL21 − TSL0 na A +22.9k, B − A +14.2k (81 % ve F2) a VOL21 − B +6.6k.

B (A + VOL21 jen při spreadu 1) PK `20261107T205417000973Z-ff88833c3cf6`: 95922.48, bloky [28257, 14239, 26905, 9762, 16760], penalta 745.52. B − A (PK A `…f2a5f31afd7b`) po blocích: [+1674, −1034, +15233, +2302, −915].
- Mimo blok 3, který obsahuje epizodu 2040–2160 s: součet +2027, kladné 2 ze 4 bloků.
- Podle předem daného pravidla jde o **nerozhodný výsledek**: není to artefakt (součet > 0), ale ani robustní přínos (méně než 3/4 bloků).
- Převážná část efektu volatility při spreadu 1 leží v bloku s epizodou.

Integrováno 20:50–20:57 UTC:
- **Sol12 (`0cd734e3`):** zmrazené kandidátní soubory s jedním kauzálním HB25 fitem na [67,3600000000) µs. Nejpozdější informace končí v 3599995512 µs. Hashe jsou v `research/r2_frozen_candidates_20261107/manifest.json`. Jeho F5 sanity je uvnitř vzorku, protože fit zahrnuje F5.
- **Sol13:** refit logy pro K1, MAX_IMPROVE 0, NOFLIP a A (20/20 shodných s WF).
- **Připravené, nespuštěné varianty:** Sol14 K1 + EDGE2 jen při spreadu ≥ 3, Sol15 K1 + blokace po vlastním take.
- **Luna4 a Luna5:** HTML graf a koncept rozhodovacích podkladů.

**EDGE2 placebo (Sol11 `01e1ff1c`, prereg Opus D, p* = 0.70 zmrazeno v `c41973b9`, 20:59 UTC):** formálně FAIL. ΔA +22923 ≤ medián placeba +25812.34, při objemech v toleranci (28951 vs 27810 lotů). **Omezení:** předepsaný hash bloku nezahrnoval seed, takže všech 10 seedů dalo identickou masku i PnL. Jde tedy o jedinou randomizaci, ne o 10 nezávislých. Závěr „EDGE2 ≈ škrcení účasti při spreadu ≥ 2, ne lepší výběr fillů“ je konzistentní s Opus D, ale statisticky slabý. Nepřeměřeno, protože EDGE2 není součástí kandidáta K1.

### Audit předregistrace a protokol validation (Opus F, claude-opus-5-5 / xhigh, worker `6c14b9b3`, 21:00 UTC)

**Pořadí sedí.** U 12 posuzovaných runů revizí 6, 9, 12 a 13 předcházela registrace kritéria vzniku runu (hypotéza → kandidát → run, čistý git). Verdikty v reportu odpovídají raw outcomes.

**Co jsem v reportu neuvedl a doplňuji:**
- r9: výsledek byl předem znám z refit okenních replayů Opus A.
- r12: výsledek F2 NOFLIP (−6154) jsem měl z replaye Sol6 integrovaného asi 20 s před registrací.
- K1 (r13) jsem vybral proto, že jeho složky prošly prefixovými PK bloky 1–2. Jeho kladné PK bloky 1–2 proto nejsou nezávislá kontrola.
- Rizikové podmínky (penalta, nejhorší fold) obsahovala kritéria r1–r6; r8 jen penaltu; r7 a r9–r13 žádnou.

**Rozsah hledání:** asi 77 ekonomických vyhodnocení, ~46 různých politik na stejných refit foldech.

**Rozpad zisku K1 (+37663 vs TSL0):**
- 97 % tvoří pět 60s bloků.
- Ve F4–F5 přidává K1 +11453, celé z MAX_IMPROVE 0; ze dvou třetin z jediného bloku ve F4.
- NOFLIP přidává zisk jen ve F2, ale zlepšuje nejhorší fold z −11607 na +662.

**Protokol pro uživatele** (`research/r2_opus_f_protocol_20261107/PROTOCOL.md`):
- Zmrazit K1 s jedním refitem na celém train (artefakt Sol12) a párově spustit TSL0 a HB5 se stejnými koeficienty.
- Kritérium commitnout jako novou revizi **před** otevřením validation. Δ1 = K1 − TSL0, Δ2 = K1 − HB5:

| Verdikt | Podmínka |
| --- | --- |
| INVALID | kterýkoli run selže nebo nesedí hash |
| HARM | Δ1 ≤ −6000, nebo Δ2 ≤ −7000, nebo penalta K1 > penalta TSL0 + 1500 |
| PASS | Δ1 ≥ +3000 a zároveň Δ2 ≥ 0 a penalta K1 ≤ penalta TSL0 + 500 |
| NEUTRAL | jinak |

Validation [3600,4800) s byla ekonomicky odkryta full replayem HB5/V/G a jde o jediné 20minutové okno. Neprokáže tedy významnost ani velikost efektu. Otevřít ji může jen uživatel.

**Před případnou submission nutno vyřešit mimo výzkum:** zbývající počet submissions na dashboardu, runtime K1, allowlist `math` (ověřit, že R1 submission HB5 se stejným importem skutečně proběhla) a riziko inventory (K1 drží polovinu času ±100).


### Převzetí po Claude 429 (gpt-6.1-sol / high)

Dominik Huml / gpt-6.1-sol / high převzal původní checkout `research/r2-information-first` na `28a8bf08` v čistém stavu. Falsifikace K1 (původní Opus E) již byla samostatně obnovena na Sol, proto nebyl vytvořen náhradní experiment ani nový worker. Běžící úlohy zachovány. Nové vhodné ekonomické WF patří na uživatelem autorizovaný vzdálený upload runner; capability URL zůstává pouze v runtime konfiguraci mimo Git. Read-only health při převzetí: HTTP 200, 6/32 aktivních, standardní pětifoldový expanding protokol s init 0.375 a očekávaný R2 dataset. Health sám neprokazuje shodu evaluatoru pro ekonomické srovnání.

Integrovaná QA Luny6 (`162289d5`, původní audit gpt-6-luna / xhigh) potvrdila čísla, našla ale zastaralé závěry TSL0/TSL0+CAL0 v tabulce a grafu. Ty jsou opravené na nesplněné refit kritérium. Chybějící dokončený run revize 14 je doplněn do existujícího ledgeru a párově proti PK A; plán, fit, dataset a execution nastavení byly ověřeny jako shodné. Raw runner records se nemění.

Ověření této opravy je L0: výsledný HTML payload a CSV proti raw outcomes, opakované sestavení generátoru a projektová kontrola katalogu. Žádná změna obchodní politiky, promotion, validation/test ani soutěžní submission.


### Falsifikace K1 dokončena: matching neplatný (worker `4cdd99f1`)

Původní Opus E (claude-opus-5-5 / xhigh), dokončení Dominik Huml / gpt-6.1-sol / high. [Úplný report](../../research/r2_opus_e_k1_20261107/README.md), původní předregistrace `63e61bbe`, dodatek `00b1ce7d`; celá historie integrována přes merge.

| Mechanismus | Δ proti TSL0 | Medián placeba Δ | Výsledek |
| --- | ---: | ---: | --- |
| MAX_IMPROVE 0 | +25026.89 | +4264.00 | PASS; aggregate objem +1.43 % proti cíli |
| K1 | +37662.83 | +32795.78 | MATCHING_INVALID; redukční objem +13.07 % |
| NOFLIP_HI | +17535.43 | +30514.46 | MATCHING_INVALID; objem +10.43 % |

K1 nadále splňuje původní kritérium revize 13, ale **rozhodující placebo jej nepotvrdilo ani nevyvrátilo**, protože nesplnilo shodu objemu. Ani nominálně jeho rezerva nad mediánem (+4867.05) nedosahuje předepsaných +5000. Samostatné MAX_IMPROVE 0 prošlo proti deseti náhodným maskám; matching je však pouze součtem přes pět foldů, nikoli uvnitř každého stavu. Jde o podporu vůči konkrétnímu placebu na exponovaném train, nikoli obecný důkaz.

Audit při integraci znovu prošel: 24/24 referenčních PnL shodných na haléř, AST původního K1 odpovídá vypnutému placebu, každé ze tří placeb má 10 různých PnL průběhů i seedových masek. Markouty u konce foldu mají zkrácený horizont; nelze je číst jako příspěvky do PnL.

A1 zůstalo na 100/150 kalibračních foldech; testovací seedy 21–30 se nespustily. Dispečer 196648 zastaven, osm aktivních workerů doběhlo (`results/dispatch_stop.json`). Potvrzení této skutečnosti dorazilo v dokončeném reportu; původní otevřená koordinační mezera je uzavřena. Nové lokální ekonomické běhy nepřidány. Remote API neposkytuje potřebné M2/MV buckety ani PK; dokončení A1 vyžaduje podporovaný způsob získání bucketů a ověření evaluatoru s matched server baseline. A1 tímto nedostává verdikt a žádný nový remote job není vydáván za dokončený.

**Aktuální rozhodnutí:** K1 není prokázaný nástupce. Nejsilnější podpora konkrétního execution mechanismu je nyní pro nezlepšování kotací dovnitř širokého spreadu (`MAX_IMPROVE 0`). Připravené rozšíření K1 o spread≥3 EDGE2 a post-take guard zůstává nespuštěné. Žádná promotion, submission ani nové otevření validation/test. Paralelní jump-risk diagnostika má registraci v lokálním main `12807501`, report shodný s `81ae4908`; cizí dirty práce zachována.


### Full-tape a segment reporting: explicitní uživatelská výjimka

Nový výslovný pokyn uživatele otevírá celou veřejnou R2 `[67,5999996014)` µs pro jeden souvislý replay a vyžaduje vedle něj každý resetovaný WF fold i jeho agregaci. Optimalizace dál používá původní expanding train-only protokol; tato výjimka nepovoluje submission a veřejná páska není nezávislý holdout.

[Generovaný PnL view](../../research/r2_information_first_20261107/pnl-views.json) pokrývá všech 63 záznamů vlastního ledgeru. Obsahuje přesnou identitu zdroje a dat, foldová okna, reset režim, baseline odkazy a oddělené `full_tape`/`measured_segment`. Generátor odmítá nesoulad foldového součtu s outcome; foldový součet nikdy nevyplní full-tape PnL. U dvou historických fixed-source případů (HB5, G) znovu používá skutečný continuous replay až po shodě strategie, datasetu, engine source hashes a execution nastavení. Tyto výsledky nejsou R2 refit výsledky. Ostatní full údaje jsou `pnl=null`, `status=unavailable`: autorizovaný remote API zatím nemá dokumentovaný continuous mód. Žádný nový lokální backtest ani náhradní WF nebyl spuštěn.

Návrh budoucího continuous benchmarku pro R2-refit kohortu: stejný HB25 fit na celém train `[67,3600000000)` pro kandidáta i baseline, poté souvislý účet přes celou pásku. Fit prefix bude in-sample; budoucí OOS fold váhy se do něj nepřenášejí. Toto je plán, nikoli provedené měření. Konkrétní požadavek vlastníkovi runneru je [issue #2](https://github.com/olexamatej/qminers-templated/issues/2); koordinaci následné podpory přebírá jeden infrastrukturní vlastník.

Aktuální integrace uchovává celé information-first i jump-risk historie přes `--no-ff`; vlastní původní větve jsou také uložené na remote. Nová implementační práce IFJ fit adaptéru bude oddělená a žádné staré výsledky zde nepřeznačí na IFJ benchmark.


**Novější pokyn uživatele: full replay odložen.** Dřívější výjimka a reporting zůstávají v evidenci, ale full/continuous mód se nyní neimplementuje a nové full joby se nespouštějí. Chybějící PnL zůstává unavailable. Požadavek issue #2 byl uzavřen jako odložený. IFJ prefix-fit adaptér pokračuje nezávisle pro stávajících pět train WF foldů.


### Closure under the latest user instruction

Decision: `archive` for further economics in this legacy campaign. HB5/TSL0/K1/VOL21/placebo history and reusable mechanisms are preserved, but no new economic jobs are authorized for these directions relative to the stronger current IFJ benchmark. The only continuing direction owned by this thread is the separately registered [IFJ causal prefix-fit adapter](../r2-20261107-214500z-ifj-prefix-fit/README.md). This does not reclassify any historical result or authorize promotion/submission.
