# r0-20261107-114421z-queue-conditioned-cancel

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r0-20261107-114421z-queue-conditioned-cancel / playground / Codex |
| Vetva | `experiments/r0-20261107-114421z-queue-conditioned-cancel` |
| Stav / rozhodnutí | planned / pending |
| Vytvořeno | 2026-11-07 11:44:21 UTC |
| Parent / baseline | Nová implementace plánu 06; stejný maker, QI gate a hysteresis; queue policy blind. Změřený maker 03 ani dokončená diagnostika 01 dosud nejsou na main. |
| Kód | [strategy.py](strategy.py); bez povýšení |

## 1. Hypotéza

Queue-conditioned toxicity cancellation zlepší PnL vůči queue-blind gate se stejnou hysteresis. Deep a Gemini jsou protichůdné alternativy.

Předem určené kritérium: nulová penalty a přesný ledger; kladná agregovaná ΔPnL a ΔPnL ve dvou předem oddělených pozdějších blocích; kladný net PnL proti no-trade při jednom lotu. Technické testy samy ekonomickou hypotézu nepotvrzují.

Protokol: žádné ekonomické měření/tuning před zmrazeným makerem 03 a validací 01. Převezmeme ověřené časové hranice 01 a zachováme prefix replay/warmup. Sample již byl agregátně prohlédnut; nejde o holdout. Nyní pouze deterministické syntetické mechanické testy. Rozpočet: persistence keep vs requote (h=0 vs 1 tick); toxicity blind/Deep/Gemini s týmž QI a add/off hysteresis. Žádný fitted model. QI je neověřený signál; prahy 0.2/0.4/0.6/0.8 a normalizovaná front fraction 0.2 jsou předem zvolená testovací nastavení, nikoli naučené parametry.

## 2. Co funguje a jak

Navrženo, zatím neověřeno: viditelná FIFO fronta, entry až první public pozorování po acceptance, unknown mimo cutoff, rezervace pending akcí, keep/requote a alternativní toxicity flags. Risk má přednost. Modify technický kontrakt, bez samostatného ekonomického tvrzení.

Zdroje: olexa-plan/06; CORE_KNOWLEDGE.md §5–6; simulator/simulator.py insert/visible_views/_activate_modify; deep report Queue awareness a matice G; Gemini §3.4 a reconcile. Necommitnuté zdroje budou identifikovány hashem.

## 3. Výsledky po spuštění

**not run**. Ekonomická část čeká na 03/01. Private repo/antoninkriz Read neověřeno. Žádný push ani submission.
