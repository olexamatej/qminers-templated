# r0-20261107-114016z-order-lifecycle — Lifecycle a konzervativní rezervace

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
| ID / kolo / autor | r0-20261107-114016z-order-lifecycle / playground / Codex |
| Vetva | `experiments/r0-20261107-114016z-order-lifecycle` |

| Vytvořeno | 2026-11-07 11:40:16 UTC |
| Parent | Nová implementace; starter trend_follower.py na 02a8a82 je pouze příklad známé lifecycle chyby |
| Baseline | Přesné očekávané stavy ledgeru a skutečný ExchangeSimulator; ekonomický baseline není součást technického kontraktu |
| Kód | [strategy.py](strategy.py); bez povýšení do strategies/ |

## 1. Hypotéza

Okamžité rezervace sendů a účtování pouze jednotlivých privátních matchů udrží obě worst-case expozice v H=90 a zabrání blokování po IOC residual, partial fill a failed modify/cancel.

Úspěch: všechny povinné dosažitelné scénáře plánu 02 projdou s přesným inventory/cash, zachovanou rezervací až do potvrzení a bez deadlocku. Žádný predikční model ani ekonomické tvrzení. Data jsou malé předem sestavené syntetické tapes, bez train/holdout nebo tuningu; jeden kontrakt, bez sweepu. Testy porovnají ledger s engine po každém callbacku a explicitní očekávání. Pro ekonomické měření nejsou tyto tapes vhodné.

## 2. Mechanismus

Ověřeno syntetickými scénáři skutečného engine: bounded mapa aktivních ID, accepted a pending action na objednávku, privátní fill accounting, oddělená kapacita pro nový send a pro existující order. Cancel/modify se posílá pouze accepted LIMITům bez čekající akce. Public absence pouze nastaví queue unknown.

Zdroje: CORE_KNOWLEDGE.md §5–7/12; simulator/models.py, strategy.py a simulator.py activation/matching; deep report „Private-event reconciliation“ a „Inventory, pending exposure, and size“; Gemini §4.2 helpery. Zdrojové reporty jsou cizí necommitnuté vstupy; jejich hashe budou v provenance.

## 3. Výsledky po spuštění

Technický kontrakt přijat: **16/16 testů**, 15 scénářů skutečného engine a jedna statická kontrola tvaru submission souboru. Ledger odpovídá inventory/cash engine po každém public/private callbacku, rezervace splňují oddělené worst-case limity a všechny scénáře mají nulovou penalty. Výjimkou risk parametru je záměrný rejection-only probe H=1100, quantity=1001, který se nikdy nevyplní: při H=90 není odmítnutí nového sendu limitem engine 1000 dosažitelné. Nastavení engine zůstává 5 ms / 20 ticků / 100 / 1000 / 10 000 za sekundu.

**Ekonomické měření: not run.** Rozhodnutí `archive` zachovává technický příklad v experiments/, bez povýšení do strategies/. Přijetí správnosti není důkaz profitability.

| Run | Skutečný výsledek | Důkazy |
| --- | --- | --- |
| contract-01 | 9/14 pass, exit 1; harness automaticky rušil accepted objednávky při prázdné market knize, což kolidovalo s ručně řízeným scénářem | [stderr](runs/contract-01/stderr.txt), [stavy úspěšně dokončených replayů](runs/contract-01/traces.json) |
| contract-02 | 14/14 pass, exit 0; scripted scénáře volají observe_queue, automatická politika má vlastní integrační test | [stderr](runs/contract-02/stderr.txt), [průběhy](runs/contract-02/traces.json) |
| contract-03 | 16/16 pass, exit 0; doplněné sell accounting a activation přesně ve stejném čase jako market row | [stderr](runs/contract-03/stderr.txt), [průběhy](runs/contract-03/traces.json), [provenance](runs/contract-03/provenance.md) |
| smoke-baseline-01 | No-trade starter: PnL 0, penalty 0, fills/volume 0, final I=0, abs q95=0; wall 0.270 s | [originální výsledek](runs/smoke-baseline-01/result.json), [metadata](runs/smoke-baseline-01/metadata.json) |
| smoke-candidate-01 | Pasivní politika: PnL 2, delta +2, penalty 0, fills/volume 2/2, final I=0, abs q95=1; wall 0.237 s | [originální výsledek](runs/smoke-candidate-01/result.json), [metadata](runs/smoke-candidate-01/metadata.json) |

CLI smoke candidate a baseline mají identickou syntetickou tape a nastavení. PnL +2 je vlastnost ručně sestaveného integračního příkladu, nikoli měření edge. `fills` jsou distinct order IDs. Runtime suite contract-03 včetně startu interpreteru: 0.397 s.

### Pokrytí a pozorování

- Pending send → ACCEPTED → dva stejné partial matches (čas/cena/quantity) → final fill: inventory 0→1→2→4, cash 0→−100→−200→−400, buy reservation 4→3→2→0. Public trades se nepřičítají.
- Nevyplněný/částečný IOC uvolní kladný canceled residual a dovolí další send. EOF vykoná fill/cancel v 11 ms po posledním public callbacku v 6 ms.
- Failed new send uvolní rezervaci; invalid modify po partial fill ji zachová. Partial fill z 10 na 5 během modify target=8 vede k REJECTED v 11 ms; následný cancel funguje.
- Confirmed modify 10→4 zachová FIFO před pozdější market objednávkou. Před potvrzením zůstává rezervace 10.
- Sweep vyplní 80 lotů během cancel latence; pozdní rejected cancel nevzkřísí order. Full fill během modify odstraní záznam; následné engine modify_failed bez private eventu nic neblokuje.
- Buy order na cutoff vzdálenosti 20 ticků má queue unknown, rezervace zůstane 80; návrat obnoví queue=0. Absence se nepoužívá k uvolnění rizika.
- Více sendů v jednom callbacku postupně spotřebuje room; opačné strany se neodečítají. I=0, buy residual=80: nový room=10, max total existing=90, keep 80 nevyvolá downsizing.
- Pending IOC sdílí kapacitu s pasivními sends; sell fills mají správné znaménko cash/inventory. Mapa má nejvýše 16 aktivních záznamů a terminal entries se odstraňují.
- Private fill v 5 ms před public v 6 ms i před public po desetisekundové mezeře; activation ve stejném čase jako row proběhne před market cancel.

### Reprodukce a použití

Z kořene repo, Python 3.13 s dependencies z uv.lock:

```bash
PYTHONPATH=. .venv/bin/python experiments/r0-20261107-114016z-order-lifecycle/test_lifecycle.py
# Nové immutable důkazy (použij nové run ID):
.venv/bin/python experiments/r0-20261107-114016z-order-lifecycle/run_evidence.py contract-retest-01
```

Přesné skutečně spuštěné příkazy včetně absolutních cest jsou v `runs/*/command.txt`; prostředí a hashe v `provenance.md`/`provenance.json`. Tapes pro direct API jsou verbatim v traces.json, CLI tapes v tape.csv. Snapshot kódu a testů se spouští přímo z run adresáře. `run_smoke.py` zakládá oba smoke runy s pevnými ID a úmyslně odmítne jejich přepsání; pro opakování použij příkazy z command.txt s novým log adresářem.

[Samostatný příklad](strategy.py) má přesně jednu BaseStrategy subclass, default passive=True, IOC=False, quantity=1, H=90, max active=16. IOC technickou politiku lze zapnout parametrem `ioc_enabled`; nejde o alpha ani validovaný risk ventil. Pro vlastní exekuci použij `send_reserved`, `cancel_live`, `reduce_live`; nepoužívej zděděné raw send/cancel/modify mimo ledger. `capacity_for_new(side)` a `max_total_remaining_for_existing(id)` mají odlišný význam.

Po dobu pending modify se další akce na stejném ID neposílá. Klesne-li residual pod target, čeká se na potvrzení/rejection; po rejection lze zrušit nebo požádat o menší reduction. Žádné timeoutové uvolnění kapacity ani snapshotové mazání. Engine doručuje jeden private event na match, bez sequence ID; identické hodnoty nejsou dedup klíč. Při skutečně duplicitním externím transportu tento kontrakt negarantuje idempotenci.

### Zdroje a omezení

Implementace je nová, ne kopie Gemini kódu. Pozorování odpovídají stávajícímu CORE_KNOWLEDGE.md; nevznikl nový rozpor ani změna organizer pravidel. Relevantní engine body: [activate order](../../simulator/simulator.py#L955), [cancel](../../simulator/simulator.py#L1018), [modify](../../simulator/simulator.py#L1082), [matching](../../simulator/simulator.py#L1134), [fill notification](../../simulator/simulator.py#L1204). Hashe použitých necommitnutých deep/Gemini reportů a engine jsou v contract provenance; původní reporty se nemění ani nepřebírají do commitu.

Statická kontrola je pouze lokální orientační kontrola základního tvaru/importů; serverový sandbox nebyl ověřen. Nebyl použit round dataset, holdout ani tuning. Private repository a antoninkriz Read access: neověřeno; žádný push ani submission.


Finální strategy SHA-256: `ee393f116bd64799b008e4062635c669de658998e0e5a0c1df58b82a0a86e912` (byte-identický se všemi candidate snapshoty).
