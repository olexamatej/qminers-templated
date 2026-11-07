# R2: zbývající cenový pohyb vůči insertové kotvě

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
| ID / kolo | r2-20261107-223000z-insert-anchor / 2 |
| Člen / model / effort | Dominik Huml / gpt-6.1-sol / xhigh |
| Větev | `experiments/r2-20261107-223000z-insert-anchor` |
| Registrace | 2026-11-07 22:30 UTC, před prvním měřením této feature |
| Parent | [insert-information](../r2-20261107-222100z-insert-information/README.md), nezávislý návrh C3 z Astra/high výzkumu |
| Baseline | frozen IFJ179431, SHA256 `e565e9d8ccb16e92570a00191f70e2301bbae8c2a50e20b40652ef2eba538bd3` |

## 1. Hypotéza

Původní IFJ drží ceny insertů relativně k midu při jejich příchodu. Pokud od té doby část implied pohybu proběhla, nové zprávy a staré zprávy se mohou chybně ocenit stejně. Přecentrování průměru absolutních cen vůči aktuálnímu midu může přidat reziduální predikční informaci, kterou pevné100ms/1s returns nenesou. To není totéž jako lifecycle nebo oprava detektoru; ty předchozím screenem neprošly.

Čtyři nové features: pro bid/ask a100/500ms průměr `(insert_price-current_mid-side_bias)`, při stejných původně přijatých insertech a původních denominátorech. Vždy jen veřejná data dostupná v callbacku. Původní features, count-confidence, maker/taker/risk policy zůstanou stejné.

- Target a fit: původní0.5s mid target, fixed original15feature forecast plus ridge residual correction po odregresování nových features vůči původním15a konstantě. λ0.001 na standardizovaných residual features. Fit jen první1350s R2train; labels končí před cutoff. Žádný grid.
- Prefix screen jako u parenta: fit do900/1050/1200s, hodnocení dalších150s, alespoň2/3 nižší MSE včetně posledního. Baseline původní koeficienty pocházejí z celého1350s prefixu, takže jde o vnitřní diagnostiku residualu, nikoli o samostatnou forward ekonomickou validaci baseline. Bez průchodu stop, žádné ekonomické kandidáty.
- Po průchodu: fresh frozen baseline, disabled control a jeden enabled kandidát na autorizovaném remote runneru, standard5 expanding folds/.375 train-only, fixed koeficienty dostupné před prvním scored foldem. Přesný source zachytit před uploadem. Žádná submission ani vývoj full API.
- Stejné rizikové brány jako parent: cíl +30000 na shodném protokolu, >=4/5 párových výher, penalty<=baseline+250 a sampledDD<=1.10baseline. Menší přínos >=2% je jen dílčí contribution. Výběr baseline zůstává179431, přestože živý server už během práce reportoval181165; proti němu se případný gain také výslovně oddělí.
- R2 hash88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Žádná nová data mimo prefix pro screening. Full je oddělený souvislý účet a není součtem foldů.

## 2. Ověření a evidence

Navržený mechanismus, dosud not run. L0 no-action replay a disabled parity; L1 cena-posun invariance nové feature, překryv s původním feature span, prefix stability a přesná expiry. Testy musejí doložit novou numerickou vlastnost, nikoli pouze existenci symbolu. Nový ekonomický výsledek pouze ze skutečných runner receipts.

## 3. Výsledky

**Rozhodnutí archive podle předem zapsané podmínky.** Anchor residual zhoršil MSE ve všech třech blocích. Relativní změny byly -0.765%, -4.077% a -2.815%; žádný ekonomický kandidát se podle plánu nespouští. Tento test nevyvrací všechny latentní cenové modely. Vyvrátil konkrétní malou lineární korekci a důvod pokračovat jejím gridem.

[diagnostic.json](diagnostic.json) zachycuje source SHA, data hash, všechny tři výsledky a koeficienty. Původních25459 feature řádků i celá mid-change stopa jsou přesně shodné s předchozí no-action diagnostikou. Fit měl24310 řádků při konzervativním cutoffu u poslední známé změny midu. Výsledky nejsou nová ekonomická PnL.

Všech9 testů obou experimentů prošlo, včetně posunu absolutní cenové hladiny, odečtení již realizovaného pohybu a přesné expiry. No-action recorder odmítá jakékoli send/cancel/modify. Source před měřením je commit324bff4a. Původní politika zůstává bez změny a nic není promoted.

| UTC | Člen / model / effort | Pokus | Výsledek |
| --- | --- | --- | --- |
| 22:30 | Dominik Huml / gpt-6.1-sol / xhigh | Samostatná registrace odlišné anchor hypotézy po fail lifecycle screen | not run |

| 22:32 | Dominik Huml / gpt-6.1-sol / xhigh | Tři předem zadané vnitřní bloky anchor residualu | 0/3 lepší; archive; nové ekonomické běhy0 |
