# Round 1: zamknuté časové splity

> **Archivováno 7. 11. 2026 při importu Round 2.** Soubor je nyní `data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz` (stejné bajty a hash); níže uváděná cesta `data/round1.csv.gz` znamená tento archiv. Pro nový výzkum používej [Round 2](ROUND2_SPLITS.cs.md).

Zamknuto 7. 11. 2026 před ekonomickou analýzou tohoto souboru v tomto workflow. Autoritativní je neměnný [dataset manifest](datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json).

| Část | Sekundy CSV `[od, do)` | Mikrosekundy `[od, do)` | Použití |
| --- | --- | --- | --- |
| train | `[0.008661, 7200)` | `[8661, 7200000000)` | Vývoj, fit a walk-forward uvnitř train |
| validation | `[7200, 9600)` | `[7200000000, 9600000000)` | Omezený výběr zmrazených kandidátů |
| test | `[9600, 11999.999026)` | `[9600000000, 11999999026)` | Rezerva pro jednoho předem vybraného kandidáta |

**Ověření:** nezávislý průchod přes `Time` s desetinnou aritmetikou přiřadil každý event právě jednou: train **2 646 627**, validation **882 283**, test **882 426**. Všechny bloky jsou neprázdné, čas neklesá a hranice pokrývají celou pásku bez mezer či překryvu. Hash gzipu i obnovené CSV cache souhlasí s manifestem. Při zamknutí neexistoval žádný Round 1 běh ani otevření final. Kontrola nevyhodnocovala ekonomický obsah rezervy.

`doctor --dataset <hash>` prošel v zamknutém prostředí Python 3.13.15. Pět cílených kontrol v `tests/test_experiments.py` prošlo na syntetických fixtures: jedna registrace přes různé gzip obaly, odmítnutí chybných hranic/prozkoumaného testu, obnova cache beze změny manifestu, zákaz běžného či opakovaného final běhu a jediný vítěz souběžného otevření. Na Round 1 nebyl spuštěn backtest.

**Původ a identita:** týmový import `68ec02f`, Matyasův soubor `~/Downloads/round1.csv`, označený jako public data 1. kola. Dashboard původ nebyl nezávisle ověřen. Gzip SHA-256 `7546b737c03c858705c29e65e6c880c1f12fbe63ab65a46b3b0ee057d41d6b6d`; rozbalené CSV SHA-256 `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`. Celkem 4 411 336 eventů, první čas 0.008661 s, poslední 11999.999025 s. Tento hash se liší od předchozí plně analyzované pásky; její splity a výsledky sem nepřenášet.

**Proč 120/40/40 minut:** máme téměř 200 minut. První dvě hodiny ponechávají prostor pro fit a dvě postupné kontroly uvnitř train: prvních 40 min → dalších 40 min; pak prvních 80 min → posledních 40 min train. Stejně dlouhá validation a test omezují rozdíl délky při závěrečném hodnocení. Plánované cílové horizonty 100 ms / 1 s / 5 s jsou proti 40 minutám krátké. Volba vznikla z časové délky a týmového plánu, bez sledování cen, režimů nebo PnL na rezervě; poměr 60/20/20 není univerzální doporučení.

Počet nezávislých obchodních cyklů zatím neznáme a počet eventů jej nenahrazuje. Ověří se na train. Pokud budou cykly vzácné, výsledek validation/test označíme za neprůkazný; rezervu podle výsledků neposuneme ani ji nepřejmenujeme na nový nezávislý test. Statistická reprezentativnost různých tržních režimů tímto rozdělením není prokázaná.

**Dosavadní přístup:** import deklaruje pouze schéma, počet řádků a byte integrity. Při zamykání jsme četli hlavičku, Time, monotonicitu, přiřazení časů do bloků a hashe; žádné ceny, LOB, příznaky ani výsledky strategií. `initial_exposure: uninspected` znamená ekonomicky neprozkoumané podle dostupných záznamů. Není to audit všech členů týmu nebo všech kopií a jiný hash neprokazuje nepřekrývání se staršími tržními daty. Případné dřívější prohlížení/vyhodnocení rezervy či známý překryv musí tým oznámit před final; pak o ní nelze tvrdit, že je unseen. Původní manifest nepřepisovat.

**Hlášená expozice (7. 11. 2026, 13:00 UTC):** experiment [r1-20261107-123500z-mm-capacity](r1-20261107-123500z-mm-capacity/README.md) vznikl před tím, než se tento zámek dostal do jeho checkoutu. Používal lokální registraci téhož hashe s hranicemi 6000/9000 s. Na `[0, 6000 s)` (train) proběhlo asi 100 konfigurací market_maker a statistiky knihy. Na `[6000, 9000 s)` bylo vyhodnoceno 6 konfigurací market_maker a 2 runner běhy, tedy **`[7200, 9000 s)` validation, 75 % bloku**. Test `[9600 s, konec)` nebyl čten ani backtestován. Manifest se nemění.

**Pravidla práce:**

- Běžný výzkum, grafy a hledání příznaků pouze na train. Žádná celosouborová analýza Round 1 ani plný `exchange-simulator` při uzavřeném testu.
- Nejvýše 12 unikátních konfigurací celkem na validation podle [týmového plánu](../research/next_round_campaign_20261107/PLAN.cs.md); jde o týmovou politiku, ne automatickou kvótu CLI. Před validation stanovit baseline, číselný risk budget a pravidlo výběru.
- Scaler, feature selection a model fit pouze na train; vyřadit každý příklad, jehož label dosáhne dalšího bloku. Pro 5s label jsou u train hranice příklady od 7195 s nevhodné, protože potřebují výsledek v čase ≥7200 s. Horizonty lze měnit v kandidátovi, pevné hranice zůstávají.
- Na každém bloku nový účet a stav strategie. Market kniha/FIFO se rekonstruuje ze starší historie bez callbacků strategie. Zachovává se EOF doběh vlastních příkazů a terminální ocenění; skutečný konec je v outcome. Resetované bloky nesčítat jako jeden souvislý trading běh.
- Po validation zmrazit jednoho kandidáta. Test otevřít pouze `experiment.py final --from <validation-run-id>`, jedním určeným členem týmu ze synchronizované historie. Další kandidát ani baseline na tento test nepatří. Technický retry jen se stejným balíkem podle pravidel runneru. Změna po výsledku testu vyžaduje nová neprozkoumaná data.
- Lokální public split není private soutěžní skóre a nepovoluje soutěžní upload.

V nové cloně/worktree:

```bash
uv sync --frozen
.venv/bin/python experiment.py cache \
  --dataset 362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940 \
  --file data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz
.venv/bin/python experiment.py doctor \
  --dataset 362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940
```

Registrace je již hotová; `dataset` znovu nevolej. Zamknutí platí v registry/Git workflow, nikoli jako souborový zákaz čtení. Samostatné clony musí převzít tento manifest a sdílet záznam final otevření.

**Ověřená oprava expozice při auditu (7. 11. 2026):** původní [předregistrace certified-pnl](r1-20261107-125829z-certified-pnl/archive/20261107-before-alignment.md) odkazovala na full-tape analýzy v `c7aeb3f`. Audit nyní ověřil bezpečná provenance pole historických receipts: SHA-256 CSV je přesně Round 1 `362e8208…`, poslední zpracovaný market event `11999999025` µs odpovídá konci celého manifestu a exit code je 0. Zachycený zdroj přehrává baseline i hindsight politiku bez start/end hranic a čte budoucí quote historii. **Dřívější ekonomický přístup k celé rezervě je doložen; tento úsek nelze označovat za unseen holdout.** Nejde o nový testový běh ani posouzení jeho ekonomických výsledků. Neměnný manifest a hranice zůstávají zachovány jako původní registrace; deklarace `uninspected` nepopisuje současně známý stav. Nový nezávislý test vyžaduje nová neprozkoumaná data. Podrobnosti a přesné Git/blob odkazy: [exposure audit](../research/experiment_alignment_20261107/exposure-audit.json), [společný audit](../research/experiment_alignment_20261107/REPORT.cs.md).

## Doplnenie prístupov 7.11.2026 ~13:42 UTC

[Prevzatie plánov01–12](r1-20261107-133000z-plans-evaluation/README.md) zdokumentovalo staršie celosúborové a testové prístupy (queue-mm, oracle/hindsight/certified-pnl), auditovalo ďalšie validačné behy a zachovalo pôvodné intervaly aj manifest. Pri používateľom požadovanom fullteste sa prvýkrát vytvoril formálny runner opening pre presný už skôr vybraný C001: [opening](final/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940/opening.json), [result](runs/20261107T134208326360Z-143ed56ad966/outcome.json). Následný celý replay toho istého súboru je lokálny produkčný/resource test. Rezerva nie je tímovo unseen a nesmie sa použiť na výber ďalšej stratégie. Žiadny iný kandidát sa cez tento opening nevyhodnocoval.

**Hlášená expozice (7. 11. 2026, 14:28 UTC):** na výslovný požadavek uživatele (LufyCZ) proběhl mimo runner celosouborový backtest Round 1 (train + validation + **test**) pro `strategies/hybrid_market_maker.py` (HB1, zmrazený a validovaný předem) a znovu pro queue_mm a C001. Pro HB1 tedy test **není neviděný**. Výsledky a příkazy jsou v [hybrid-mm](r1-20261107-135000z-hybrid-mm/README.md#full-round-1-tape-user-requested-1428-utc-exposes-test-for-hb1). Po běhu se nic neměnilo. Manifest se nemění.

**Hlášená expozice (7. 11. 2026, 15:40–16:20 UTC):** v kampani `r1-20261107-144000z-push-1m` a v auditu `r1-20261107-154000z-pnl-validation-audit` (oba mimo main) proběhly mimo runner celosouborové backtesty Round 1 (train + validation + **test**) pro HB2-fairk, kandidáta G / HB4-take (`789af557…`) a další zmrazené kandidáty kampaně (B, C a další). Kampaň navíc v reportu uvádí výsledky celé pásky průběžně. Pro tyto kandidáty test **není neviděný**. Výsledky G jsou v [take-replace](r1-20261107-151500z-take-replace/README.md#3-výsledky). Manifest se nemění.
