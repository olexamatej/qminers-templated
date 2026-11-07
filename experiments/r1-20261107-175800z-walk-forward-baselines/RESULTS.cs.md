# Výsledky společných walk-forward baseline

Všech 25/25 skutečných replayů dokončeno na native enginu. Použit pouze původní train segment; validation/test se neotevíraly. Původní zdroje HB5/G/HB1/queue-mm se nezměnily, V vypíná pouze ENTRY. HB modely mají před každým oknem nově fitované váhy.

| Model | PnL pěti účtů | PnL/s | Nejhorší fold | Pokuta | Δ proti HB5 po foldech |
| --- | ---: | ---: | ---: | ---: | --- |
| [hb5](../runs/20261107T180408655544Z-15d9f81a9993/outcome.json) | 262916.38 | 58.426 | 50842.46 | 757.62 | +0.00, +0.00, +0.00, +0.00, +0.00 |
| [v](../runs/20261107T180408655494Z-2f010072ba0d/outcome.json) | 258573.38 | 57.461 | 49853.00 | 757.62 | -1772.00, -807.00, -993.00, -76.00, -695.00 |
| [hb1](../runs/20261107T180532911302Z-9c169c56ad9f/outcome.json) | 218188.00 | 48.486 | 41819.00 | 0.00 | -6346.00, -10125.73, -10898.00, -11225.19, -6133.46 |
| [g](../runs/20261107T180532476259Z-9eea1ee67731/outcome.json) | 255385.38 | 56.752 | 48517.00 | 757.62 | -3108.00, -733.00, -1187.00, -1091.00, -1412.00 |
| [queue-mm](../runs/20261107T180652423444Z-e45d1ca3978e/outcome.json) | 179678.00 | 39.928 | 31970.00 | 0.00 | -12845.00, -20714.73, -18420.00, -20312.19, -10946.46 |

HB5 vede ve všech pěti oknech proti V i G. V také poráží G ve všech pěti oknech. Celkový rozdíl HB5 proti G je +7531, tedy přibližně +2,95 %. Proti V přidává ENTRY +4343. Tento výsledek podporuje ponechání HB5 jako baseline v daném protokolu. Nejde o nový nezávislý holdout ani o důkaz budoucího kola.

Absolutní PnL se nesrovnává s historickými 696155 z celé pásky. Každý model zde hodnotí přibližně 4500 sekund, má pět samostatných účtů a fold-specific váhy. Původní studie HB5 na [3600,9600) měla jiná okna.

Rozhodnutí: dokončený baseline bridge, bez nové promotion a bez submission. Původní výsledky jsou zachované. Pro další kandidáty použij příslušné run ID jako baseline a `experiment.py compare`, který zkontroluje konkrétní plán a zdroje execution. Změny katalogu nebo formátování reportu samy výpočetní protokol nemění.

Kohorta: [neměnný přehled](cohorts/20261107T180408372627Z-5c508959fabe.json). Folds, fit receipts, captured source, result, metadata a PnL CSV jsou v odkazovaných centrálních run records. Bulk trénovací arrays jsou v ignorovaných logs a lze je znovu vytvořit.
