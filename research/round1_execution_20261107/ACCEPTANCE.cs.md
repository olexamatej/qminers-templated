# Přijaté technické přípravy

Koordinátor zkontroloval skutečný diff, handoff a implementaci a spustil lokální testy v integračním checkoutu. Jde o přípravy, nikoli ekonomická měření.

| Fáze | Ověření | Výsledek | Další vstup |
| --- | --- | --- | --- |
| T17.prepare | 2 syntetické testy skutečného enginu; hash strategie shodný se starterem | PASS, účetní pole 0 | D08 před train baseline |
| S09.prepare | 14 testů včetně CLI, NPZ/CSV, kauzality, purge a bootstrap oracle | PASS | D02 a D05/D06 evidence |
| S11.prepare | 10 testů včetně event vs sampled OFI, rovnosti časů, párového bootstrap oracle | PASS | D02 schema/formule a D04/D05/D06 evidence |
| R29.prepare | 5 testů obou stran ledgeru a poplatků 0/0.1/0.5 | PASS | T18 ledger + stejný run PnL |

S09 samostatně používá všechny dostupné touch příklady. S11 vyžaduje navíc předchozí 100ms feature okno uvnitř bloku. Přímé porovnání S11 se S09 proto musí používat společné masky, targety a bootstrap přes consumer.evaluate v S11; dvě oddělené tabulky s různými počty nejsou párové srovnání. D02 musí dodat epoch-aligned 100ms grid pro S11 (71999 bodů v celém train), nebo explicitní ověřený adapter. Jeho skutečná kompatibilita zatím neověřena.

Původní handoffy a source hashe zůstávají beze změny; evidence cest a commitů je v runtime.json a jednotlivých handoffech. Všechny čtyři ekonomické výsledky nadále not run.
