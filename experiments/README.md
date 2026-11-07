# Experimenty a výsledky

Tady najdeš, co jsme zkoušeli, co vyšlo a co zatím čeká na měření. Každý pokus má vlastní report s postupem, kódem a výsledky.

## Co zatím víme

- [InventoryMarketMaker](r1-20261107-123100z-inventory-mm-audit/README.md) vydělal na trénovací části Round 1 **245 851**, bez pokut. Všech šest časových bloků skončilo v plusu. Varianta s limitem pozice 20 vydělala 87 906, varianta s posunem kotací `skew0.02` vydělala 130 019. [Srovnání běhů](r1-20261107-123100z-inventory-mm-audit/compare-train.md).
- [Porovnání původního a současného market makera](r1-20261107-125907z-legacy-mm/README.md): původní strategie vydělala na Round 1 train **154 944**, současná **245 851** (+58,67 %). Obě bez pokut, se stejným limitem pozice ±100. Současná varianta drží větší pozici; nejde o nezávislé ověření.
- [MarketMakerStrategy s plným využitím limitu pozice](r1-20261107-123500z-mm-capacity/README.md) vydělal na trénovací části **178 899**, předchozí nastavení 122 225, bez pokut, všech šest bloků v plusu. Zůstává pod InventoryMarketMaker. Nejvíc pomohla větší velikost a druhá cenová úroveň. Stahování nebo zmenšování kotací podle poměru objemů zisk snižovalo, protože ztrácí místo ve frontě.
- [Predikce ceny ridge](r1-20261107-125300z-ridge-mid-signal/README.md) odhaduje změnu středu ceny za 1 s s R² **0,096** mimo data použitá k fitu (korelace 0,31; samotná nerovnováha knihy 0,24). Nejvíc nese znaménkový tok obchodů a nerovnováha na nejlepší ceně.
- [Market making s predikcí](r1-20261107-125300z-alpha-mm-combos/README.md): stažení ohrožené strany při |predikce| > 0,5 ticku vydělalo v posledních 40 min train **88 854** proti 85 608 u InventoryMarketMaker (+3,8 %). Kontrola se stejným časováním a náhodnou stranou 77 905, s opačnou stranou 67 629 – směr predikce tedy nese informaci. Posun kotací, druhá úroveň, agresivní výstup a jejich kombinace vydělaly méně.
- [Základní pasivní kotování T18](r1-20261107-121500z-t18/README.md) vydělalo na trénovacích datech 2 836. Největší propad byl 532, pokuty 0, limit pozice 20.
- [Strategie bez obchodů T17](r1-20261107-121500z-t17/README.md) skončila podle očekávání na nule. Ověřuje spouštění a účtování simulátoru.
- [Ověření na validation](r1-20261107-131000z-maker-validation-pair/README.md): InventoryMarketMaker vydělal na ověřovací části **88 384**, varianta se stažením strany 88 123 (−0,3 %). Obě bez pokut. Podle předem daného pravidla je vybraný InventoryMarketMaker; přínos stažení se na validation nepotvrdil.
- [Zmenšení místo zrušení](r1-20261107-131000z-modify-shrink-pull/README.md) vydělalo stejně jako zrušení (88 874 proti 88 854 v posledních 40 min train). [Bez zlepšení ceny o tick](r1-20261107-131000z-improve-ablation/README.md) vydělá InventoryMarketMaker o 0,78 % méně – zisk pochází z kotování na nejlepší ceně ve frontě.
- Ostatní pokusy jsou rozepsané v tabulce níže. Úspěšné testy kódu samy o sobě neznamenají, že strategie vydělává.

Obchodní výsledky výše pocházejí z trénovacích dat, kromě výslovně označeného ověření InventoryMarketMaker a varianty se stažením strany na ověřovací části (2 z 12 validačních konfigurací). Testovací část zatím nebyla použita. **Výjimka:** pokus [mm-capacity](r1-20261107-123500z-mm-capacity/README.md) vyhodnotil před zamknutím dat 6 variant MarketMakerStrategy na 6 000–9 000 s, tedy na 75 % ověřovací části (7 200–9 000 s). Testovací část nikdo neotevřel. Podrobnosti jsou v [pravidlech rozdělení dat](ROUND1_SPLITS.cs.md).

## Která data smíme použít

Round 1 má pevně rozdělená data:

| Část | Čas v záznamu | Použití |
| --- | --- | --- |
| Trénovací | od začátku do 7 200 s | Vývoj a ladění |
| Ověřovací | 7 200 až 9 600 s | Ověření vybrané varianty podle pravidel |
| Testovací | od 9 600 s | Rezervováno pro závěrečné vyhodnocení |

Dokud je test uzavřený, nespouštěj cenovou analýzu ani strategii přes celý soubor. Podrobnosti jsou v [pravidlech rozdělení dat](ROUND1_SPLITS.cs.md) a [manifestu aktuálního datasetu](datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Starší dataset `dd4e00…` sloužil k vývoji a není to Round 1.

[Vyhodnocení dosavadních výsledků](../research/experiment_evaluation_20261107/REPORT.md) upozorňuje, že archivovaná větev analyzovala celý soubor Round 1. Ověřovací a testovací část proto nelze označit za týmově neprohlédnuté.

[Dosavadní přehled trhu a kontrola rozdělení 120/40/40 minut](r1-20261107-122600z-overview-splits/README.md) doporučují rozdělení ponechat. Analýza neotevřela rezervované části dat.

## Přehled pokusů Round 1

ID odkazuje na celý report. „Připraveno“ znamená, že existuje kód nebo postup a prošly uvedené kontroly. Výsledek na tržních datech může stále chybět. U každého pokusu určuje report přesnou srovnávací strategii a podmínky měření.

| Report | Co zkoušíme | Stav | Dosavadní výsledek |
| --- | --- | --- | --- |
| [D01](r1-20261107-121500z-d01/README.md) | Původ a identita dat | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [D02](r1-20261107-121500z-d02/README.md) | Rekonstrukce knihy a bilance objemu | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [D03](r1-20261107-121500z-d03/README.md) | Časování událostí | Změřeno, aktivace příkazů zůstává nejasná | Časování na trénovacích datech; 17 kontrol prošlo |
| [D04](r1-20261107-121500z-d04/README.md) | Vkládání, rušení a okamžité příkazy | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [D05](r1-20261107-121500z-d05/README.md) | Rozpětí cen, hloubka knihy a pořadí objednávek | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [D06](r1-20261107-121500z-d06/README.md) | Volatilita a chování trhu | Změřeno, popisná analýza | 71 999 řádků z trénovacích dat; 11 kontrol prošlo |
| [D07](r1-20261107-121500z-d07/README.md) | Změna ceny po události | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [D08](r1-20261107-121500z-d08/README.md) | Správa objednávek | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [S09](r1-20261107-121500z-s09/README.md) | Poměr objemů na nejlepších cenách | Změřeno, popisná analýza | 9 kladných kombinací na trénovacích datech; 20 kontrol prošlo |
| [S10](r1-20261107-121500z-s10/README.md) | Poměr objemů na více cenách | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [S11](r1-20261107-121500z-s11/README.md) | Změny nabídky a poptávky v knize (OFI) | Připraveno, čeká na měření | 10 testů na umělých datech prošlo; výsledek na tržních datech zatím nezměřen |
| [S12](r1-20261107-121500z-s12/README.md) | Objem nákupů a prodejů beroucích likviditu | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [S13](r1-20261107-121500z-s13/README.md) | Pokračování cenového pohybu | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [S14](r1-20261107-121500z-s14/README.md) | Návrat ceny k průměru | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [S15](r1-20261107-121500z-s15/README.md) | Úbytek likvidity | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [S16](r1-20261107-121500z-s16/README.md) | Závislost signálu na chování trhu | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [T17](r1-20261107-121500z-t17/README.md) | Strategie bez obchodů | Dokončeno, archivováno | Trénovací data: zisk 0, pokuta 0, žádné vyplněné objednávky; [výsledek běhu](runs/20261107T122828140921Z-bffc725b80ee/outcome.json) |
| [T18](r1-20261107-121500z-t18/README.md) | Základní pasivní kotování | Změřeno, kladný výsledek na trénovacích datech | Zisk +2 836; největší propad 532; pokuta 0; limit pozice 20 |
| [T19](r1-20261107-121500z-t19/README.md) | Kotování dál od nejlepší ceny | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [T20](r1-20261107-121500z-t20/README.md) | Posun kotací podle otevřené pozice | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [T21](r1-20261107-121500z-t21/README.md) | Filtrování kotací podle poměru objemů | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [T22](r1-20261107-121500z-t22/README.md) | Filtrování kotací podle OFI | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [T23](r1-20261107-121500z-t23/README.md) | Obchodování ve směru cenového pohybu | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [T24](r1-20261107-121500z-t24/README.md) | Obchodování na návrat ceny | Připraveno, čeká na měření | 25 cílených kontrol prošlo; výsledek na tržních datech zatím nezměřen |
| [R25](r1-20261107-121500z-r25/README.md) | Vliv zpoždění příkazů | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [R26](r1-20261107-121500z-r26/README.md) | Obnovování objednávek a pořadí ve frontě | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [R27](r1-20261107-121500z-r27/README.md) | Velikost objednávek | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [R28](r1-20261107-121500z-r28/README.md) | Limit otevřené pozice | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [R29](r1-20261107-121500z-r29/README.md) | Odolnost výsledku vůči nákladům | Připraveno, čeká na měření | 5 testů na umělých datech prošlo; výsledek na tržních datech zatím nezměřen |
| [R30](r1-20261107-121500z-r30/README.md) | Stabilita výsledku v čase | Připraveno, čeká na měření | Kontroly přípravy prošly; výsledek na tržních datech zatím nezměřen |
| [R31](r1-20261107-121500z-r31/README.md) | Srovnání s náhodným filtrem | Naplánováno, zatím nespuštěno | Zatím nespuštěno |
| [R32](r1-20261107-121500z-r32/README.md) | Přínos jednotlivých částí strategie | Naplánováno, zatím nespuštěno | Zatím nespuštěno |

## Další experimenty Round 1

| Report | Co zkoušíme | Stav | Dosavadní výsledek |
| --- | --- | --- | --- |
| [Certifikovaný interval maximálního PnL](r1-20261107-125829z-certified-pnl/README.md) | Horní a dolní mez dosažitelného zisku; srovnání se současným makerem | Naplánováno | Zatím nespuštěno; report zachovává výslovnou autorizaci celosouborového oracle a rozpor v dosavadním přístupu k datům |
| [Původní versus současný market maker](r1-20261107-125907z-legacy-mm/README.md) | Jedna objednávka na stranu versus doplňování kapacity; stejný limit ±100 | Dokončeno, archivováno | Round 1 train: 154 944 versus 245 851; rozdíl +90 907; pokuty 0; bez ladění |
| [Ridge predikce středu ceny](r1-20261107-125300z-ridge-mid-signal/README.md) | Lineární model z nerovnováhy knihy, OFI, toku obchodů a momenta; fit 0–80 min train, hodnocení 80–120 min | Dokončeno, archivováno | 1 s: R² 0,096, korelace 0,311 proti 0,243 u samotné nerovnováhy |
| [Market making s predikcí a kombinace](r1-20261107-125300z-alpha-mm-combos/README.md) | InventoryMarketMaker + posun kotací, stažení strany, druhá úroveň, agresivní výstup a kombinace; kontrola s náhodnou a opačnou stranou | Dokončeno; stažení na validation bez přínosu | Posledních 40 min train: stažení 88 854 proti 85 608; náhodná strana 77 905, opačná 67 629; validation 88 123 proti 88 384 |
| [Zmenšení místo zrušení](r1-20261107-131000z-modify-shrink-pull/README.md) | Ohroženou objednávku zmenšit přes `modify` (zachová frontu) místo zrušení; baseline C001 a A2 změřené znovu | Dokončeno, archivováno | Posledních 40 min train: na 1 lot 88 874, na polovinu 88 430, zrušení 88 854; bez přínosu. Parita sloučeného enginu potvrzena |
| [Ablace zlepšení ceny](r1-20261107-131000z-improve-ablation/README.md) | InventoryMarketMaker bez zlepšení ceny o tick | Dokončeno, archivováno | Train 243 941 proti 245 851 (−0,78 %); zlepšení ceny je malá část zisku |
| [Ověření C001 a A2](r1-20261107-131000z-maker-validation-pair/README.md) | Zmrazené C001 a A2 na ověřovací části; 2 z 12 validačních konfigurací | Dokončeno; vybrán C001 | Validation: C001 **88 384**, A2 88 123; pokuty 0; test neotevřen |
| [mm-capacity](r1-20261107-123500z-mm-capacity/README.md) | Větší objednávky, druhá cenová úroveň a slabší posun podle pozice v MarketMakerStrategy | Dokončeno, převedeno do `strategies/market_maker.py` | Trénovací data: zisk 178 899 proti 122 225, pokuta 0, 6/6 bloků; InventoryMarketMaker na stejných datech 245 851 |

## Strategie v repozitáři

| Kód | Co dělá | Co je ověřené |
| --- | --- | --- |
| [TemplateStrategy](../strategies/template_strategy.py) | Neposílá objednávky. Slouží jako srovnání s nulovým obchodováním. | [Kontrola infrastruktury](r0-20261107-112900z-tracker-smoke/README.md): na třech tehdejších blocích byly hotovost, pozice, zisk, pokuty a počet vyplněných objednávek nulové. Jde o starší dataset. |
| [TrendFollowerStrategy](../strategies/trend_follower.py) | Posílá okamžité jednolotové příkazy podle směru toku obchodů a střídá strany. | Má známou chybu: po `CANCELED` nebo `REJECTED` neuvolní příznak čekající objednávky. V archivu nemá uložené měření. [Podrobnosti](../CORE_KNOWLEDGE.md). |
| [InventoryMarketMaker](../strategies/inventory_market_maker.py) | Kotuje na nejlepších cenách. Při rozpětí alespoň 3 ticků nabídne o tick lepší cenu. Hlídá pozici ±100 včetně čekajících příkazů. | [Audit na trénovacích datech Round 1](r1-20261107-123100z-inventory-mm-audit/README.md): zisk +245 851 proti nulové strategii, bez pokut. [Validation](r1-20261107-131000z-maker-validation-pair/README.md): **88 384**, bez pokut, vybraný kandidát. Testovací část nebyla otevřena. Původní týmová verze: LufyCZ, `d8f7e02`. |
| [MarketMakerStrategy](../strategies/market_maker.py) | Kotuje na nejlepších cenách 95 loty ve dvou cenových úrovních a mírně posouvá ceny podle pozice. Pozice včetně čekajících příkazů nepřekročí ±95. | [mm-capacity](r1-20261107-123500z-mm-capacity/README.md): trénovací data 178 899, pokuta 0. Část ověřovacích dat viděna před zamknutím. |
| [ASMarketMakerStrategy](../strategies/as_market_maker.py) | Kotování podle modelu Avellaneda–Stoikov s odhadem volatility a ochranou podle výsledků fillů. | Bez měření přes runner. Rychlý test `tools/compare.py` na 0–6 000 s: 6 756. Neověřeno. |
| [SignalTakerStrategy](../strategies/signal_taker.py) | Okamžité příkazy, jen když předpověď pohybu překoná rozpětí. | Bez měření přes runner. Rychlý test na 0–6 000 s: 600 (61 vyplněných objednávek). Neověřeno. |

Samotné umístění v `strategies/` neznamená prokázaný přínos. Při přidání strategie doplň odkaz na experiment a měření.

## Jak přidat další pokus

Nejdřív si přečti související reporty, [pravidla práce s experimenty](../skills/market-experiment/SKILL.md) a [návod ke spouštění](WORKFLOW.cs.md). Pravidla soutěže jsou v [CORE_KNOWLEDGE.md](../CORE_KNOWLEDGE.md).

1. Zapiš, co očekáváš, proč by to mělo fungovat a s čím výsledek porovnáš. Zaregistruj report na `main` před měřením.
2. Pro kód založ vlastní větev `experiments/<id>`. Pokud navazuješ na starší pokus, uveď ho v reportu a převezmi potřebný kód z aktuálního `main`.
3. Spusť kandidáta i srovnávací strategii na stejných datech a se stejným nastavením. Nové běhy vytvářej přes `experiment.py` podle návodu.
4. Do reportu napiš skutečné výsledky, jejich omezení a rozhodnutí. Zaznamenej i neúspěch nebo chybu při spuštění.
5. Dokončenou větev sluč přes `--no-ff`. Zachovej původní commity. Kód pokusu zůstává v `experiments/`; prokázaný přínos lze převést také do `strategies/`.

Stav práce se ukládá jako `planned`, `running`, `completed` nebo `blocked`. Rozhodnutí je zvlášť: `pending`, `promote` nebo `archive`. U `promote` vždy uveď data, časové okno a srovnávací strategii. Výsledek na jednom úseku není obecný důkaz ziskovosti.

## Kde najít kód a výsledky

- `experiments/<id>/README.md` obsahuje popis pokusu, závěry a odkazy na běhy.
- `datasets/`, `hypotheses/`, `configs/` a `runs/<run-id>/` uvnitř `experiments/` obsahují neměnné záznamy runneru. Report na ně odkazuje, nekopíruje je do dalšího seznamu.
- `request.json` uchovává zadání běhu a odkazy na uložené zdroje v `source/`. `outcome.json` obsahuje výsledek nebo chybu, dobu běhu a návratový kód. Runner kopíruje také původní `result.json` a `metadata.json`.
- Starší ruční běhy mají pod reportem `runs/<run-id>/` se strategií, příkazem, údaji o původu a výstupy. Tento formát zůstává podporovaný, ale nevytvářej ho navíc k automatickému záznamu.
- Velké logy patří do lokálního `logs/<id>/<run-id>/`, vstupní data do `data/`. Git je ignoruje.

Pro zopakování běhu musí být dohledatelné přesné znění příkazu, spuštěný kód a jeho SHA-256, původ a SHA-256 dat, časové okno, commit, parametry simulátoru, verze prostředí, čas spuštění, délka běhu a návratový kód. Samotné `metadata.json` tyto údaje všechny neobsahuje. U ručního běhu je doplň do `provenance.md`.

Ulož všechny zkoušené varianty, nejen nejlepší výsledek. Přilož průběh zisku nebo diagnostiku, pokud o ně opíráš závěr. Pokud vstup není dostupný, uveď, kde ho získat a co bez něj nejde zopakovat. Nové běhy a komentáře přidávej jako nové záznamy; původní výsledky nepřepisuj.

Spuštěný pokus má report na `main`, ale kód může být zatím jen na jeho větvi. Odkaz na GitHubu začne fungovat po jejím odeslání. Lokálně lze kód přečíst takto:

```bash
git show experiments/<id>:experiments/<id>/strategy.py
```

Uloženou verzi staršího ručního běhu lze znovu spustit například takto. Nahraď zástupné cesty skutečnými:

```bash
uv run exchange-simulator --strategy experiments/<id>/runs/<run-id>/strategy.py --backtest /absolute/path/to/round.csv --log-dir logs/<id>/retest-01 --public-depth 20 --no-logs
```

Nový výsledek patří do nového běhu nebo navazujícího experimentu. Strategie určená k odevzdání musí být samostatný soubor a nesmí při běhu importovat archiv experimentů.

## Starší podklady

- [Kontrola runneru na nulové strategii](r0-20261107-112900z-tracker-smoke/README.md): 2 000 000 událostí, nulový výsledek na tehdejších blocích. Dokončeno a archivováno.
- [Historický výzkum market makera](../research/LEGACY_MARKET_MAKER.md): původní kód, alternativy, všechna uložená měření a diagnostika fillů na starém vzorku; tyto výsledky nejsou Round 1.
- [Audit původních syntetických dat](../research/sample_audit_20261107/REPORT.cs.md).
- [Opětovná kontrola nahrazeného datasetu](../research/data_recheck_20261107/REPORT.cs.md).

Tyto podklady vznikly před současnou sérií experimentů. Nejde o dodatečně zaregistrované pokusy Round 1.
