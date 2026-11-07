# Skutečné TRAIN běhy

Všechny řádky ze skutečných immutable tracker request/outcome. Validation/test zavřené.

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

T20: nižší PnL, výrazně nižší DD/expozice; risk tradeoff, ne dominance.
T21: nižší PnL a vyšší DD; nepovýšit; R31 kontrola a markouty následují.
T22: PnL227/DD892, za T18 i T21; nepovýšit.
T19: PnL2643/DD765, nižší četnost; bez zlepšení nad T18.
DD je sekundově vzorkovaný. TRAIN evidence není unseen profitabilita.
T19/R27/R28 používají přesný T18 source s explicitními params; implementační kopie nejsou podmínkou měření.
