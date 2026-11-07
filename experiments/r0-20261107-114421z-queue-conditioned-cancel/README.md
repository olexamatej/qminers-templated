# r0-20261107-114421z-queue-conditioned-cancel

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r0-20261107-114421z-queue-conditioned-cancel / playground / Codex |
| Vetva | `experiments/r0-20261107-114421z-queue-conditioned-cancel` |

| Vytvořeno | 2026-11-07 11:44:21 UTC |
| Parent / baseline | Nová implementace plánu 06; stejný maker, QI gate a hysteresis; queue policy blind. Při registraci chyběly výsledky 03/01; 01 je nyní ověřený, měřený maker 03 stále čeká. |
| Kód | [strategy.py](strategy.py); bez povýšení |

## 1. Hypotéza

Queue-conditioned toxicity cancellation zlepší PnL vůči queue-blind gate se stejnou hysteresis. Deep a Gemini jsou protichůdné alternativy.

Předem určené kritérium: nulová penalty a přesný ledger; kladná agregovaná ΔPnL a ΔPnL ve dvou předem oddělených pozdějších blocích; kladný net PnL proti no-trade při jednom lotu. Technické testy samy ekonomickou hypotézu nepotvrzují.

Protokol: žádné ekonomické měření/tuning před zmrazeným makerem 03 a validací 01. Převezmeme ověřené časové hranice 01 a zachováme prefix replay/warmup. Sample již byl agregátně prohlédnut; nejde o holdout. Nyní pouze deterministické syntetické mechanické testy. Rozpočet: persistence keep vs requote (h=0 vs 1 tick); toxicity blind/Deep/Gemini s týmž QI a add/off hysteresis. Žádný fitted model. QI je neověřený signál; prahy 0.2/0.4/0.6/0.8 a normalizovaná front fraction 0.2 jsou předem zvolená testovací nastavení, nikoli naučené parametry.

## 2. Co funguje a jak

Technicky ověřeno níže, ekonomicky neověřeno: viditelná FIFO fronta, entry až první public pozorování po acceptance, unknown mimo cutoff, rezervace pending akcí, keep/requote a alternativní toxicity flags. Risk má přednost. Modify technický kontrakt, bez samostatného ekonomického tvrzení.

Zdroje: olexa-plan/06; CORE_KNOWLEDGE.md §5–6; simulator/simulator.py insert/visible_views/_activate_modify; deep report Queue awareness a matice G; Gemini §3.4 a reconcile. Necommitnuté zdroje budou identifikovány hashem.

## 3. Výsledky po spuštění

**Ekonomické měření: not run.** Implementace a syntetická validace jsou dokončeny; ekonomická část čeká na změřený, zmrazený maker 03. Private repo/antoninkriz Read neověřeno. Žádný push ani submission.


### Implementace a přesná interpretace

- [strategy.py](strategy.py) je samostatný soubor s jedinou `BaseStrategy` subclass a bez povinných argumentů. Risk H=90, quantity=1, LIMIT only; žádné IOC ani sizing/inventory alpha. Pending send/cancel/modify drží rezervaci. Inventory a cash mění pouze privátní per-match fills.
- `queue_positions` prochází dodané FIFO pořadí po cenách; rozlišuje market ahead, market behind a total ahead včetně jiných vlastních orders. Runtime strategie má nejvýše dvě aktivní/pending orders a pouze konstantní čítače.
- `entry_queue` vzniká až při prvním relevantním public pozorování po skutečném ACCEPTED. `entry_observed_us - accepted_us` je explicitní zpoždění. Fill před prvním pozorováním má queue unknown. Mimo cutoff je `queue=None`, rezervace zůstává; žádná rekonstrukce neviditelné fronty.
- `persistence=True`, `price_hysteresis=1.0`: keep dokud `abs(target-rest_price) <= 1.5`; comparator `persistence=False` ruší při každé změně celočíselného targetu. Signal, size a risk se mezi variantami nemění. Crossing, chybějící market strana, toxicity a risk mají přednost.
- `signal_enabled`: false pro persistence experiment, true pro toxicity experiment. Signál je NEOVĚŘENÉ QI z market-only L1 po veřejném cutoffu; adverse = −QI pro buy, +QI pro sell. Nejde o nezávislou nedotčenou knihu. Žádný fit, signal model ani predikční claim.
- Gate hysteresis je oddělená od cenové: nový quote smí vstoupit při adverse <=0.2; blind ruší při >0.6. Při `gate_hysteresis=False` je blind off také 0.2. Deep má ve front >0.8; Gemini ve front >0.4. Back/unknown používá blind >0.6. Front znamená market ahead / (market ahead + market behind) <=0.2; nulový market depth na viditelné ceně je front. Jde o předem zvolené dimensionless testovací prahy, nikoli tržní pravidla nebo train kalibraci. Ekonomické prahy se nesmějí dodatečně vybírat podle validation.
- `use_modify=True`: same-rest-price zmenšení přes modify; false zachovává cancel/re-add alternativu. Desired=0 vždy cancel. Původní residual se rezervuje do potvrzení; rejected modify zachová ledger. Samostatný ekonomický experiment fifo-downsize nebyl registrován ani tvrzen.
- `on_warmup` pouze pozoruje; připraveno pro ověřený [harness 01](../r0-20261107-114016z-validation-harness/README.md). Full prefix a EOF drain mají stejný kontrakt. Hook samotný zde neměří validation okna.

### Diagnostika a její meze

[diagnostics.py](diagnostics.py) je lokální observer, není importován strategií. Ukládá quoted order time (součet accepted-live dob, včetně pending cancel), PnL na quoted order second, čítače request/confirmation/failure, waiting time od acceptance do matchu, market/total ahead z nejbližšího PŘEDCHOZÍHO public pozorování a jeho stáří, entry observation delay, missing queue a quantity-weighted markout podle queue bucketů. Maker/taker quantity čte z úplného lokálního trade logu včetně EOF. Každý quote má i unfilled/right-censored řádek a time-at-risk buckety; z pouhých fillů se neodhaduje fill probability.

Forward midpoint markout je první validní market-mid public pozorování v/po 10ms horizontu, se skutečným timestampem; není to sweep PnL ani přesný 10ms label. Není-li pozorování do EOF, zůstává None. Public queue je last-observed, nikdy přesný stav uvnitř sweepu. Cenzorování a stáří jsou součást evidence. Observer drží lokálně celou malou historii; není určen jako bounded submission komponenta.

### Technická evidence

**11/11 kontraktových testů prošlo**: [výstup](runs/contracts-01/stderr.txt), [příkaz](runs/contracts-01/command.txt), [provenance](runs/contracts-01/provenance.md). Přesné testované zdroje i testy jsou ve stejném run adresáři.

Engine tape s market orders 3 a 5 lotů před user orderem a 7 za ním dává ahead 8 → 5 po cancelu → 3 po partial fillu → 0 po dalším sweepu. Modify user 4→2 zachová místo před sedmi loty; následný třílotový sweep vyplní naše 2 loty. Acceptance 7000µs, první public 8000µs (delay 1000µs). Bid 130 schová quote 100: unknown a residual 2, žádné uvolnění rezervace. Ruční ledger je inventory=2, cash=−200, penalty=0. Testy ověřují také více vlastních orders, rejected send/modify/cancel, fill/cancel race, nulovou velikost, risk precedence, cenzorování a markout missing/observed.

[run_smoke.py](run_smoke.py) spouští přesný snapshot oficiálním CLI a následný instrumentovaný replay vyžaduje shodu VŠECH result fields a strategie/engine ledgeru. První série vznikla před přidáním warmup hooku, druhá ověřuje finální zdroj; obě zůstávají zachované. Fixtures jsou malé autorské syntetické tapes, ne soutěžní data. Žádné reserved final nebylo otevřeno.

| Run / role | PnL / Δbaseline | Penalty | Fills / volume | Inventory / abs q95 | Maker / taker qty | Quoted order µs | CLI wall seconds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [smoke-01-blind](runs/smoke-01-blind/result.json) | 0.0 / 0 | 0.0 | 0 / 0 | 0 / 0 | 0 / 0 | 44000 | 0.190235 |
| [smoke-01-deep](runs/smoke-01-deep/result.json) | 0.0 / 0 | 0.0 | 0 / 0 | 0 / 0 | 0 / 0 | 44000 | 0.181811 |
| [smoke-01-gemini](runs/smoke-01-gemini/result.json) | 0.0 / 0 | 0.0 | 0 / 0 | 0 / 0 | 0 / 0 | 44000 | 0.189635 |
| [smoke-02-blind](runs/smoke-02-blind/result.json) | 0.0 / 0 | 0.0 | 0 / 0 | 0 / 0 | 0 / 0 | 44000 | 0.242414 |
| [smoke-02-deep](runs/smoke-02-deep/result.json) | 0.0 / 0 | 0.0 | 0 / 0 | 0 / 0 | 0 / 0 | 44000 | 0.205612 |
| [smoke-02-gemini](runs/smoke-02-gemini/result.json) | 0.0 / 0 | 0.0 | 0 / 0 | 0 / 0 | 0 / 0 | 44000 | 0.180664 |

Každý řádek má originální CLI result.json/metadata.json/pnl.csv, skutečně spuštěný strategy.py, command.txt, stdout/stderr/status, provenance.md s hashmi a explicitními settings a diagnostics.json. PnL/quoted time je zde 0. Syntetická delta 0 nesplňuje ekonomické kritérium; rozdílný počet cancelů/fillů neprokazuje přínos. Toxicity smoke má málo interakcí; odlišnost rozhodovacích prahů pro front/back/unknown na obou stranách ověřují cílené kontraktové testy, nikoli tento PnL.

### Reprodukce

Z main s lokálním Python 3.13 prostředím:

```bash
cd /home/metju/qminers-templated
exp=experiments/r0-20261107-114421z-queue-conditioned-cancel
PYTHONPATH=. .venv/bin/python "$exp/test_strategy.py"
# Nové run ID; již existující se odmítá přepsat:
PYTHONPATH=. .venv/bin/python "$exp/run_smoke.py" smoke-retest-01
```

Přesné původní CLI příkazy jsou v `runs/*/command.txt`; absolutní původní worktree cesty jsou zachované a worktree zůstává dostupný. Pro přenos na jiný stroj změň pouze lokální root cesty a založ nový run. Parametry a matched baseline jsou v každém provenance.md a zdrojovém snapshotu.

### Provenance zdrojových reportů

Originální necommitnuté reporty byly pouze čteny v `/home/metju/qminers-templated/docs/`; nebyly převzaty ani změněny:

- deep-research-report.md SHA-256 `05c4984c6deb57c271a8c48296678b2063cb7a6533d9fd33962ef9ad28e13ca5`, Queue awareness / matice G.
- gemini-strat.md SHA-256 `d60ec3080c10aed3658eec71225187c93a65f90eaa7a853183ff70edb705db56`, §3.4 / `_reconcile_passive_side`.
- olexa-plan/06-fifo-a-fronta.md SHA-256 `2facb0613562399ae52ae11bee3cc2209d20014ad4a9d9a6905b0b154d59ba0c` (ignorovaný pracovní plán).

Engine behavior/source references: simulator/simulator.py `OrderBook.insert`, `visible_views` (strict `<20`), `_activate_order`, `_activate_modify`, `_execute_taker`; simulator/main.py CLI constants. Pozorování jsou v souladu s core §5–6, nebyl nalezen nový rozpor ani důvod měnit autoritativní core.

### Rozhodnutí a navazující práce

**blocked / pending pro ekonomickou hypotézu**, technická implementace dokončena. Žádný promotion do strategies/. Chybí změřený a zmrazený [baseline 03](../r0-20261107-114338z-one-lot-passive/README.md); toxicity navíc potřebuje zamrazený ověřený signál nebo explicitně přijmout zdejší neověřené QI. [QI 04](../r0-20261107-114338z-qi-withdrawal/README.md) při poslední kontrole měření neobsahuje. 01 mezitím dokončen a jeho přípustné prefix/warmup/EOF rozhraní zohledněno. Před měřením převzít plán 03 se stejnými 40/60/80% hranicemi, rezervovat final, připnout parent hash a přeměřit own-off baseline při totožném risk/size; zde nejsou žádné ekonomické validation výsledky. Všechny použitelné alternativy zůstávají za flagy. Neprováděl se push, submission ani změna final výběru; privacy/Read access zůstává neověřeno.

### Průběžné pokusy

| Pokus | Skutečný výsledek |
| --- | --- |
| Registrace 8eb6d5e před kódem | obě samostatné hypotézy, kritérium a varianty zapsány |
| Implementace a první smoke | cílené testy prošly, všechny CLI/API parity a ledger prošly; syntetická PnL delta 0 |
| Přidání warmup po dokončení 01 | zachována série smoke-01, nová série smoke-02 pro finální zdroj; stejné výsledky |
| contracts-01 | finální snapshoty, testy včetně warmup a skutečný výstup uložen; žádné ekonomické tvrzení |

Finální strategy SHA-256: `bbc777a1d52b0f0caf278a25a241c2d52501c502760b79624c7f47fb956d3bea` (byte-identická s `runs/smoke-02-blind/strategy.py`).

## Round 1 retest 2026-11-07

Aktuálne merania, kontroly a obmedzenia: [prevzatie plánov 01–12](../r1-20261107-133000z-plans-evaluation/README.md), [úplná train tabuľka](../r1-20261107-133000z-plans-evaluation/results.md). Pôvodná evidencia vyššie zostáva historická; žiadna nová promotion tohto artefaktu.
