# finalization-prompt

Toto je odovzdávací prompt pre kolegu alebo jeho coding agenta. Prevezmi existujúce implementácie plánov **01–08** a dokonči **09, 10, 11 a 12** podľa zadania nižšie. Prioritou sú funkčné, otestované implementácie pripravené na nové dáta, ktoré dodá používateľ. Ziskovosť na doterajšom sample nie je podmienkou implementácie. Ekonomické závery a promotion musia naďalej vychádzať zo skutočných meraní.

## Prevzatie práce

- Repository: `olexamatej/qminers-templated`, private.
- Odovzdávacia integračná vetva: **`experiments/finalization-handoff-20261107`**.
- Táto vetva obsahuje implementácie, reporty, testy a malé dôkazy 01–08 vrátane posledných výsledkov QI, OFI a trade flow. Zachováva pôvodnú históriu experimentov a merge commity.
- Lokálny `olexa-plan/` je ignorovaný a nie je potrebný: požadované zadanie 09–12 je celé v tomto súbore. Pôvodné research reporty sú priložené v `docs/` bez úprav.
- Rozpracovanú implementáciu 09–11 autor zastavil. Existujúce registrácie 09–11 **neznamenajú hotový kód**. Lokálne nedokončené vetvy/worktrees autora nie sú súčasťou tohto odovzdania a nie sú závislosťou.

```bash
git fetch origin
git switch --track origin/experiments/finalization-handoff-20261107
```

Ak už lokálnu vetvu máš, použi jej existujúci checkout a skontroluj stav; cudziu prácu neprepínaj ani neresetuj. Remote `main` nemusí obsahovať túto odovzdávaciu vetvu: nepredpokladaj, že `origin/main` má všetky reporty. Pre workflow skillu začleň odovzdanú históriu do svojho bezpečného **lokálneho `main` cez `--no-ff`**, potom registruj nové pokusy a zakladaj ich vetvy z registrovaného lokálneho `main`. Nepushuj `main` bez osobitného pokynu. Odovzdávacia vetva slúži na koordináciu a neskoršie začlenenie výsledkov, jednotlivé hypotézy majú vlastné vetvy/worktrees.

## Najprv načítaj pravidlá a existujúcu prácu

V tomto poradí prečítaj `CORE-KNOWLEDGE-AGENTIC.md`, `AGENTS.md`, `experiments/README.md`, celý `skills/market-experiment/SKILL.md` a len relevantné sekcie `CORE_KNOWLEDGE.md` (najmä §5–10 a §12). Potom súvisiace experimentálne reporty a pôvodné `docs/deep-research-report.md` a `docs/gemini-strat.md`. Organizátorské pravidlá, pozorovaný simulátor a výskumné hypotézy rozlišuj.

| Plán | Existujúce implementácie pod `experiments/` | Stav odovzdania |
| --- | --- | --- |
| 01 | `r0-20261107-114016z-validation-harness` | Prefix replay, izolované okná, manifesty, CLI a diagnostika; technické kontroly uložené |
| 02 | `r0-20261107-114016z-order-lifecycle` | Rezervácie, private fills, cancel/modify races; 16 testov, technický kontrakt |
| 03 | `r0-20261107-114338z-one-lot-passive`, `r0-20261107-114338z-passive-inventory-skew` | Jednolotový maker a soft25/50/75; všetky train/validation výsledky uložené |
| 04 | `r0-20261107-114338z-qi-withdrawal` | Funkčný QI gate, parameter generator a fresh-data runner; 7 testov; neskoršia validation sa po zmene priority nespustila |
| 05 | `r0-20261107-114338z-l1-ofi`, `r0-20261107-114338z-market-trade-flow` | Samostatné signály, train výber, validation, CLI/observer parity a `prepare_new_data.py` |
| 06 | `r0-20261107-114421z-queue-persistence`, `r0-20261107-114421z-queue-conditioned-cancel` | Persistence a alternatívne queue cancellation politiky, technické testy a syntetické dôkazy |
| 07 | `r0-20261107-115523z-inventory-participation`, `…-inventory-price-skew`, `…-size-robustness`, `…-risk-ioc-valve` | Vlastné implementácie, testy a syntetické evidence; ekonomika na nových dátach čaká |
| 08 | `r0-20261107-115622z-cost-gated-ioc` | Cost-gated taker, 12 testov, timing/cost diagnostika a zdokumentovaný train falsifikačný výsledok |

Skratky `…` v tabuľke znamenajú rovnaký prefix `r0-20261107-115523z-`; používaj skutočné cesty z indexu. Hotové moduly neprepisuj a nezačínaj 01–08 znovu. Môžeš ich použiť ako parent snapshot alebo napísať novú implementáciu; reuse nie je povinný. Zmenený execution engine potrebuje vlastný alpha-off comparator. Niektoré staršie reporty 06/07 stále spomínajú čakanie na 03; baseline 03 už existuje, starý text však nie je dôkaz dodatočne vykonaného merania.

Referenčný standalone soft25 maker je `experiments/r0-20261107-114338z-passive-inventory-skew/strategy.py`, SHA-256 `b61ef37ac768bb4a4e4cd2c51446f488b6faa7782c64a927ce891ecb8faec7`.

Historická sample evidencia: maker validation PnL 1182/1308, soft25 1277/1308; QI train 1515 oproti 2619; OFI validation delta −569/−585; trade-flow delta −610/−493. Ide o vývojové dáta nejasného pôvodu. Tieto výsledky nevydávaj za ziskovosť na nových či private dátach a nelaď ďalej na už prehliadnutých oknách. Príslušné kontroly a všetky prehry sú v reportoch.

## Spoločný kontrakt implementácie a výskumu

1. Každá odlišná hypotéza má ID `r<round>-<UTC>-<method>`, report/index registráciu na lokálnom `main` pred meraním a vlastnú vetvu `experiments/<id>` s worktree. Playground používa `r0`. Existujúce plánované registrácie `r0-20261107-121533z-*` najprv skontroluj: na čistom prevzatí môžeš doplniť ich presný protokol pred prvým behom; ak je pokus rozpracovaný inde alebo sa hypotéza zmení, vytvor nové ID s parent väzbou. Históriu neprepisuj.
2. Nové pomocné moduly sú dovolené v lokálnom výskume. Finálny runtime je jeden `.py` do 1 MiB s jedinou no-argument `BaseStrategy` subclass a `super().__init__()`. Python 3.13, 1 CPU, 2 GB, 15 minút, bez siete, súborových/modelových checkpointov a zakázanej introspekcie. Povolené simulator imports sú verejné modely a `BaseStrategy`; lokálny import neoveruje serverový sandbox.
3. Všetky send/cancel/modify majú 5 ms. Inventory/cash menia iba privátne match eventy a `filled_quantity` nie je kumulatívna. Pending send rezervuj okamžite; pending cancel/modify drž do potvrdenia. Každý send aktualizuje kapacitu pred ďalším rozhodnutím. Opačné strany nenetuj. New-order room a povolený residual existujúcej objednávky sú odlišné výpočty.
4. Pásmo ±100 je vrátane hraníc bez penalty; mimo neho 10 000/s. ±1000 je rejection bound, nie risk target. Použi explicitný konzervatívny operačný cap a eviduj ho; direct `SimulationConfig` musí obsahovať 5 ms/20 ticks/100/1000/10 000, nie iba defaults.
5. Snapshot obsahuje individuálne FIFO orders vo vzdialenosti `<20` tickov. Market depth sčítaj po cenách; odstránenie vlastných orders neobnoví skrytú knihu. Neviditeľný order/fronta znamená unknown, nie canceled alebo ahead=0. Market–market flow filtruje oboch owners; ask maker znamená agresívny buy.
6. **Správny OFI:** bid-up `+B`, bid-same `B-B0`, bid-down `-B0`; ask-up `+A0`, ask-same `A0-A`, ask-down `-A`. Deep report mal ask-up/down opačne; rozpor a oprava sú zaznamenané v core. Použi skutočné dt vrátane nuly, nie falošný 1 ms krok. Weighted midpoint nie je plný Stoikov microprice.
7. Pred tuningom manifest dát: pôvod/kolo, hash archívu aj CSV, units, rozsah a predošlý prístup. Nové používateľove dáta neposkytujú automaticky nový pristine holdout, ak ich niekto už použil na výber. Zaregistruj časové train/validation/final a trial budget, purge labels podľa 5 ms+h, fit všetkého iba na train. Knihu rekonštruuj prefixom; warmup, aktiváciu a scoring rozlišuj. Zachovaj poradie aj rovnaké timestampy.
8. PnL je cash + executable sweep − penalty, nie midpoint. LIMIT pasívny pri rozhodnutí môže byť po latencii taker. Koniec tape nepoznáš; žiadny sample EOF flatten. Štandardný EOF drain zahrň a pomenuj pri izolovaných oknách.
9. Každý run má nemenný meraný `strategy.py`, hashe, command/provenance, source/engine commit alebo presný diff, parametre/config, baseline ID, stdout/stderr/status/runtime a pôvodné úspešné `result.json`/`metadata.json`. Zachovaj chyby, trialy aj vhodné kompaktné diagnostiky; veľké dáta/logy ignoruj. `fills` nie je match count a `pnl_se` nie je test významnosti.
10. Reportuj hypotézu → mechanizmus → skutočné výsledky. Technické PASS a ekonomické NOT RUN oddeľ. Nové dáta ešte používateľ dodá: dokonči kód, meaningful testy, export/inference parity a malé CLI integration smoke teraz; chýbajúce dáta nie sú dôvod nechať implementáciu prázdnu. Na výkonnosť čakaj bez vymýšľania výsledkov alebo promotion.
11. Commituj aspoň každých 30 minút aktívnej práce, Conventional Commits, zachovaj identity a cudziu prácu. Žiadny squash/rebase/force-push. Ukončené pokusy vracaj cez `--no-ff` podľa skillu; zlyhania zostanú v archíve. Promotion iba po dôkaze; funkčné prototypy môžu zostať v `experiments/`.

## 09 — Naučený L1 model a samostatný MLOFI variant

Implementuj kompletný kauzálny exporter → train-only fit → export literálov → standalone inference → lokálny comparison runner. Prvý experiment použije L1 QI, správny OFI a market–market signed flow, druhý oddelene pridá maximálne top3 alebo top5 viditeľných levelov. Definuj occupied-price rank verzus tick offset, cenové posuny, missing mask a reset pri cutoff; nikdy nevyhodnoť odchod za cutoff ako externý cancel.

Prvý cieľ zvoľ napr. `mid(t+5ms+50ms)-mid(t+5ms)`; presne urč last-observation lookup, staleness a censoring. Executable-price label je alternatívna hypotéza, nie tichá zmena cieľa. Žiadny random split ani labels cez hranice. Začni ridge s fixným zdokumentovaným alpha, prípadne malým predregistrovaným gridom; porovnaj zero predictor a rule/single-feature baseline. Plný nonlinear model nie je súčasť tohto zadania.

Scaler, koeficienty a intercept vlož do jedného súboru ako číselné literály. Runtime nemá čítať pickle/súbor ani robiť ťažké `.predict()` pri každom evente. Numericky otestuj rovnosť offline modelu a skalárnej inferencie. Udrž fixný execution/risk comparator, aby sa účinok učenia dal oddeliť od prepisu engine. PnL sa bude hodnotiť až skutočným matched replayom, nie samotným R²/AUC. Výstup musí mať generický CLI na prípravu manifestu, fit a export pre ľubovoľné nové CSV.

## 10 — QAS-MM: cenový inventory skew a oddelený alpha overlay

Najprv implementuj alpha-off price-skew maker s hysteresis a korektným ledgerom, samostatne potom QI alebo ďalší jasne definovaný alpha price overlay. Oddelené hypotézy/vetvy/controls. Východiskové hodnoty môžu byť qty1, H90, soft25, piecewise sklony 0.025/0.120, hysteresis 0.30 ticks a QI posun `0.65*spread*QI/2` clip ±2.5 ticks; označ ich ako provizórne, nie optimum. Koeficienty majú prepínače; nepreber celú Gemini kombináciu naraz.

Implementuj kladné integer targety, passive clamp pri rozhodnutí, keep v pásme, cancel/re-entry na zmenu ceny a FIFO-preserving reduction cez potvrdené modify. Otestuj kapacitu už existujúceho orderu, partial fill počas cancel/modify, pending sloty, empty recovery a dt0. Žiadna znalosť konca. Unknown queue nikdy neznamená nulovú queue.

Volatility widening, queue toxicity, risk IOC a speculative IOC sú samostatné explicitné flagy a spočiatku off. Overené časti 06–08 môžeš neskôr pridať ako registrované príspevky s abláciou; IOC musí zdieľať aktuálny ledger a precedence s pasívnymi sends. Výstup sú samostatné spustiteľné inventory-only a alpha varianty, kontroly, parameter interface, testy a paired synthetic CLI smoke. Kompletný nový risk/execution modul je dovolený, musí preukázať kontrakt 02.

## 11 — Audit a opravená GLFT/OFI alternatíva

Vychádzaj zo `strategies/glft_ofi.py`, `tests/test_glft_ofi.py` a reportu `r0-20261107-120000z-glft-event-ofi`. Over aktuálny source hash/commit a merania; názov stratégie ani existujúce testy nepreukazujú celý GLFT ODE model alebo profit. Originál zachovaj, opravy implementuj vo vlastnom experimente.

Reprodukuj a oprav: agregáciu viacerých orders na best cene; dostupné failed-cancel/modify rejection cesty; serial rezervácie pri multi-level ladderi vrátane retiring orders; časové jednotky OFI/volatility; rozlíšenie ACCEPTED a reálneho resting exposure; maker/taker/partial fill počítanie; neidentifikovaný fit a bounded distance bins/state. Nedokazuj chybu iba umelým nedosiahnuteľným callbackom. Pomocné classes/dataclasses nie sú automaticky zakázané, ale finálny súbor musí splniť skutočné obmedzenia.

Samostatne priprav porovnanie opraveného kandidáta, vlastnej OFI-off/fixed-arrival kontroly a jednoduchého makera s matched cap/qty/časom. Pri odlišných ladder/queue pravidlách výsledok pripisuj celému kandidátovi. Nové intenzitné kalibrácie alebo plný ODE quoter nerob automaticky; najprv implementuj a over audit, fallback a generický runner. Prínos online fitu vyžaduje novú hypotézu a empirické queue/exposure dáta. Technické tests/smoke urob teraz, economic comparison na nových dátach označ do spustenia NOT RUN.

## 12 — Integrácia, validácia a odovzdanie finálneho artefaktu

Zostav shortlist z funkčných alternatív 01–11 s presnými source hashmi, stavom testov a skutočnými výsledkami. Zvoľ working candidate a jednoduchý fallback, nevynucuj spojenie všetkých features. Integration experiment má vlastný report, vetvu a baseline; samostatne kladné komponenty sa automaticky nesčítavajú.

Priprav jeden samostatný finálny `.py` a fallback, konfigurácie, data manifest/split tooling a reprodukovateľné príkazy na nové používateľove dáta. Než dáta prídu, over kompiláciu/loader, numerickú inferenciu, lifecycle/risk a malé actual-engine CLI prípady. Lokálne meracie activation gates odlíš od produkčného runtime warmupu; po úprave finálnych bytes znovu over hash a správanie.

Po dodaní dát zaregistruj príslušný dataset/round a validation protokol pred tuningom. Zmeraj candidate aj matched baseline: PnL/delta po časových blokoch, drawdown s intervalom, penalty/time outside100, maker/taker volume, inventory, terminal sweep/EOF, fill-quality a runtime/RAM. Final segment použi až na zmrazený shortlist. Jeden celý produkčný replay na presnom finálnom súbore musí overiť 15 min/2 GB/1 CPU v dostupnom prostredí; kým neprebehne, limit označ neoverený.

Výstupy: kód 09/10/11, technické reporty a dôkazy, integračný candidate/fallback a ich hashe, relevantné testy, presné new-data fit/export/run príkazy, aktualizovaný experimentálny index a stručné odovzdanie s meranými a nemeranými vecami. Na origin pushuj len výslovne dohodnuté experimentálne/odovzdávacie vetvy. **Žiadny `submit_strategy.py`, upload, API evaluation, práca s tokenom ani zmena final selection bez osobitného pokynu.**

## Poznámky k prenositeľnosti

`data/`, `.venv/`, `logs/` a ignorované plány nie sú prenášané týmto handoffom. Presné lokálne absolútne cesty v historických `command.txt` zachovaj ako pôvodné dôkazy; pre kolegu priprav nové príkazy s jeho cestami. Bulk CSV získa používateľ, prostredie priprav cez `uv sync` podľa `pyproject.toml`/lockfile. Referencie na staré `/tmp/qminers-*` nie sú runtime dependencies. GitHub bol pri odovzdaní overený ako private; `antoninkriz` má Write vrátane čítania, oprávnenia sa nemenili.
