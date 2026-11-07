# r0-20261107-114016z-order-lifecycle — Lifecycle a konzervativní rezervace

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r0-20261107-114016z-order-lifecycle / playground / Codex |
| Vetva | `experiments/r0-20261107-114016z-order-lifecycle` |
| Stav / rozhodnutí | planned / pending |
| Vytvořeno | 2026-11-07 11:40:16 UTC |
| Parent | Nová implementace; starter trend_follower.py na 02a8a82 je pouze příklad známé lifecycle chyby |
| Baseline | Přesné očekávané stavy ledgeru a skutečný ExchangeSimulator; ekonomický baseline není součást technického kontraktu |
| Kód | [strategy.py](strategy.py); bez povýšení do strategies/ |

## 1. Hypotéza

Okamžité rezervace sendů a účtování pouze jednotlivých privátních matchů udrží obě worst-case expozice v H=90 a zabrání blokování po IOC residual, partial fill a failed modify/cancel.

Úspěch: všechny povinné dosažitelné scénáře plánu 02 projdou s přesným inventory/cash, zachovanou rezervací až do potvrzení a bez deadlocku. Žádný predikční model ani ekonomické tvrzení. Data jsou malé předem sestavené syntetické tapes, bez train/holdout nebo tuningu; jeden kontrakt, bez sweepu. Testy porovnají ledger s engine po každém callbacku a explicitní očekávání. Pro ekonomické měření nejsou tyto tapes vhodné.

## 2. Mechanismus

Navržený, zatím neověřený: bounded mapa aktivních ID, accepted a pending action na objednávku, privátní fill accounting, oddělená kapacita pro nový send a pro existující order. Cancel/modify se posílá pouze accepted LIMITům bez čekající akce. Public absence pouze nastaví queue unknown.

Zdroje: CORE_KNOWLEDGE.md §5–7/12; simulator/models.py, strategy.py a simulator.py activation/matching; deep report „Private-event reconciliation“ a „Inventory, pending exposure, and size“; Gemini §4.2 helpery. Zdrojové reporty jsou cizí necommitnuté vstupy; jejich hashe budou v provenance.

## 3. Výsledky po spuštění

**not run**. Technický kontrakt může být přijat bez ekonomické propagace. Private repository a antoninkriz Read access: neověřeno; žádný push ani submission.
