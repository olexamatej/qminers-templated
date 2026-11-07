# r1-20261107-130600z-queue-mm — Market maker využívající celé pásmo pozice a pořadí ve frontě

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Report names a Claude agent for LufyCZ; model and effort assumed.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-130600z-queue-mm / Round 1 (vývoj i na sample_v2) / agent Claude pro LufyCZ |
| Větev | `experiments/r1-20261107-130600z-queue-mm` |
| Vytvořeno / aktualizováno | práce 11:56–13:06 UTC 7. 11. 2026; **registrováno zpětně** 13:06 UTC |
| Parent a zdroje | týmový `InventoryMarketMaker`: původní verze `5641a49c…` a pozdější verze (kopie ~12:00 UTC, logikou shodná se současným `strategies/inventory_market_maker.py`); zdrojový kód simulátoru `3414b72` |
| Baseline | [`research/baseline_imm.py`](research/baseline_imm.py) a [`research/baseline_imm_v2.py`](research/baseline_imm_v2.py), přidána jen brána `TRADE_START_US` |
| Experimentální / povýšený kód | [`strategy.py`](strategy.py), SHA-256 `ecc3087c6b9841e1ea6b4eefa577628ab1f152413f3ee6c7b85e3072a7ad1e84` / none |

Podrobný anglický report se všemi tabulkami a příkazy: [REPORT.en.md](REPORT.en.md).
Všechny pokusy (433 řádků, žádný neselhal): [research/trial_ledger.csv](research/trial_ledger.csv).

## ⚠️ Upozornění: přístup k rezervovaným datům Round 1

Práce vznikla mimo týmový workflow v repozitáři my-quant, bez znalosti [pravidel rozdělení](../ROUND1_SPLITS.cs.md).
Ta pravidla **porušila**. Podle nich se tento přístup musí oznámit před final:

| UTC | Co se spustilo | Část dat |
| --- | --- | --- |
| 12:31 | 5 konfigurací přes **celý soubor** Round 1: no-trade, původní maker, pozdější maker, queue_mm s hranou 0.4 se zapnutým i vypnutým `OVERSUB` | train + validation + **test** |
| 12:38 | 4 konfigurace: původní maker, pozdější maker, queue_mm s hranou 0.25 a 0.2 | validation |
| 12:40 | 6 běhů: no-trade, původní maker, pozdější maker, finální queue_mm při 5/10/25 ms | **test** 9600–12000 s |
| ~13:00 | 4 běhy přes **celý soubor**: finální queue_mm se zapnutým a vypnutým `OVERSUB`, týmový maker (2× stejná logika) | train + validation + **test** |

Pro tyto strategie proto test Round 1 **není neviděný**. Týmový maker (`inventory_market_maker.py`) na testu a validaci běžel také.
Validation spotřebovala 4 unikátní konfigurace z týmového limitu 12. `experiment.py final` se nepoužil
a výsledky se do registru runneru nezapisovaly.

## 1. Hypotéza

Formulováno zpětně podle průběhu práce: **Pokud každá strana kotuje celou volnou kapacitu pásma bez pokuty
(`100 − strana × pozice`), kotace se nepřesouvají kvůli hysterezi a cena se neposouvá podle pozice, pak na stejném
limitu ±100 vydělá strategie víc než týmový maker,** protože tržní limitní objednávky se rychle ruší
(medián života 0,5 s) a stojící kotace se tak sama dostane na začátek fronty.

- Predikční cíl: změna midu za 1 s z nerovnováhy objemů na nejlepších cenách; slouží jen k volbě ceny kotace.
- Kritérium úspěchu: vyšší PnL než reference na validačních oknech, pokuty prakticky nulové. Výběr parametrů pravidlem max-min poměru vůči pozdějšímu makeru na train obou pásek.
- Data: `sample_v2` (`dd4e00…`), train 0–3450 s, validation 3450–4600 s, test 4600–konec. Round 1 (`362e82…`) se stejným dělením jako tým: 0–7200, 7200–9600, 9600–konec.

## 2. Co funguje a jak

- **Velikost místo cenového skew:** každá strana drží až `100 − strana × pozice` lotů, tedy 100/100 bez pozice a 0/200 při +100. Až 5 objednávek na stranu, doplňují se po částečných fillech.
- **Cena:** férová cena = mid trhu bez vlastních objednávek + `0.096 qi + 0.296 qi³` při spreadu 1, resp. `0.521 qi − 0.222 qi³` při spreadu ≥ 2 (fit na train sample_v2). Kotuje se nejagresivnější nekřížící tick s hranou ≥ `EDGE` = 0.2 (spread 1) nebo `EDGE2` = 0.6 (spread ≥ 2). Nejvýše 1 tick dovnitř spreadu a 2 ticky za nejlepší cenou. Kotace se ruší jen při změně cílové ceny.
- **Latence:** náhradní objednávka jde ve stejném callbacku jako cancel (`OVERSUB`). Po každém fillu se zruší objednávky na stejné straně, které se už nevejdou do pásma (`FILL_GUARD`). Případný přebytek nad ±100 se hned odprodá přes IOC.
- **Co nefungovalo (v ledgeru):** cenový skew podle pozice (lineární i kubický) a skew požadované hrany vždy snížily PnL. Dále nefungovalo držení objednávek za posunutou nejlepší cenou, hystereze, 1 s momentum na Round 1 a hrana 0.4 (příliš opatrná na trhu, kde je spread 1 tick 93 % času).
- **Diagnostika:** všechny typy fillů mají kladný markout na 0,1–30 s. Pozice je 63 % času na ±100 a omezením je rychlost fillů na straně, která pozici snižuje.
- **Znovupoužitelné:** [`research/harness.py`](research/harness.py) (okna s rekonstrukcí knihy, paralelní běhy), [`sweep.py`](research/sweep.py), [`markouts.py`](research/markouts.py), [`pinned.py`](research/pinned.py), [`qmm.py`](research/qmm.py) se všemi přepínači.
- **Limity:** při latenci 25 ms stojí `OVERSUB` na testu Round 1 pokutu 2 500. Pokud by nasazená latence nebyla 5 ms, nastav `OVERSUB = False`.

## 3. Výsledky po spuštění

Oficiální engine, Python reference, 5 ms. Hlavní čísla jsou ověřená shodně na čisté kopii simulátoru z `3414b72`.

| Okno | Původní maker | Pozdější týmový maker | **queue_mm** | Pokuta queue_mm |
| --- | ---: | ---: | ---: | ---: |
| sample_v2 validation | 44 418 | 50 878 | 54 588 | 0 |
| sample_v2 test (podruhé otevřený) | 42 663 | 50 833 | 55 554 | 0 |
| Round 1 train (0–7200 s) | — | 245 851 | 274 712 | 50 |
| Round 1 validation | 57 790 | 88 384 | 91 022 | 209 |
| Round 1 test (viz upozornění) | 57 193 | 88 060 | **89 543** | 50 |
| Round 1 celý soubor (obsahuje train) | 270 076 | 422 391 | 455 359 | 309 |

Párové srovnání po blocích 287,5 s proti pozdějšímu makeru: sample_v2 validation vyhrává 4/4 bloky (t ≈ 10),
Round 1 train 25/26 (t ≈ 7), Round 1 validation jen 5/9 (t ≈ 0,7). Na Round 1 je tedy výsledek
**statisticky nerozlišitelný od týmového makera**. Na sample_v2 je queue_mm jasně lepší. Obě strategie
jsou výrazně lepší než původní maker a žádný blok nemají záporný.

Ověřeno: 11 cílených testů (životní cyklus objednávek, kapacita, fill guard, unwind, jednostranná kniha,
statická kontrola zakázaných konstrukcí, kouřový běh v enginu) prochází i se simulátorem na `origin/main`.
Kontrolní běh harnessu v tomto repozitáři na Round 1 train: 274 691.

### Závěr a rozhodnutí

- Podpořeno: plné využití pásma a stojící kotace zvyšují PnL proti původnímu makeru. Cenový skew podle pozice škodí.
- Nevíme: výkon na private datech. Test Round 1 už není neviděný (viz upozornění). Replay nemodeluje reakce ostatních obchodníků.
- Rozhodnutí: `pending`. Kandidát je na Round 1 nejméně rovnocenný týmovému makeru a na celém souboru o ~8 % lepší (in-sample). Povýšení do `strategies/` a případný submit rozhodne tým. Žádný submit nebyl proveden.

### Průběžné pokusy

| UTC | Co jsme zkusili | Výsledek |
| --- | --- | --- |
| 11:56–12:20 | sweepy s01–s10 na sample_v2 train (372 pokusů celkem včetně Round 1) | struktura s více objednávkami +24 %; cenový i hranový skew horší; plateau ~176k |
| 12:21–12:29 | validace a test sample_v2 (cp1, cp2, test) | +26 % až +34 % proti původnímu makeru |
| 12:31 | zmrazená verze přes celý Round 1 | horší než pozdější týmový maker → hrana 0.4 je na Round 1 moc opatrná |
| 12:33–12:38 | Round 1 train sweepy, joint výběr, fill guard | hrana 0.2–0.25, pokuty z `OVERSUB` téměř odstraněny |
| 12:38–12:40 | Round 1 validation a test | viz tabulka výše |
