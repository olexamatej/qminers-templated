# Skutečné TRAIN běhy

Pouze skutečné tracker outcome; stejné prostředí/engine ověřit compare. Validation/test zavřené.

| Candidate | Run | PnL | delta T18 | sampled DD | penalty | fills | terminal I | runtime s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| r1-20261107-121500z-t17-C001 | 20261107T122828140921Z-bffc725b80ee | 0.0 | -2836.0 | 0.0 | 0.0 | 0 | 0 | 15.733 |
| r1-20261107-121500z-t18-C001 | 20261107T123924222920Z-86e76db35419 | 2836.0 | 0.0 | 532.0 | 0.0 | 17572 | -2 | 30.777 |
| r1-20261107-121500z-t20-C001 | 20261107T125519628183Z-ea8aed8cea8e | 1590.0 | -1246.0 | 68.0 | 0.0 | 16440 | 2 | 31.676 |
| r1-20261107-121500z-t21-C001 | 20261107T125520781258Z-7582baa6c91c | 1077.0 | -1759.0 | 644.0 | 0.0 | 2647 | 13 | 38.881 |
| r1-20261107-121500z-t22-C001 | 20261107T125627781749Z-74ceb63b207e | 227.0 | -2609.0 | 892.0 | 0.0 | 2120 | 2 | 35.544 |
| r1-20261107-121500z-t19-C001 | 20261107T125725154616Z-aa3dbd14595a | 2643.0 | -193.0 | 765.0 | 0.0 | 2721 | -5 | 30.576 |
| r1-20261107-121500z-r27-C001 | 20261107T125806381402Z-d078c1701bb1 | 4101.0 | 1265.0 | 331.0 | 0.0 | 17119 | 12 | 30.643 |
| r1-20261107-121500z-r28-C001 | 20261107T125851072737Z-bf4d5d98c215 | 2041.0 | -795.0 | 174.0 | 0.0 | 17175 | 7 | 31.231 |
| r1-20261107-121500z-r26-C001 | 20261107T130012496288Z-d48249baba1e | 2818.0 | -18.0 | 514.0 | 0.0 | 11138 | 12 | 30.971 |
| r1-20261107-123100z-inventory-mm-audit-C004 | 20261107T130321897144Z-618a74af9460 | 87906.0 | 85070.0 | 107.0 | 0.0 | 23200 | 20 | 22.104 |

T20: risk tradeoff PnL1590/DD68. T21/T22: nižší PnL i vyšší DD, nepovýšit.
R27quantity2: PnL4101/34190 lots=0.11995 tick/lot proti T18 2836/17572=0.16139; absolutní růst není proporcionální edge.
R28cap10: PnL2041/DD174; explicitně menší risk. R26refresh500ms:2818/DD514, bez přesvědčivého přídavku.
R31: seed11 PnL−325/DD833, seed23 PnL722/DD788; seed47 neproveden podle konvergenční priority. Žádný výběr seedu podle výsledku.
Audit inventory maker starší běhy Python3.13.9 jsou nesrovnatelné s touto cohort3.13.15. C004 překlene prostředí při cap20; není duplicitní stejná baseline.
Nový native engine z main je zachován v Git HEAD; pracovní source pinned na cohort pro srovnání (cohort-source-pin.json), tyto4dočasné změny necommitovat.
R33/T34 odloženy dle přímé priority uživatele; žádný dispatch.

## Konvergence a původ kandidáta

C004 PnL87906 je týmový InventoryMarketMaker od LufyCZ (d8f7e02), ne nový
návrh tohoto DAGu. Původní audit jiného vlákna cap20 C002 běžel Python3.13.9.
Koordinátorův C004 přehrál stejnou strategii/params v cohort3.13.15 a ověřil
každý fill cash/inventory, maxfilledI20; pending exposure zatím gate pending.
C004 runtime22.104s, sampledDD107, penalty0,23200filledIDs,400634lots,I20.
T20/C004 shortlist; R27 PnL4101/DD331 je porovnání velikosti, ne finální výběr.

Strict traincompare C004 vsT18 byl odmítnut pro dodatečný nepoužitý
simulator/native.py v source mapě; prázdný neúspěšný compare výstup není evidence.
Proto nejsou C004 rozdíly prezentované jako úspěšné tracker compare. Pro
validation jsou3configs zmrazené na identických execution source mapách
(validation.frozen.json), bez opakování train. Žádná skrytá změna enginu.

R31 částečná kontrola: seed11 PnL-325/DD833,seed23 PnL722/DD788;47notrun
po uživatelově konvergenční prioritě. Netvrdit dokončení3seedkontroly.
T21/T22 mimo shortlist, další vývoj a R33/T34 odloženy. Před rozhodnutím již
žádný další TRAIN běh není potřeba; čeká actualrisk/blockgate a3validation
běhy z frozen protokolu. Test explicitně zavřený, final se nespouští.

Kampaň uzavřena: [skutečné validation výsledky a zmrazený výběr](FINAL.cs.md). Test zůstává zavřený.
