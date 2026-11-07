# Všechny experimenty: train → eval

Přímé zadání uživatele z 7. 11. 2026: všechny evidované experimenty mají stejný formát, běh na train a následné vyhodnocení na eval. Rozsah zahrnuje všech 78 reportových ID z dosavadního inventáře a všechny zachované implementované konfigurace těchto metod, včetně neúspěšných a duplicit explicitně mapovaných na společný běh.

- Dataset: `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`.
- Train: `[8661,7200000000)` µs, 2 646 627 market eventů.
- Eval: existující `validation`, `[7200000000,9600000000)` µs, 882 283 market eventů.
- Test: nepoužije se.
- Každá obchodní konfigurace má zmrazený zdroj, parametry a seed; train → eval zachovává stejný balík. Modely/transformace se fitují pouze na train. Existující přesně odpovídající train evidence se může znovu použít.
- Engine: native, společný zachycený source/build a Python/dependency prostředí; 5ms latency, depth20, FIFO, fees0, penalty-free ±100, hard potential1000, penalty10000/s. Latency stress má záměrný, explicitní rozdíl latence. Parametry a risk jednotlivých metod se neskrývají.
- Účet: market prefix se rekonstruuje, cash/inventory/orders i stav strategie startují na každém splitu znovu; warmup uvnitř splitu, EOF drain a terminal sweep. Delší prefix není součástí obchodního skóre eval.
- Obchodní metriky: celá společná sada16polí runneru, sampled DD, fills ID i matche/lots, cash/inventory, penalty, cykly, runtime/exit; doplňkově PnL/lot a delta proti stejnosplitovým kontrolám. Analytické/technické a oracle metody zachovávají typ, vlastní definované metriky a stejná train/eval pole; oracle výsledek se neoznačuje za kauzální obchodní politiku.
- Původní reporty, zdroje a výsledky zůstávají v archivu. Každý nový běh má nové ID. Stejný zdroj/parametry/seed může sdílet jeden pár výsledků přes explicitní aliasy.
- Všechny řádky se publikují; žádný výběr pouze vítěze ani tuning po eval. Chyba pokusu se uchová a opraví novým pokusem. Chybějící implementace se nesmí vydávat za dokončený běh.

Tento přímý požadavek výslovně autorizuje eval všech experimentů; dřívější týmový limit12validačních konfigurací se na tuto kompletní popisnou evaluaci nepoužije. Nejde o submission ani o nový výběr strategie. Evidence expozice se zachová jako metadata, nebude nahrazovat požadovanou train/eval tabulku.
