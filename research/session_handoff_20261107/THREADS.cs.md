# Převzetí starých sessions před Round 2

Read-only audit 7. 11. 2026 přibližně 18:36–18:39 UTC. Přečteny konce všech 23 dalších top-level/fork vláken mimo aktuální vlákno a tři samostatně kontrolovaná hlavní vlákna. Celkem 363 zpráv/plánů, všechny stránky po zvoleném tail offsetu spotřebované, žádné zkrácené položky. Nejde o kompletní nový audit tool activity nebo živých podúloh. Nic nebylo přepnuto, zastaveno ani uspořádáno.

## Co ponechat pro nový trh

- HB5 jako incumbent policy a G/V/HB1/queue-mm jako párové kontroly. Staré koeficienty ani R1 PnL nejsou důkaz pro R2.
- Shared expanding walk-forward jako default, rolling pro předregistrovaný drift experiment, purged-kfold jen jako doplňková budoucí-training diagnostika. Prefix knihy, private fill accounting, EOF drain, fit-only-past, source/data identita.
- G → V → HB5 odděluje execution/take pojistky od ENTRY. Predikční kalibrace a skutečná ekonomika plnění jsou dvě různé otázky.
- Source-backed neúspěchy zachovat, aby se neopakovaly: mnoho koeficientů optimalizovaných přímo na PnL; stejné withdrawal filtry; hluboké queue-bank vrstvy; nesprávné míchání full a resetovaných bloků.
- Ponechat CORE a výsledkové records, vynechat znovuspouštění starých R1 sweepů kvůli dokumentaci.

## Co ještě převzít, než zahodíme pracovní prostředí

- Zkontrolovat unikátní necommitnutý legacy cv.py v qm-kfold; uzavření vlákna samo soubor nemaže.
- Audit top10 má hotové 22-config/50-run evidence ve vlastním worktree i přes status cancelled.
- Pareto HB5 pred×1.6 stress není hotový výsledek, jen nabídka. Při novém trhu nejdřív baseline/refit, ne doplňovat R1 stress.
- Žádná z těchto 23 tails nedokládá nový R2 trading výsledek. Nezaměňovat staré 'běží' zprávy za aktuální procesní stav.

## Round 2 podle aktuálního uloženého origin/main

Round2 SHA `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, 2 193 064 eventů, 100 min. Zamčené train [0.000067,3600), validation [3600,4800), test [4800,5999.996014). Manifest existuje, data znovu neregistrovat. Hlavní další ekonomický krok: přeměřit key policies na R2 train, nikoli pokračovat R1. Podklady byly čteny přes Git objekty, bez tržní analýzy nebo backtestu. Remote freshness nebyla ověřena.

## Pokrytí a doporučení pro uzavření

Všech 23 níže je podle T3 terminal/idle. Devět bylo unsettled, ostatní již settled. Všechna lze po kontrole živých podúloh a plánovaných automatů uspat/settle. Doporučení samo nepotvrzuje, že nezávislý OS proces neběží.

| Vlákno | Stav / settled | Co převzít |
| --- | --- | --- |
| [Compare REVEALACUE Top Three Rankings](t3-thread://v1/56faca30-cf5f-43d9-aff1-6f23b779d4cb) | completed / true | Hotovo: 21 replayů HB1–HB3; walk-forward refit +0,18/+0,70/+0,66 %, pod 1% kritériem. Zachovat workflow a receipts; žádný důvod znovu běžet R1. Artefakt `/tmp/qminers-walkforward-top3-20261107/experiments/r1-20261107-155700z-walkforward-top3/README.md`. |
| [Round 1 Market Data Insights](t3-thread://v1/a5ca7b25-4ad8-44eb-a17e-8bf6339f2237) | completed / true | Historické vysvětlení R1 dashboardu. Starý leaderboard 650k a spekulace o limitech jiných týmů nejsou R2 důkaz; žádná rozpracovaná implementace. |
| [K-fold: HB5 vs G vs HB1-3](t3-thread://v1/mcp:fd876004-045a-49a2-bdeb-7c8fd4415fdf) | completed / false | Zachovat rozdělení forecast → policy → execution → risk a párové ablace G → V → HB5. HB5 kalibrace omezuje takes, nikoli pasivní forecast. Původní 60kombinační CV není dokončené; nahradil jej shared WF baseline bridge. Vysvětlující ukázka byla publikována, není to obchodní důkaz. |
| [Pareto grid: take-replace riziko vs PnL](t3-thread://v1/mcp:82fc6a56-03d6-4af4-8f7f-82cfb067ebe4) | failed / false | G-calm má smysl jako risk alternativa. Pred×1.6 stress na HB5 byl pouze nabídnut, nikoli měřen. Uživatel řekl 'konec tohoto'; API 429 není chybějící ekonomický výsledek. Report `experiments/r1-20261107-164500z-take-replace-pareto/README.md`. |
| [Walk-forward: HB5 a G vs HB1-3](t3-thread://v1/mcp:4a044b72-aa36-44de-a7e7-3c0d77ad242f) | cancelled / false | Zrušeno před měřením, žádné nové výsledky ani commity. Kontrola potvrdila shodný HB25 forecast v G/HB5/HB1. Stará tvrzení o prokázaném overfitu HB5 na základě jiné pásky jsou přehnaná; pozdější private přenos byl dobrý. |
| [HB5 vs G Walk-Forward K-Fold](t3-thread://v1/9507b3ae-b2dc-42b4-940c-42ff1ec4eefa) | completed / false | Pouze fork/orchestrace dvou starých WF/k-fold vláken. Žádný další finální výsledek; odkazy a výchozí předpoklady jsou historické. |
| [Assess HB5 Bullish Overfitting](t3-thread://v1/02fe8b5b-4c7e-4ce7-a1ff-947434819533) | completed / false | Rozjel staré k-fold porovnání, sám nemá nový výsledek. Zachovat caveat o hyperparameter-selection bias; nerozbíhat znovu R1. |
| [Audit Fiber Local Trading Claims](t3-thread://v1/2fb7d12e-f1d5-4162-9a41-2f68d4e1ffb2) | completed / false | Audit G doložil Python/native paritu, účetnictví a standalone sandbox scan. Staré doporučení submit G bylo překonané HB5 submission. Report `experiments/r1-20261107-151500z-take-replace/README.md`. |
| [Top 10 strategií: total versus validation PnL](t3-thread://v1/mcp:7fcf53af-3fc1-418c-b541-6d5880365a99) | cancelled / false | Dokončen audit 22 konfigurací / 50 native běhů. Zachovat TABLE/PARAMETERS a reset-vs-continuous rozdíl. Artefakty ve worktree `/home/dev/.t3/worktrees/qminers-templated/t3-82f515cc/experiments/r1-20261107-154000z-pnl-validation-audit/`. Status cancelled neznamená chybějící finální report. |
| [Push Market-Making Strategy Research](t3-thread://v1/108109ae-eca4-455b-822e-7e3803194f3c) | completed / false | Zachránit necommitnutý `/home/dev/projects/personal/qm-kfold/experiments/r1-20261107-144405z-kfold-blocks/cv.py`, pokud ještě není archivovaný. Je to starý 4dev-fold+B5-lock harness, funkčně nahrazený shared evaluator. Finální zpráva říká žádný skutečný ledger/B5 lock, pouze temp testy. |
| [Standardize Experiment Results](t3-thread://v1/3c0c3e5b-57a6-4504-a9c6-15b6cafbdb58) | completed / true | Standardizace hotová a pushnutá. Převzít evidence identity, zachycené source a generovaný katalog; staré PnL není R2 baseline. |
| [Round 1 · paralelní exekuce DAG · 40 Luna / 5 Sol](t3-thread://v1/mcp:cd9f54e9-2f7b-4c57-887f-b99d0ee99dd5) | completed / true | Round1 DAG hotový a integrovaný; 40/5 fanout není plán pro nový trh. Zachovat diagnózy a registr; staré stopy neopakovat hromadně. |
| [Qminers: hloubková analýza sample datasetu](t3-thread://v1/mcp:577c0733-3d37-4ec7-9b9c-8a6ea58330c9) | completed / false | Historická analýza sample a integrace dokončena/pushnuta. Důležitý holdout-exposure audit zůstává validní, stará mikrostruktura a ekonomika nejsou R2 fakta. |
| [Push Market-Making Strategy Research fork](t3-thread://v1/cc8a1682-fab3-4282-999a-b46165ecf43a) | idle / true | Idle fork se starým přehledem před HB5. Starý C004/submission návrh už nepoužívat. Oracle je hindsight benchmark, nikoli kauzální dosažitelný cíl. |
| [Rewrite Experiment Docs Clearly](t3-thread://v1/040cf45f-619b-46f5-872a-3d98eb323530) | completed / true | Poučení zůstává: append-only běhy se nepřepisují; po integraci regenerovat katalog. Souběžný zápis nebyl doložen jako hlavní performance bottleneck. Hotová dokumentace. |
| [Experimentální dashboard a přehled trhu](t3-thread://v1/64093a5f-da98-4433-8fad-b81620e3dc71) | completed / true | Dashboard dokončen/pushnut. Staré zprávy o portu 8053 nejsou aktuální runtime důkaz. Zachovat UI/source, ne starou session. |
| [Start Local Dashboard on Port 9999](t3-thread://v1/085dc8ca-d20e-4487-8612-c9057a590177) | completed / true | Pouze historické spuštění portu 9999. Zpráva HTTP200 nedokazuje dnešní běh procesu. |
| [Improve Trading Dashboard Comparisons](t3-thread://v1/314d6909-d525-4890-bd92-bb80e75505e9) | cancelled / true | Dashboard integrace dokončena/pushnuta, 133 testů tehdy. Cancelled thread obsahuje hotový výsledek. Port9999 a stale-main výpis jsou historické. |
| [Remove Costly CI Workflow](t3-thread://v1/df37fc47-34bb-4f7e-bd9f-942c4699a595) | completed / true | Záměrné odstranění CI a vypnutí konkrétního workflow. Neobnovovat jako vedlejší efekt cleanupu. Staré tvrzení no running jobs neověřuje dnešní GitHub stav. |
| [Unclear Request: “cus bus”](t3-thread://v1/36292c1e-15bf-4d66-85b6-6d593c3cff3c) | completed / true | Core znalosti a zdrojové odkazy dokončené/pushnuté. Zachovat CORE_KNOWLEDGE, nepokračovat staré neurčité vlákno. |
| [Review Experiment Tracking Progress](t3-thread://v1/be4a2d42-388d-485b-b3b3-1e9a51a4e1f6) | cancelled / true | Starý tracking audit a merge dokončen. Platí immutable evidence a exposure discipline, staré kandidátní pořadí a stale checkout čísla ne. |
| [Qminers: časové splity a unseen evaluace](t3-thread://v1/mcp:1586d907-a569-4f68-8bf2-143036ed720b) | completed / true | Historické R1 split lockování. Pro R2 použít nový manifest 88ff641e, nikoli původní R1 120/40/40. Holdout režim a metadata-only import jsou reusable postup. |
| [Qminers: časové splity a unseen evaluace fork](t3-thread://v1/c81c082f-ab7a-4928-9c91-1c249e078010) | idle / true | Idle fork téhož R1 split-lock vlákna, bez samostatné rozpracované implementace. |

