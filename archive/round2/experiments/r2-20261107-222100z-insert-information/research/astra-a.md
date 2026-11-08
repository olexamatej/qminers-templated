# IFJ — evidence audit A a první odlišný experiment

Atribuce: research sub-agent A, **gpt-6-astra / high**, 7. 11. 2026 UTC. Read-only audit; žádní další agenti, žádný ekonomický replay ani sweep. Všechny vlastní soubory jsou pod `/tmp`. Níže rozlišuji pozorování, převzatý doložený výsledek a návrh, který dosud nemá PnL.

**Doporučení pro parenta:** první výpočet dát do rozlišení skutečně nových insertů od starých objednávek nově odhalených veřejnou hloubkou a do měření informace po zmizení objednávky. Ne do další mřížky cen, marží, času, obecné FIFO retence ani plošného refitu. Syntetický protipříklad už prošel skutečným native i referenčním simulátorem; ekonomický význam na R2 ještě neznáme. Samotná oprava `max_id` není doložená alpha. Potenciál +30k se musí nejprve opřít o četnost a realizovatelný zbytek pohybu po latenci.

**Pozor, průběžně se změnil vítěz:** poslední živý snapshot v **22:08:37 UTC** má **179 431 WF**, nikoli 171 682 ani 175 644. Kombinace jump-k2 + FAIR_K 0,7 + gated-take forecast-confidence už byla provedena. Nemá být znovu nabízena jako nový nápad. Její přesný source hash není v dostupném API ani inventarizovaném lokálním stromu; metriky a foldy jsem ověřil, zdrojovou identitu této nejnovější kombinace nikoli. Před ekonomickým porovnáním parent musí získat její zmrazený soubor a znovu ji přeměřit.

**Rozsah a navigace evidence**

Úplný strojový manifest je [coverage.json](/tmp/ifj-research-20261107-a-coverage.json). Každý hlavní report obsahuje rodinu, cesty a verze s commitem/worktree, hypotézu, výsledkové pasáže s čísly řádků, rozhodnutí, důvody selhání a omezení měření. Je to evidence původních autorů, nikoli dodatečně vymyšlená kauzální diagnóza. Tam, kde konkrétní příčina není doložena, je to explicitně uvedeno. Registrovaný, neprovedený nápad není negativní experiment.

| Pokrytí | Rozsah | Jak číst počet |
|---|---:|---|
| Lokální Git refs | 171 | Heads/remotes, každý inventarizovaný obsah je připnutý ke SHA; bez fetch |
| Worktrees | 142 | Včetně historických `/tmp` a aktuálních výzkumných checkoutů |
| Kanonické experimentální ID | 235 | Reporty/registrace, **ne** 235 nezávisle změřených mechanismů |
| Hlavní campaign documents | 41 | Výzkumné souhrny, často agregují stejné experimenty |
| Unikátní verze v hlavním korpusu | 1 176 | Verze reportů, nikoli nové experimenty |
| Doplňkové dokumenty | 56 cest / 121 verzí | Track summaries, RESULTS, COMPARISON, DIAGNOSIS; discovery/preserved kopie se nezapočítávají jako nové pokusy |
| Aktuální top-level vlákna | 24 / 856 zpráv | Plně stránkované messages/plans; ne pouze první/poslední N |
| Dodatečná historická vlákna | 5 / 475 zpráv | Plně stránkovaná, vybraná podle unikátních mechanismů a staršího auditu |
| Živý runner | 3 490 jobů | Snapshot 22:08:37; job není nezávislá hypotéza a maximum rodiny může být disabled control |

Dedup je podle kanonického `experiments/<id>/README.md`, blobu a původu; stejné source/archive kopie ani různé větve stejného experimentu nejsou nové experimenty. Podřízené tracky mají vlastní záznam v `supplementary_documents`. Plné redigované texty jsou v `...-a-reports-raw.json`, doplňky v `...-a-supplementary.json`. Číselné pasáže a mechanismy všech reportů jsou indexované; vybrané rozhodující receipts jsem zkontroloval hlouběji. **Neprohlašuji, že jsem znovu provedl každý historický běh, přečetl každý tool body či všechny child threads.**

Skutečný pracovní checkout zůstal `main@7d74182042d469fde1335ca9f2fe4e758c88bc63`, 245 dirty položek. Lokální `origin/main` se během auditu změnil prací jiných aktérů z 5982cb36 přes 1aa2e3a a 8240d9f8 na inventarizovaný **e4a2e3f608bb0408e9ce4ab199e4e058c3f197b2**. Nefetchoval jsem ani nepřepínal. Proto jsou níže odkazy připnuté ke konkrétním commitům, nikoli k pohyblivému názvu větve. Stáří hlavního checkoutu nebylo použito jako důkaz absence výsledků.

Všech 24 odkazů, stránkování a pozic je v manifestu. Nejdůležitější propojení: [IFJ: Astra high — masivní paralelní experimenty](t3-thread://v1/mcp:6985a884-900f-4bf2-a760-9bb5a27f36bd) uzavírá A/B/C; [R2 · předvídání skoků a ochrana před volatilitou](t3-thread://v1/mcp:7bd11e09-27ec-439b-8418-4c6304001c1e) nově uzavřelo FIFO; [R2 · graf hypotéz a rychlé informační experimenty](t3-thread://v1/mcp:0f11d3fe-68f4-4e0d-b297-664267eaee8d) staví skutečný IFJ prefixový adaptér. Jeho poslední pozice 1180 výslovně říká: syntetické ověření hotové, žádný ekonomický R2 job tohoto adaptéru. [Analyze Lufy’s 450K Strategy](t3-thread://v1/52149e37-c459-4c80-ba9b-c4c81b2a14e9), pozice 205–208, potvrzuje archivaci a integraci A/B/C i FIFO. To však nenahrazuje nový, oddělený Padi142 refit report popsaný níže.

Dodatečně přečtená historie: [Improve Strategy PnL and Generalization](t3-thread://v1/7907bd22-caba-44c4-98ae-e2c1b8f517df), [Push Market-Making Strategy Research](t3-thread://v1/108109ae-eca4-455b-822e-7e3803194f3c), [Pareto grid: take-replace riziko vs PnL](t3-thread://v1/mcp:82fc6a56-03d6-4af4-8f7f-82cfb067ebe4), [Round 1 · paralelní exekuce DAG · 40 Luna / 5 Sol](t3-thread://v1/mcp:cd9f54e9-2f7b-4c57-887f-b99d0ee99dd5), [Qminers: hloubková analýza sample datasetu](t3-thread://v1/mcp:577c0733-3d37-4ec7-9b9c-8a6ea58330c9). Starší audit 25 vláken sloužil jako rozcestník, nikoli jako tvrzení, že jsem všechna tato další vlákna znovu hluboce přečetl.

**Ověřený serverový stav a identita modelu**

API jsem zjistil ze skutečného landing JavaScriptu a zdroje služby: čtení `/status`, `/jobs/<job>` a health. Capability URL není v artefaktech. Nevymýšlel jsem endpoint pro source nebo full replay. Health potvrzuje `expanding-walk-forward-v1`, 5 folds, initial train fraction 0,375, dataset `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`.

| Kandidát | WF | F1 / F2 / F3 / F4 / F5 | Penalty / max sampled DD | Identita |
|---|---:|---|---|---|
| Nejnovější stack | **179 431** | 33 970 / 54 490 / 42 430 / 23 804 / 24 737 | 250 / 3 099 | job `dbadf3e61d7d44408517da5ff7b7fa8f`, Padias / claude-opus-5-5; přesný source dosud nedostupný |
| In-band jump-k2 | 175 644 | 33 510 / 52 170 / 41 886 / 23 237 / 24 841 | 200 / 3 311 | job `8c7a44bcfbd540ee9e8914c487857b89`, source přesně rekonstruován |
| Mechanism-stack fk07_sg_t7b0 | 175 151 | 32 587 / 53 348 / 40 567 / 23 770 / 24 879 | 250 / 3 211 | job `c34a18bcdbd841369347b2986896c63c` |
| Passive calibration FAIR_K 0,7 | 175 129 | 32 565 / 53 348 / 40 567 / 23 770 / 24 879 | 250 / 3 211 | job `9e17dbe28ab6408382fdb3d69e6cbf71` |
| Známý SLIP1.5 | 173 027 | 31 808 / 52 505 / 40 641 / 23 242 / 24 831 | 250 / 3 311 | existující výsledek, nikoli objev tohoto auditu |
| Původní IFJ | 171 682 | 31 793 / 51 006 / 40 462 / 23 242 / 25 179 | 250 / 3 311 | původní SHA e5e5fe…058b |

Nejnovější [job receipt](/tmp/ifj-research-20261107-a-job-dbadf3e61d7d44408517da5ff7b7fa8f.json) má run `20261107T220727916844Z-7d4540870684`, dokončen 22:07:38 UTC, native backend, 4 472 fills a 476 801 lotů. Součet pěti PnL je přesně 179 431. Label tvrdí jump-k2, FAIR_K=0.7 a CF_N=28. Druhý status řádek stejného skóre je stack repeat; nejsou to dva nezávislé přírůstky. Fit cache uvádí u všech pěti foldů `not-required`; to dokládá absenci runnerového prefix fitu, **ne** absenci jakékoli online kalibrace uvnitř neviděného source.

Foldy jsou oddělené resetované účty: `[1350000041,1800000032)`, `[1800000032,2250000024)`, `[2250000024,2700000016)`, `[2700000016,3150000008)`, `[3150000008,3600000000)` μs. Konfigurace: latency 5 ms, public_depth 20, free position ±100, hard potential ±1000, penalty 10000/s. Součet doby 2249,999959 s. **WF součet není souvislý full replay.** Celá veřejná R2 už je exponovaná; neoznačuji ji za holdout.

Nejlépe identifikovaný předchůdce 175 644 má params `TAKE_SLIP_TH=1.5, IMPJ_K=2, IMPJ_GAP=1, IMPJ_MAXD=1000, IMPJ_SLIP=0`; `IMPJ_QTY=0`, tedy bez dodatečné nadlimitní pozice. Uložený řádek `1aa2e3a:experiments/r2-20261107-205200z-insert-fair-jump-mm/results/stage9.jsonl` jsem spojil s job ID a reprodukoval přesnou klientskou substituci parametrů. SHA odeslaných bytů je **fb01a608361e6980d051b50a39f2a5f2be22bdb599e733cc32e30c6061e236de**. [Rekonstrukce a receipt](/tmp/ifj-research-20261107-a-top-identity.json), [source](/tmp/ifj-research-20261107-a-top-reconstructed.py).

Zmrazený `final/ifj_jumpk2.py` má jiný byte hash d38d11fc…d69df8d pouze kvůli komentářům; AST je identické. Historický `results/jumpfull/inband_k2.json` uvádí **480 099,05 full**, proti slip full **470 459**. Jsou to již existující výsledky, ne můj replay. Kompaktní full JSON nemá sám kompletní execution provenance; spojení se opírá o report, frozen source a AST. **Full pro 179 431 je unavailable**. Ani jeho přesný source SHA, ani serverový evaluator build hash dostupné API neexportuje. To je konkrétní mezera identity, nikoli důvod zpochybnit skutečně vrácené skóre.

**Co už bylo vyzkoušeno — mechanismy, ne počet variant**

Následující mapa doplňuje jednotlivé reporty v manifestu. Hodnoty různých rodičů, oken a protokolů nejsou společný žebříček.

| Rodina a důkaz | Co se měřilo / co vyšlo | Co z toho neplyne |
|---|---|---|
| R0/R1 queue-MM → HB1 → HB2 → G → V → HB5; R1 společné WF baseline a push-1m tracky | Podstatné skoky přinesl forecast, způsob take/replace a společná kalibrace exekuce. Na společných forward fitech HB5 překonal V/G ve všech pěti R1 oknech. | Historické train/old/a/b/c a souvislý R1 účet nejsou dnešní R2 WF. |
| R1 richer forecast A/K; O queue-reactive; F CMA-ES; R/U/Z blends | MLP/krátké horizonty někdy pomohly; větší R², bohatší depth, fill-weighted cíle a optimalizace koeficientů často nepřenesly zisk. F overfit. R/U/Z mají zajímavé, ale expozicí omezené historické výsledky. | „Všechny lepší predikce selhaly“ je nepravda; stejně neplatí „R² roste ⇒ PnL roste“. |
| R1 C/J/Y queue, preplacement, druhý take band; T inventory; H/L/V exekuce | Queue na touch může mít hodnotu, ale čekání/stale quote, investice do fronty a náklady omezení účasti často převažují. Take-replace byl zásadní; další ladění menší. | Technický queue důkaz sám není ekonomické zlepšení; obecný queue slogan není nový směr. |
| R1 AC latent generator | Dva jednoduché memoryless placement kernely neprošly kalibrací; sign/size innovations a lifetimes nejsou vyřešené. Censoring a chybějící actor ID zůstávají. | Nelze tvrdit, že jsme identifikovali skutečného generátora. Není to povolení fitovat budoucnost. |
| R2 původní HB5, top-three, full-fit diagnosis, HB8 | HB5 problém tvoří adverse passive fills během volatility. Ani in-sample full R2 fit běžné rodiny situaci nezachránil. HB8 a navazující refit/normalizace prohrály odpovídající kontrolu. | Negativní HB25/HB8 refit není test IFJ feature pipeline. |
| TSL0, NOFLIP, VOL21, TOX, D3 a placeba | Některé policy zásahy pomohly. VOL21: 63 % gain ve dvou sousedních minutách; mimo discovery F4 projde, F5 ne. TOX proxy neporazilo VOL21. D3-1 79 466 vs 75 271, ale worst-fold 8 711 < 9 823 → archive. | Vyšší agregát neznamená splnění předem zapsaného gate. Slabé placebo s identickými seedy není 10 replikací; opravené seedy nejsou automaticky volume-matched důkaz. |
| HB5 full-tape tuning, thinbook/thinforecast, K1 | 177 konfigurací full-tape tuning; silný full gain jen malý WF přírůstek. Thinbook 104 427, pouze 2/5 paired wins; thinforecast nepřidal. Rodiny zastaveny. | Žádné oživování proti slabému HB5, když současný IFJ je ~179k. Predikce jump risku není predikce směru. |
| IFJ stages0–9 | Původní 745 pokusů není konečný počet celé rodiny. Ablace: no-insert refit 115 227, noforecast 83 365, taker-only 105 785, maker-only 91 934, no-vol-gate 130 326 proti 171 682. | Příspěvky nejsou aditivní Shapley rozklad. „No insert“ mění i fit. |
| IFJ inventory/naive jumps/extended model | CAP_EXTRA, obecný skew, reduce-only quotes při gate, plošně levnější reducing IOC, wide-gated quoting, GBM/vol interactions a rozšířená feature sada nepřinesly velký nový gain. Naive sniper ztrácel až miliony. Over-band stage9 max 167 839; velké pozice platí vysoké penalties. | Výsledek nevyvrací každé kauzální směrové rozlišení re-quote burstu. Neopravňuje ale k dalšímu K/gap/qty gridu. |
| Astra A/B/C, commit327de019, `research/ifj_astra_20261107/README.md` | 247 eval celkem; A reachable IOC 172 092, B online margin 173 101, C timing 172 210. Vše pod původním +2% gate; archivováno. B je jen +74 nad známým SLIP1.5. | Adaptive IOC margin není prefix refit, price reachability heuristic není trénování na landing-adjusted targetu. |
| Skutečná own-order FIFO retence, 8f9c7e59, `r2-20261107-214000z-ifj-fifo/README.md:110–147` | Baseline a disabled control přesné, šest enabled variant všechny horší. Best 170 473; ztráty až −12 287. 18 dalších variant správně nespouštěno. | Vyvrací konkrétní retenci konzervativního quote bez replacement/topup; ne každé možné využití queue. Chybějící fill rozklad neumožňuje tvrdit přesnou příčinu. |
| Padi142 skutečný IFJ expanding refit, 1aa2e3a, `r2-20261107-214500z-ifj-expanding-refit/README.md:44–58` | Fixed 173 027 vs refit **149 095**, Δ −23 932; všechny čtyři pozdější foldy horší. F1 ale +1006 místo shody: 24 314 vs 24 318 fit rows, max coefficient diff 0,049. | Negativní měření již existuje. Bez původní recipe parity ale nelze čistě izolovat efekt „více dat“ od změny nahrávání/fitu. |

Živé Padiase/lead směry zachycené na runneru musí být součástí mapy, i když jejich README zůstává „not run“ nebo lokálně vůbec není. Ve snapshotu 21:56: RLS best 173 772; intensity gate 173 238; FAIR_K calibration 175 129; mechanism-stack 175 151, tedy jen **+22** nad odpovídající FAIR_K variantou. Nové fill-toxicity 174 959, forecast-confidence 173 084, regime-params 174 642, take-sizing 173 027 = vypnutá kontrola, m670 inventory 173 027, toxicity 173 107, momentum 173 027. Reload/MBO-v2 a calm-take-profit také nepřekonaly 173 027. Poslední snapshot už přidal výše popsaný **179 431 stack**. Je chybou označit confidence, fill-feedback, regime switching, RLS nebo jejich jednoduché spojení za neprozkoumanou mezeru. Kompletní oba snapshoty a family maxima jsou v JSON; samotný family label nestačí ke zdrojové identitě ani k přičtení celé hodnoty overlayi.

**Fundamentální problémy, které nejsou vyřešené**

1. **„Fresh visible“ není „fresh inserted“.** Snapshot ukazuje jen veřejné pásmo kolem best. `strategy.py:233–253` bere nově viditelný ID nad uloženým watermarkem jako insert. Starší, dosud skrytý ID však může být vyšší než cokoli dosud viděného. Navíc `mx` je uložen před smyčkou a `self.max_id=k` se přepisuje v cenovém pořadí; po ID 10 a 9 končí watermark na 9. Obě věci nastaly v platné šest řádkové simulaci. Není to jen hypotetické přejmenování ID.

2. **Informace a život objednávky nejsou totožné.** `_ins` ukládá čas, stranu a relativní cenu, nikoli životní cyklus konkrétního order ID. Po odstranění orderu z knihy zůstává příspěvek až do 100/500ms expiry. Syntetický cancel nechal nb1=1, sum=4 a pred=2,8135, přestože ID už není vidět. To může být správná paměť o latentní hodnotě, nebo již překonaný re-quote. Plošné odstranění by směšovalo obě možnosti. Věk/live/disappeared/revealed je dosud nedoložená podmíněnost, nikoli dokázaná chyba predikce.

3. **Není přesně srovnaná původní fit recipe.** Dosavadní vítězný předchůdce je 15-feature OLS, horizon **0,5 s**, target `mid(t+0.5s)-mid(t)`, fitted jen na původním prefixu do1350s a pak pevné literály. `tools/fit.py:16–22` navíc používá warmup od60s a strict label cutoff. Není to „5ms target“ ani HB25 autofit. Nový negative expanding report sám přiznává F1 mismatch; vysvětlení koncovým časem replaye není důkaz příčiny, protože kauzální prefix by neměl záviset na nečteném suffixu. Potřeba: stejný recorder, začátek, interval sampling, mids a purge; až potom porovnání fixed-first-fit vs expanding.

4. **Record-only cesta se s novým IMPJ změnila.** `tools/record.py` vypíná QUOTE, TAKE_TH, SNIPE, ale ne IMPJ_K. S přesně rekonstruovaným jump vítězem tak stejný recept vyšle IOC100. Originální recorder má `assert res.fills==0`, takže vyplněný obchod by běh zastavil; problém není tajně prokázaný dokončený fit. Nulový počet fillů však sám neprokazuje žádné odeslané ordery. Před novým recordingem vypnout všechny akční cesty a assertovat prázdný submit/cancel/modify trace. Aktivní adaptér je zatím připnutý ke starému e5 source; jeho současný výsledek tímto neoznačuji za vadný.

5. **88 % blokovaných callbacků není 88 % ztraceného realizovatelného PnL.** Dlouho trvající stejný signál vytváří mnoho callbacků. Již držená pozice část příležitosti vydělává. Uvolnění kapacity crossingem má cenu a mění další matching. Stejně median |I|=100 nedokazuje pomalé otáčení. Potřebujeme unique signal episodes, realizovatelnou exekuci za5ms, existující inventory exposure a náklady protipohybu.

6. **Market-only training a vlastní obchodování mohou vytvářet jiný stav knihy.** Ignorování owner=user ve features nevrací likviditu, kterou jsme sami odebrali. Tuto možnost neřeší samotný „stejný `_features`“. Silný mechanismový důkaz je vedlejší full-hindsight výzkum: `8240d9f8:experiments/r2-20261107-212100z-oracle-impact/README.md:78–137` má skutečný replay **1 502 597,57**, po podmínění plánování knihami z vlastních referenčních trajektorií a hindsight splicing. To je dosažená hodnota se znalostí budoucnosti, **nikoli kauzální strategie ani certifikovaný strop**. Neukazuje +30k pro IFJ, ale ukazuje, že market-only proti own-policy není zanedbatelná definice problému.

7. **Rodinné maximum a experimentální rozhodnutí jsou různé objekty.** Registrace se starým „not run“, novější RESULTS a server receipt musí být spojeny přes source/job/plan. Některá maxima jsou disabled controls; některé „úspěchy“ jsou celé změny baseline. 3490 jobů na stejné veřejné pásce nevytváří 3490 nezávislých potvrzení. Ani expanding sám neřeší adaptivní výběr.

8. **Větší skokový risk není směrová obchodovatelná informace.** Thinbook může dobře značit jump risk, ale stará strana mizí během10–30ms a v okamžiku dosažitelné liquidity nemusí forecast mít správné znaménko. Stage9 in-band přidalo jen2617WF; over-band varianty prohrály. Vhodný další cíl je přírůstek kauzálně rozlišitelné informace, ne více sensitivity na každý skok.

**TOP5 odlišných hypotéz — pořadí podle informační hodnoty prvního testu**

Společný ekonomický gate pro tuto novou větev je návrh před měřením, nikoli původní pravidlo ostatních kampaní: současně zmrazit source aktuálního leaderu, zopakovat jej stejným runnerem a porovnat na pěti původních train foldech. Cíl splněn až při **Δ≥30 000**, ≥4/5 kladných paired fold deltas, penalty nejvýše baseline+250 a max sampled DD nejvýše1,10× baseline. Výsledek soustředěný z více než50 % do jediného60s bloku není „robustní“ bez dalšího vysvětlení; nelze jej vydávat za nezávislou validaci. Menší zisk archivovat jako dílčí příspěvek, nikoli jako splnění cíle. Žádné otevírání nových holdoutů, žádný full API vývoj.

**1 — Viditelnost a životní cyklus insertové informace.**

Hypotéza: IFJ míchá skutečnou inovaci hodnoty, starý order nově odhalený depth oknem a přetrvávající informaci již zmizelého orderu. Jejich rozdílné váhy mohou zlepšit fair i IOC současně. Nejde o FIFO našich orderů, intensity threshold, MBO quantity/age overlay ani prosté smazání cancelu. Současný model drží neoznačený agregát; nový mechanismus je **identita původu a přežití informace**.

Nejlevnější rozlišení: z existujícího veřejného event/snapshot trace spočítat podíl false-fresh a jeho příspěvek do predikce, rozdělit first-visible uvnitř předchozího viditelného pásma, reveal/unknown mimo něj, reappearance dříve viděného ID a disappeared cohort. Vyhodnotit residual markout od t+5ms v předem daných100/500ms horizontech; seskupit unikátní epizody, ne každý callback. Je-li stav pro runtime nepozorovatelný, diagnostický ground truth z CSV může posloužit jen jako oracle label, nikdy jako feature.

Stop: syntetická kauzalita/parita neprojde; kohorta nelze vytvořit z veřejného API; nebo po de-duplikaci není její realizovatelný rozsah dost velký pro30k. Nulový přesný počet false-fresh na R2 vyřadí opravu detectoru, ne automaticky survival větev. Promotion: společný gate, navíc disabled varianta byte/curve parity a žádné budoucí informace v klasifikaci.

Změny: instrumentovaný lifecycle tracker vedle původních features, příznak no-actions recorderu, malý fit/export rozšířených kohort; vlastní source a disabled switch. Rizika: odstranit užitečnou persistentní informaci, přefitovat vzácné jumpy, ztotožnit disappear s cancellem místo fill/depth-censoring, spoléhat na numerické ID. **30k není odhad:** směr zasahuje obě hlavní PnL cesty, ale dosud neznáme jeho četnost ani dostupný ekonomický rozsah. Proto první levná diagnostika.

**2 — Trénovat hodnotu obchodu od jeho dosažitelné ceny, ne pouze budoucí mid od rozhodovacího midu.**

Hypotéza: část IFJ predikce se realizuje už během5ms, nebo v liquidity, kterou požadovaný objem nezíská. Cíl IOC má být residual future value vzhledem k dosažitelnému VWAP po latenci; maker má jiné podmínění. A reachable-price měnilo pravidlo limitu; B marži; C trigger. Ani jedno samo netrénovalo tento odlišný target. Současně R1 trackA latency/integrated targets a IFJ oddělené horizonty již některé obecné varianty zkoušely: nesmí se jen přejmenovat horizon grid.

Levný test: u **stávajících rozhodnutí** rozložit původní očekávaný edge na 0–5ms, dosažitelný spread/hloubku a následný residual do500ms; maker a taker zvlášť. Žádný backtest nového policy. Porovnat pouze dvě předem zadané label definice na shodných feature řádcích; purge zahrne nejdelší label interval.

Stop: po5ms residual nemá stabilní přírůstek nad současným pred a spreadem v train podoknech; nebo „zlepšení“ pochází jen z fill survivorship. Promotion: společný gate plus ablace se stejnou exekucí a původním targetem. Změny: label builder/executable-depth tracer, nikoli rozsáhlý nový model. Rizika: budoucí VWAP je label, nikdy vstup; no-fill je samostatný stav; realistická dostupnost závisí na naší trajektorii.30k zůstává otevřená možnost pouze tehdy, pokud rozklad objeví velký opakovaný obchodovatelný rozdíl.

**3 — Fit na stavech navštívených přesnou vlastní policy.**

Hypotéza: rozdíl mezi market-only recorderem a own-policy knihou je zdroj chyb větší než volba OLS/RLS. Sbírat všechny rozhodovací stavy zmrazeného parenta, včetně neobchodovaných, se stejnými veřejnými features; naučit stejné15feature OLS na stejné původní train délce. Tím se izoluje distribuce vstupů, nikoli kapacita modelu. Není to Padiase fill-toxicity kalibrace pouze po own fills ani staré TOX market proxy.

Levný test: nejprve porovnat existující zaznamenané feature distribuce a residualy market-only vs own-policy, pokud jsou dostupné; chybějící trace explicitně přiznat. Přínos podmíněných knih v oracle je důvod tento test provést, ne důkaz causal PnL. Pokud trace není, po parent výběru jeden parity-checked instrumentovaný baseline, žádný grid.

Stop: žádný materiální state shift nebo residual rozdíl; pokud pouze jiný fit reprodukuje F1 mismatch, nejdřív opravit recipe. Promotion: společný gate, paired fixed-state sampling control a source/label provenance. Změny: no-side-effect feature tap do přesného baseline callbacku, zpožděné labely, stejný export. Rizika: self-induced target, nová policy opět posune distribuci, selection bias. Potenciál30k bez předchozí diagnostiky nekvantifikuji.

**4 — Společné cancel/reinsert bursty jako latentní změna hodnoty.**

Hypotéza: současný IFJ průměruje jednotlivé příchody; skutečný re-quote může být společný pohyb price cohorts na obou stranách. Stav burstu může oddělit směrovou aktualizaci od noise a depth reveal. Není to další IMPJ_K/gap/qty grid, starý thinbook alarm ani tvrzení, že číselné ID označuje účastníka.

Levný test: kauzální sekvenční classifier jen z price changes, zmizení/objevení a potvrzených trade quantities; měřit přesnost směru a stale depth dosažitelnou **po5ms**, s unmatched visibility označenou unknown. Události volit podle veřejného stavu, ne zpětně podle toho, zda nastal velký jump.

Stop: přírůstek proti aktuálnímu IMPJ a pred není patrný mimo stejnou historickou skokovou epizodu, nebo stale liquidity mezitím mizí. Promotion: společný gate; aktivovat nejprve pouze uvnitř±100 a oddělit discovery od risk filtru. Změny: malý state machine, nejvýše dvě předem určené rozhodovací varianty. Rizika: málo nezávislých burstů, chybné rozlišení fill/cancel/depth, dvojí započtení stejné informace.30k je možné jen při nově zachycených směrově správných a dosažitelných epizodách; současný stage9 gain je mnohem menší.

**5 — Hodnota kapacity podle další příležitosti, nikoli obecný inventory skew.**

Hypotéza: někdy je výhodnější ukončit současnou slabou expozici, aby vznikla kapacita pro bezprostředně očekávanou kvalitnější možnost. Musí se ocenit alternativní budoucí příležitost a náklad uvolnění. Plošné cap/sizing/reducing-IOC, calm take-profit, inventory m670 a již naměřené režimové parametry tuto hypotézu nenahrazují, ale varují, že jednoduchá aproximace selže.

Levný test: unique blocked opportunity ledger na existujícím trace; odlišit opakování, současnou vydělávající expozici a skutečně dosažitelný další obchod. Spočítat optimistický, ale execution-aware diagnostický rozsah dodatečného zisku po crossing/latency/penalty. To není dosažené PnL ani matematický upper bound bez důkazu relaxace.

Stop: i optimistický vhodně definovaný rozsah zůstává pod30k; nebo výhoda vyžaduje nepozorovatelnou budoucnost. Promotion: společný gate a stejná maximální inventory; nepřičítat růst pouhé vyšší velikosti. Změny: epizodový ledger, oddělený shadow-value model a jednoduchý risk-checked controller. Rizika: circular target, více turnoveru a ztráta již vydělávané expozice. Je to nejdražší návrh z pěti; nepouštět před diagnostikou1–3.

**Přesný první experiment: observable insert cohorts**

Toto je navržený plán pro parenta po výběru mechanismu. **Není zaregistrován ani ekonomicky spuštěn.**

1. Získat zmrazený source179431, SHA a přesný klientský config; při nedostupnosti uvést tento blocker a pro technické důkazy používat explicitně175644/fb01a608. Nemíchat baseline podle toho, která lépe vyjde. Model/effort a ownership zapsat před měřením. Současný fitting adapter řešit s jeho vlastníkem, nedělat druhý paralelní prefix-refit projekt.
2. Nejprve zachovat původní výpočet beze změny a vedle něj sledovat per-order metadata: first-visible time, ever-seen, side, price při prvním výskytu, previous visible price range, last-visible, disappearance time a důvod unknown. `max_id` používat nejvýše jako pomocnou diagnostiku, nikoli důkaz pravého příchodu.
3. Tři kohorty: **N** první výskyt v dříve publikovaném cenovém pásmu; **R** reveal/reappearance/nejistý první výskyt mimo předchozí pásmo; **D** příspěvky dříve zařazených N, které nyní nejsou vidět. Zmizelou objednávku nevydávat automaticky za cancel. Počáteční cold snapshot neoznačit jako influx. Reklasifikace/expiry nesmí používat budoucí event ani skutečný hidden-book stav.
4. První dataset je jen první1350s train. Pro návrh porovnat časově uspořádané prefix/podzávěry; původní OLS recipe držet odděleně. Primární diagnostické labely: `mid(t+500ms)-mid(t+5ms)` a dosažitelná dostupnost na5ms; krátký100ms label jen předem deklarovaná doplňková diagnostika. De-duplikace po `(side, signal episode)` a pevné časové bloky; ne používat všechny callbacky jako nezávislé vzorky.
5. Před fitem požadovat původní row count, feature/mid hash a koeficienty pro F1 recept. Pokud to nevychází, zůstává experiment pouze diagnostikou; žádné vyprávění „refit nepomohl“. Zvolit fixed původní prefix, nikoli zároveň měnit fit schedule. Všechny labels musí končit před fit cutoff.
6. Nejvýše tři enabled varianty, žádný sweep: **V1** detector s monotónním maximum a ever-seen, původní koeficienty — čistá ablace sémantiky; **V2** původní+N/R rozlišené ceny s fitnutím stejného lineárního modelu na původním prefixu; **V3** V2 plus D odděleně místo neznačeného persistence. Nepřidávat současně jump threshold, sizing, confidence nebo retenci. V1 může poškodit užitečný původní proxy signál a nemusí být předpokladem V2.
7. Disabled mechanismus musí zachovat všechny původní callback/order traces na syntetických fixtures a baseline metrics/curve hashes na standardním runneru. Změna budoucího suffixu nesmí změnit prefix features ani fit. Replay boundaries, clock a cold-start behavior musí být stejné. Praktické nové testy: depth reveal, ID pořadí10/9, disappear→reappear, opacity ID, expiry100/500ms, simultaneous own fill a snapshot, no-action recorder.
8. Ekonomická dávka až po výběru parentem: fresh baseline + disabled parity control +3 předem zmrazené varianty, prostřednictvím `experiment.py run --config <candidate.json>` bez `--split`, standardní5fold/.375 plán. Použít native backend a existující runner, nikoli vlastní neporovnatelnou smyčku. Žádný full replay.
9. Early stop celé rodiny: všechny enabled varianty ≤baseline nebo žádná nevyhraje≥3/5foldů, případně poruší causal/no-action/disabled contract. Maximálně jeden následný předem zdůvodněný test pouze pokud diagnostika lokalizuje konkrétní odlišný mechanismus; ne rozšíření mřížky podle výsledků. Definitivní promotion podle společného30k gate výše. Všechny neúspěchy zůstanou v reportu.

**Spustitelné levné důkazy, které jsem skutečně provedl**

[Callback probes](/tmp/ifj-research-20261107-a-counterexamples.py) mají sedm assertions; [výsledek](/tmp/ifj-research-20261107-a-counterexamples.json). Potvrzují persistence po odstranění, non-monotonic watermark, dvojí započtení reappearance/opaque ID, novou akční cestu v recording receptu a AST shodu uploaded/frozen jump source. Tyto callback konstrukce samy nejsou důkazem četnosti na R2.

[Engine probe](/tmp/ifj-research-20261107-a-engine-probe.py) používá [šest událostí](/tmp/ifj-research-20261107-a-synthetic.csv), skutečné veřejné API a **žádné vlastní objednávky**. Vloží bid150/id1, ask151/id2, skryté bid99/id9 a bid100/id10, zruší původní best bid a přidá ask152/id11. V callbacku po cancelu4000μs se staré ID10/9 poprvé objeví v hloubce. IFJ zaznamená dva „inserty“, nb1=2, pred−2,1521619121 a max_id=9. **Native a Python reference mají přesně stejný trace; fills=0.** [Native důkaz](/tmp/ifj-research-20261107-a-engine-probe-native.json), [Python důkaz](/tmp/ifj-research-20261107-a-engine-probe-python.json). Nejde o ekonomický R2 run.

Reprodukce z hlavního repo rootu, bez změny repo souborů:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/ifj-research-20261107-a-counterexamples.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/ifj-research-20261107-a-engine-probe.py
QMINERS_PYTHON=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/ifj-research-20261107-a-engine-probe.py
```

Native import byl předem ověřen. Žádný build, ekonomický benchmark, dlouhý replay, server write nebo submission nebyl spuštěn. Reportované PnL pochází z existujících receipts; vlastní nová měření jsou pouze syntetická sémantika a parity.

**Literatura jen k rozlišujícím mezerám**

[Huang, Lehalle, Rosenbaum — The queue-reactive model](https://arxiv.org/abs/1312.0563) modeluje intenzity order-book událostí podmíněné stavem knihy. Podporuje potřebu rozlišovat stavy a cenzorování; neříká, že další prostý intensity gate vydělá. Na tomto trhu ho již Padiase rodina zkoušela. [Ross, Gordon, Bagnell — A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning](https://proceedings.mlr.press/v15/ross11a.html) řeší změnu distribuce navštívených stavů vlastní sekvenční policy. Vazba na market-only versus own-policy fit je zde **moje inference**, nikoli finanční výsledek paperu ani návrh slepě implementovat DAgger.

**Co předávám jako jisté a co zbývá**

Jisté: 179431 live outcome; 175644 přesně spojené se source; negativní A/B/C, FIFO i konkrétní IFJ expanding měření už existují; původní OLS0,5s zůstává fixed; legal depth reveal umí falešně vytvořit insert a watermark regresi; staré order price informace přežívají zmizení do expiry. Nevyřešené: source identity179431, server evaluator build, přesná F1 fit recipe, četnost a ekonomická hodnota lifecycle kohort, stabilita na jiné pásce. **Nejprve měřit tyto kohorty, potom utratit výpočet za nejvýše tři odlišné ablace. Žádné nové PnL ani +30k tento audit netvrdí.**
