# R2: původ a život insertové informace

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r2-20261107-222100z-insert-information / 2 |
| Člen / model / effort | Dominik Huml / gpt-6.1-sol / xhigh |
| Výzkumné podklady | Tři nezávislí výzkumníci gpt-6-astra / high; původní atribuce jejich reportů zůstává zachovaná. |
| Větev | `experiments/r2-20261107-222100z-insert-information` |
| Registrace | 2026-11-07 22:21 UTC, před novou tržní diagnostikou a ekonomickým měřením |
| Parent | IFJ, IFJ stack, audity všech vláken a experimentálních rodin |
| Připnutý source | `9b01a9f9f2da765a894c54b5a83258ef05a3d9ba:experiments/r2-20261107-221000z-ifj-stack/uploads/jk2-fk07-cf.py` |
| Baseline SHA-256 | `e565e9d8ccb16e92570a00191f70e2301bbae8c2a50e20b40652ef2eba538bd3` |
| Historická baseline | WF 179431, foldy 33970/54490/42430/23804/24737, penalty250; souvislý full468065.05. Nově přeměřit před porovnáním. |
| Vedlejší reference | jk2-fk07 WF177456 / full481670.05; pořadí full a WF se liší. |

## 1. Hypotéza

Pokud veřejně pozorovatelný původ a další život cenové zprávy mění její predikční význam, malá reziduální korekce IFJ podle těchto stavů zlepší PnL při stejné exekuci. Samotné zmizení není důkaz cancelu a automatické odstranění staré informace není předpokladem experimentu.

Zdrojové/syntetické důkazy již před registrací: IFJ nerozlišuje hlubší insert po přežití a zmizení; platný depth reveal může v obou enginech vytvořit falešně nový insert; watermark může po ID10/9 skončit na9. Tyto důkazy neprokazují četnost ani ekonomickou chybu na R2.

- Data: R2 SHA256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Nová feature diagnostika nejprve pouze prefix `[67,1350000000)`us. Celá veřejná páska je historicky exponovaná; žádný nový holdout ani competition submission.
- Cíl: zachovat původní fixed15-feature forecast a přidat pouze korekci z pozorovatelného lifecycle/původu. Target pro fit zůstává `mid(t+500ms)-mid(t)`; informace po5ms je samostatná diagnostika. Veškeré labely končí před příslušným fit cutoffem.
- První test: no-action recorder, veřejný snapshot a maker trade ID. Měřit kohorty first-visible uvnitř předchozího view versus reveal/nejisté; visible/confirmed-filled/inside-view-disappeared/censored. Nezaměňovat neviditelnost s cancellem. Pravý CSV insert time smí být jen diagnostický ground truth, nikoli runtime feature.
- Nejvýše tři předem určené enabled kandidáty: lifecycle residual; původ/reveal residual; obě skupiny. Žádný parametrický sweep. Oba reziduály se odregresují vůči původním15features a konstantě na stejném prefixu, aby korekce nebyla pouhým dalším intercept/refit trikem. Jedna ridge penalizace0.001 na standardizované residual features, bez ladění podle scored foldů.
- Levný předběžný gate: fit do900/1050/1200s, forward následujících150s; nejméně2/3 nižší SSE, včetně posledního bloku, než identický původní forecast. Nepůjde-li rozlišit veřejný stav, nebude nový predictor fitován. Slabý výsledek se archivuje bez TTL/regularization gridu.
- Ekonomika výhradně autorizovaným vzdáleným runnerem:5 expanding train folds, initial0.375, fixed artefakt dostupný před prvním scored oknem; stejný source/settings/fit contract pro fresh baseline a kandidáty. Součet resetovaných foldů není full-tape PnL.
- Úspěch cíle pouze naměřené delta>=30000 proti fresh179431baseline, >=4/5 paired wins, penalty<=baseline+250, max sampledDD<=1.10baseline. Menší komponenta: >=2% a stejné fold/risk brány; menší gain není splnění30k. Všechny enabled varianty<=baseline nebo žádná>=3foldwins znamená stop rodiny.

## 2. Mechanismus a ověření

Navržený, zatím neověřený na tržních datech. Zachovat všechny původní feature a policy větve, včetně původního count confidence. Nové údaje sledují jen nedávno přijaté insertové příspěvky. Nové záporné tvrzení o jejich hodnotě nesmí být zabudováno do detektoru před měřením.

Feature-verification: L0 skutečný callback/matching kontrakt; L1 příklady a prefix/metamorphic checks; sled expiry100/500ms, částečný/plný fill, návrat do view a přesná20tick hranice. Disabled musí dát stejné prediction/order traces; no-action recorder musí mít nulové send/cancel/modify, nejen nulové fills. Syntetické engine důkazy ověřit v native i odděleném Python procesu. Ekonomické závěry jen z reálného runner výsledku, nikoli z lepšího SSE.

## 3. Skutečné výsledky a rozhodnutí

**Rozhodnutí: archive této implementace podle předem zapsaného gate.** Nové ekonomické běhy: 0; nové ekonomické PnL není změřené. První no-action diagnostika četla pouze prefix do1350s; žádná scored-fold ani full data.

[diagnostic.json](diagnostic.json): 25459 zaznamenaných řádků, 24310 fit rows s konzervativním cutoffem u poslední zaznamenané změny midu. Všech 240454 původně přijatých insertových zpráv mělo CSV insert time rovný callback time; 62 patřilo k veřejně nejistému původu. Nula false-fresh v tomto prefixu vyvrací význam detector opravy zde, nikoli na celé R2 nebo jiné pásce. Lifecycle stále rozlišuje další osud opravdového insertu.

| Korekce | Relativní změna MSE: 900–1050s / 1050–1200s / 1200–1350s | Gate |
| --- | --- | --- |
| Lifecycle | -0.377% / -0.677% / +0.176% | fail: jen1/3 lepší |
| Původ | -1.112% / +6.499% / -0.747% | fail: poslední blok horší |
| Obě | -1.625% / +6.343% / -0.845% | fail: poslední blok horší |

Znaménko plus znamená nižší chybu. Tři vnitřní bloky jsou diagnostika residualu vůči původnímu fixed forecastu fitnutému na celém původním1350s prefixu; nejsou samostatnou kauzální ekonomickou validací původní baseline. Jejich selhání opravňuje zastavit tuto implementaci, nikoli vyvrátit veškerou možnou lifecycle informaci.

Šest cílených testů prošlo. Parent zopakoval syntetické důkazy A/B/C včetně obou enginů. No-action recorder měl nulové send/cancel/modify pokusy (každý by vyvolal chybu), fills, volume i PnL. Runtime source zachycen v commitu c36b19de; baseline source je přesný179431stack. Žádný nový kandidát není promoted.

Následující odlišná hypotéza: přecentrovaná cenová kotva; dostane samostatnou registraci, nebude přepsána jako dodatečné pokračování úspěchu tohoto pokusu.

| UTC / pokus | Člen / model / effort | Co a proč | Skutečný výsledek |
| --- | --- | --- | --- |
| 22:21 registrace | Dominik Huml / gpt-6.1-sol / xhigh | První odlišný test po třech Astra/high auditech; současný serverový leader ověřen i source na novějším main | not run |

| 22:26 prefix diagnostic | Dominik Huml / gpt-6.1-sol / xhigh | Lifecycle, origin a combined residuals, bez objednávek | všechny3 gate fail; archive, žádné serverové varianty |
