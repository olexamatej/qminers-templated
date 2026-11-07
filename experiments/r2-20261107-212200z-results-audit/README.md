# R2: audit výsledků, srovnatelnosti a priorit

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-astra · high. Zpětně doplněno v [attribution.json](../attribution.json): Audit session runtime metadata and Git identity; experiments/r2-20261107-212200z-results-audit/README.md.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Člen: Dominik Huml. Model: `gpt-6-astra`, reasoning effort: `high`.
Větev: `audit/r2-results-20261107`. Audit existující evidence; žádný nový ekonomický sweep ani submission.

**Rozhodnutí: HB5-R2-VOL zůstává referencí. Máme nadějné vyšší výsledky, ale zatím nemáme doloženého univerzálního nástupce. Další priorita je potvrdit několik konkrétních změn execution na stejném evaluátoru, ne rozšiřovat plošné mřížky.**

## 1. Otázka a rozsah

Uživatel žádá zjistit, zda různé reportování nezakrývá lepší model, sjednotit metriky a rozhodnout o dalším výzkumu. Jde o retrospektivní audit, nikoli předregistrovaný test nové obchodní hypotézy. Kritérium úspěchu: dohledat původ výsledků, oddělit neporovnatelné protokoly, zachovat nejistoty a opravit spotřebitelský report.

[Inventář](inventory.json) zachycuje dostupné lokální worktrees k **2026-11-07 21:24:41 UTC**: 472 unikátních centrálních run ID, 37 obsahově unikátních JSONL souborů s 848 řádky a 89 registrovaných R2 reportů. Počty centrálních běhů a řádků nelze mechanicky sečíst na počet nezávislých pokusů. Záznamy mají původní cestu, SHA-256 a všechny načtené ruční výsledky. Živé soubory jsou snímkované postupně; není to atomický snímek všech běžících procesů. Nezpřístupněné vzdálené joby nejsou pokryté. Rezervované final/test výsledky se nečtou.

Dodatečně zkontrolována dokončená diagnostika split-value a pre-jump thin-book, které neukládají své výsledky do těchto JSONL: [snímek jejich souhrnů s původem](supplemental.json). Diagnostické requesty v podadresářích nejsou započteny jako centrální běhy.

## 2. Co ta čísla skutečně znamenají

| Výsledek HB5-R2-VOL | Skórovaný čas | Fit | Účet | Význam |
| --- | --- | --- | --- | --- |
| 97 133 | pět oken po 7,5 min, celkem 37,5 min; čas 22,5–60 min | nový HB25 fit z minulého prefixu před každým oknem | pět samostatných studených startů | **součet**, průměr na fold 19 426,6 |
| 81 452,17 | čas 60–100 min, 40 min | jeden pevný fit z prvních 60 min | jeden nový účet | pozdější úsek veřejné pásky |
| 232 308,75 | celá veřejná páska, přibližně 100 min | tentýž pevný 60min fit | jeden souvislý účet | prvních 60 min není mimo trénovací data |

Žádný násobek 97 133 nemůže určit výsledek souvislého účtu. Mění se čas, koeficienty i přenos inventory/stavu. PnL/min je jen popisná normalizace. Deset kladných bloků jednoho účtu není deset nezávislých testů. Penalty je v PnL už odečtená, neodečítat podruhé. Vzorkovaný drawdown není záruka nejhoršího okamžitého propadu.

**Konkrétní chyba katalogu:** původní výraz `if request.get('evaluation')` přidal nálepku `walk-forward` také purged K-fold běhům. K1 = **124 420,84** je purged K-fold. Tentýž K1 v expanding/refit má **69 160,35**. Není to nový expanding vítěz nad 97 133. Ve snímku je 457 expanding, 12 purged K-fold a 3 rolling běhy; i expanding je nutné rozdělit podle fixed/refit.

Pouze **104/472** centrálních záznamů dovoluje vytvořit skupinu podle kompletních dostupných podmínek; vychází **15 skupin**, některé o jediném běhu. Většina ostatních jsou vzdálené účtenky bez původní provenance workeru. Neznamená to automaticky chybný PnL, ale nedovoluje to striktní tvrzení o identických podmínkách. Stejný plán nestačí: kontrolovat dataset, fit/model availability, účet, engine, nastavení, prostředí a zdroje evaluátoru. `compare` zůstává kontrolou před párovým tvrzením; audit rozlišuje fit navíc.

## 3. Přehlédnutí kandidáti a rozhodnutí

Následující řádky jsou mapa evidence, **nikoli společný žebříček**. Přesné běhy, parametry, foldy, skupiny a původ jsou v inventáři.

| Směr | Nalezený výsledek | Rozhodnutí auditu |
| --- | --- | --- |
| HB5-R2-VOL | 97 133 expanding/refit; 232 308,75 full continuous | ponechat referencí; 345 původních konfigurací neobsahuje přehlédnutý vyšší expanding součet než vybraná varianta |
| Fill feedback | nejlepší 98 180, proti vlastnímu control 97 133; +1 047 = +1,08 % | bez promotion: nesplnil vlastní +5% kritérium; uchovat jako levnou možnost budoucího párového potvrzení, neopakovat celou mřížku |
| Shock recovery | 97 282, +149; jeden lepší fold, čtyři shody | archive: nesplnil čtyři zlepšené foldy; výsledek není důkaz obecně lepšího zotavení po šoku |
| Spread-vol gate | všech 12 rozšíření ztrácí; nejlepší 90 187 | archive; širší spread sám neospravedlnil uvolnění gate |
| Information-first | C 83 142; VOL21 75 271,16; K1 69 160,35 v expanding/refit | zachovat vysvětlení a ablace, nepovýšit proti VOL na základě K-fold skóre; chybí společný evaluátor s VOL |
| Toxicity | D3 79 466,16; worst fold 8 711 pod vlastním limitem 9 823; ostatní níž | archive současné kandidáty; pozitivní predikční diagnostika nestačí bez lepšího fill PnL |
| Directional efficiency | nejlepší 29 242 proti vlastnímu IOC control 29 032 | neprokázaná podstatná změna; nepokračovat plošnou mřížkou |
| Channel/break/short | žádný z testovaných overlay nepřekonal vlastní 97 133 control | archive tuto mřížku; nezaměňovat control za vítězný overlay |
| HB8 | 53 párových vol-gate konfigurací nepřekonalo HB5 ve shodné variantě; jiné váhy/protokoly zvlášť | odložit promotion HB8, zachovat jako odlišný mechanismus pro nové režimy |
| Full tape: PULL_TH=0.8 | **242 580,75**, +10 272 = +4,42 %; **10/10** bloků lepších než full control | první konzervativní kandidát k potvrzení; zatím výběr na známé pásce |
| Full tape: TSL_MIN_US=0 | **339 251,93**, +106 943 = +46,03 %; **6/10** bloků lepších | silná execution hypotéza, ale nesplňuje předem daných 7/10 bloků; **64,6 % přírůstku pochází z jediného 10min bloku**; nepovýšit jen podle součtu |

Full-tape kampaň po cutoff dále měří; její průběžné maximum není hotové rozhodnutí. Tento audit nespouští duplicitní ladění. Nezávislé potvrzení zde nelze získat přejmenováním už prohlédnutých veřejných bloků na holdout. Prokládané bloky souvislého účtu jsou diagnostika, nikoli nezávislý forward test.

Samostatný dokončený test split-value používal **původní HB5, nikoli HB5-R2-VOL**: training selektor a WF selektor na dvou následujících oknech daly −117 083,66 a −116 699,91, rozdíl jen +383,75. Prodloužení fitu zhoršilo obě příští okna (−7 404,24 a −3 277,21). Nelze z toho tvrdit, že delší fit vždy škodí; lze odmítnout předpoklad, že víc fit dat automaticky vyřeší dnešní problém.

## 4. Je problém v tom, že bot nestíhá volatilitu?

**Částečně ano, ale „zrychlit reakci“ není dost přesná diagnóza.** Zdroj zmrazeného VOL má `VG_PULL_ALL=True`, `VG_NOTAKE=False`, `VG_FLAT=False`. Brána stáhne pasivní kotace; automaticky nezastaví forecast IOC a neuzavře existující inventory. `_take` dál používá běžný limit pozice. Není to úplný nouzový stop.

Volatilita používá 10s historii, ale aktualizuje se při událostech: nečeká deset sekund na reakci. První šokový fill může proběhnout dřív než strategie dostane callback; pending cancel a 5ms latence znamenají, že zjištění šoku a únik z objednávky jsou rozdílné věci. Zvýšení frekvence rozhodování samo neprokazuje, že tento fill lze zachránit.

Thin-book diagnostika skutečně zkoušela předstih alespoň 5 ms: 18 pravidel, 73 skoků ≥5 ticků. **Žádné nesplnilo postupové kritérium.** D5≤100 zachytilo 38/73 při časovém podílu 0,597 %, ale pouze 8 zachycených skoků mimo stávající vol gate; ve skórovaných oknech jen 3/31. Vysoká detekce proto z velké části opakuje gate. Diagnostika neměřila vlastní objednávky a zachráněné filly; nelze ji povýšit na hotový ziskový ochranný modul.

Další podstatné mezery: krátká jediná páska a opakovaný výběr stovek parametrů; malý počet nezávislých šokových epizod; velká koncentrace inventory u limitu; přenos modelu mezi režimy; rozdílné baseline/koeficienty mezi kampaněmi; chybějící kompletní provenance vzdálených jobů. Souhrn PnL žádnou z těchto věcí sám neodhalí.

## 5. Priorita další práce

1. **Ponechat VOL jako referenci a zmrazit shortlist.** Nevybrat submission z největšího čísla ve smíšeném žebříčku. Audit nemění aktivní strategii ani nic neodesílá organizátorům.
2. **Dokončit již běžící potvrzení full-tape kandidátů.** Priorita PULL_TH=.8 a odstranění 100ms take cooldownu jako samostatné ablace; baseline i kandidát ve stejném standardním expanding/refit běhu, shodný engine a source bundle. Full replay držet jako oddělený výsledek. Překročení 7/10, plateau a další pravidla posuzovat podle existujícího protokolu, ne je dodatečně změkčit.
3. **Upřednostnit měření execution risku před dalším forecasterem.** Zaznamenat první nepříznivý fill, čas dostupnosti veřejného signálu, rozhodnutí, doručení cancelu, pending expozici a residual inventory. Přínos ochrany musí být párové zachráněné PnL po započtení ztracené klidové participace. Jump-risk stopa má doplnit právě ekonomický důkaz; pouhá klasifikace skoků nestačí.
4. **Další sweepy recovery/spread/channel/HB8 nyní nedoporučuji.** Výše je konkrétní evidence proti nim. Existující práce ani joby jiných vláken tímto auditem nebyly rušeny; tato priorita není tvrzení o změně jejich runtime stavu.
5. **Uzavřít provenienci a integraci.** Sdílený lokální main je výrazně odlišný od novějšího origin/main a řada výsledků/zdrojů existuje jen v jiných worktrees. V době auditu na něm ani nebyl `strategies/hybrid_mm_hb5_r2vol.py`. Absence v lokálním katalogu tedy neznamená absenci výsledku. Snapshot inventáře zpřístupňuje odkazy a data, ale nenahrazuje integraci origin/main ani originálních worker artefaktů.

## 6. Oprava reportování a ověření

`experiment_tools/reporting.py` rozlišuje přesný protokol a fit, plán, skórované intervaly, dokončené/plánované foldy, account mode, součet, průměr na fold a PnL/min. Neodvozuje 37,5min skórovaný čas z 60min train segmentu. Neúplné nebo nekonzistentní součty nemají vypočtené průměry/rates. Katalog zachová původní hodnotu i upozornění, takže chybu nezamaskuje.

`python -m experiment_tools.audit_results --root <checkout> [--root <další>] --dataset <SHA> --output <nový.json>` vytvoří nový audit bez přepsání předchozího. Kopie běhů se deduplikují, konfliktní verze stejného run ID se nesmějí zařadit do porovnatelné skupiny. Ruční sweepy zůstávají mimo automatické skupiny. Záznamy s chybějící proveniencí se neztrácejí.

Ověření L0/L1: spotřebitelské testy katalogu, přesný případ 97 133, všech 120 permutací foldů, škálování délky, rozdílné protokoly/fity, neúplný výsledek, chybný součet/délka, neznámé intervaly, souvislý účet, deduplikace, konfliktní snapshoty, vadný konec živého JSONL a nečtení rezervovaného výsledku. Skutečné výsledky příkazů jsou v `verification.txt`. Strategie, fitting ani simulátor tímto patchem nemění chování; nový ekonomický backtest není důkazem potřebným pro opravu reportu.
