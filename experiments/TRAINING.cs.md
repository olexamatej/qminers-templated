# Volba trénování nad experimenty

Toto je nadstavba stávajícího centrálního evaluátoru, nikoli další runner. Výchozí expanding walk-forward zůstává stejný. Metodu a parametry zvol před měřením podle hypotézy; změna podle výsledků je další výzkumný pokus. Kvůli dokumentaci nebo dostupnosti nové volby **znovu nespouštěj staré experimenty**.

| CLI metoda | Identita protokolu | Co se mění |
| --- | --- | --- |
| `expanding` (default) | `expanding-walk-forward-v1` | Tréninkový prefix se rozšiřuje před každým validačním oknem |
| `rolling` | `rolling-walk-forward-v1` | Trénink má pevnou délku a posouvá se; validační okna zůstávají stejná jako u expanding |
| `purged-kfold` | `purged-kfold-v1` | Train segment se rozdělí na souvislé validační bloky; trénink tvoří ostatní bloky s purgingem a embargem |

Purged K-fold používá i budoucí tréninkové bloky. Hodí se jako doplňkový test závislosti na intervalu, ne jako simulace chronologického nasazení. Výchozí expanding je vhodný pro kumulaci historie; rolling použij pro předem formulovanou hypotézu, že starší data škodí. Samotná vyšší PnL neopravňuje zpětně měnit evaluační plán nebo přejmenovat prozkoumaná data na holdout.

## Nejprve pouze plán

Použij existující candidate JSON; `--plan-only` čte jeho dataset ID a zamčený manifest, ale nečte tržní pásku, nefití, nespouští backtest ani nevytváří run. Nevyžaduje obnovit dataset cache. Příklad:

```bash
uv run python experiment.py run --config experiments/configs/<candidate>.json \
  --training-method rolling --folds 5 --plan-only
```

Výstup obsahuje identitu protokolu, nastavení a absolutní `training`/`validation` intervaly v mikrosekundách. Vždy jde jen o existující segment **train**. Pro aktuální Round 3 je to [0.001095,3600); u archivovaného Round 2 [0.000067,3600) a Round 1 [0.008661,7200). Historický HB5 rozsah [0,9600) se nepřebírá. Metoda nezmění manifest ani neotevře validation/test. Historická autorizace HB5 neplatí automaticky pro jiné experimenty.

Bez `--plan-only` stejný příkaz provede skutečné měření. Pro nový běh musí být kandidát registrovaný a jeho zachycené zdroje shodné se zdroji na disku. Po změně evaluátoru registruj nový candidate ID; nikdy nepřepisuj staré balíky.

```bash
# Dosavadní default: prvních 37,5 % train, pak pět validačních oken.
uv run python experiment.py run --config <candidate.json>

# Stejná validační okna, ale pouze posledních 900 s historie před každým oknem.
uv run python experiment.py run --config <candidate.json> \
  --training-method rolling --training-window-us 900000000

# Doplňkový test pěti bloků, příklad 5 ms extra embarga po obou stranách.
# Tuto hodnotu odvoď od skutečného experimentu; není univerzální doporučení.
uv run python experiment.py run --config <candidate.json> \
  --training-method purged-kfold --folds 5 --embargo-us 5000
```

Člověk bez AI asistenta uvádí `--model none --effort none --member <jméno>`; agentovi se atribuce zjišťuje stejně jako dosud. Počet foldů je 1–20, purged K-fold vyžaduje alespoň 2. `--initial-train-fraction` určuje první předěl u forward metod; purged používá rovnoměrné bloky celého train (případný zbytek mikrosekund rozděluje bez mezer). Validační okna forward metod společně pokryjí zbývající train interval. Velikost rolling tréninku musí být dostupná už před prvním oknem. Bez explicitní velikosti odpovídá délce prvního tréninku. Při embargu končí forward train o `--embargo-us` dříve, rolling má stále pevnou délku. Výchozí extra embargo je 0; nejde o tvrzení, že strategie nemá informační závislosti.

`--training-method`, `--training-window-us`, `--embargo-us` a `--plan-only` nepatří k historickému `--split` replayi. Explicitní `--split` dál reprodukuje jednotlivé původní segmenty. Full-tape replay je jiný, výslovně autorizovaný protokol a zahrnuje případná fit data.

## Fit je samostatná volba

- `--fit auto`: používá ověřený HB25 OLS adaptér pro přesně odpovídající feature kontrakt; ostatní politiky bez deklarovaného naučeného modelu jsou `fixed`.
- `--fit hb25-ols-v1`: vyžaduje původní 25-feature kontrakt i ověřený výpočet `_features`. Pro všechny tři metody mění pouze koeficienty a intercept; ostatní pravidla strategie zachová.
- `--fit fixed`: nic netrénuje. U naučeného HB modelu je nutná deklarace `--model-available-us` před prvním validačním oknem. U jiných naučených modelů musí výzkumník doložit totéž; CLI samo neurčí původ libovolných vah.

Pro jinou feature sadu nebo model implementuj a otestuj vlastní fit recept ve společném evaluátoru. Použij stejné `Fold` objekty a `training_mask(information_start, information_end)` z `experiment_tools/time_splits.py`; knihovna `make_folds(...)` generuje i jiné délky a absolutní časové počátky. Historická `folds()` bez argumentů slouží jen pro reprodukci původních 15 HB5 oken. Nepoužívej ji jako nový obecný default.

Každý příklad musí mít **celý skutečný informační interval** uvnitř jedné povolené tréninkové komponenty: feature historie včetně delších závislostí, label horizont a případný posun do aktivace objednávky. Pouhá kontrola času řádku nestačí. HB25 používá 60 s nominální historie, skutečný starší mid-change anchor a label endpoint +1.005 s; tyto hodnoty se nepřenášejí automaticky na jiné modely. Embargo je dodatečný gap k této kontrole. Scaler, feature selection, regrese, threshold tuning i syntetické transformace patří jen do train; pro fixed politiku netvrď, že došlo k fitu.

Pro purged metodu se market-only features mohou připravit až do konce train, ale žádný fit nesmí použít informace překrývající jeho validační blok. U forward metod se příprava zastaví na nejpozdějším potřebném tréninkovém konci. U všech metod kniha/FIFO vznikají z původního prefixu bez callbacků strategie. Účet, vlastní objednávky, feature a online kalibrační stav se mezi foldy resetují; embargo samo neřeší neomezenou životnost přenesených objednávek či kalibrace.

## Evidence a porovnání

Všechny metody používají `experiments/runs/<run>/request.json`, společný frozen `source/`, `folds/<n>/fit.json`, výsledky, metadata a PnL CSV, následně celkový outcome. Plán a jeho hash zachycují skutečné časové rozsahy a embargo. Pro jiný plán nebo protokol potřebuje kandidát baseline na stejném plánu; `compare` odmítá míchat metody, plány, nekompletní batch nebo legacy výsledky do jednoho pořadí. Dashboard drží `walk-forward`, `rolling-walk-forward` a `purged-kfold` v samostatných segmentech.

Selhání foldu není ziskový částečný batch. Součet PnL resetovaných foldů není zisk jednoho souvislého účtu. Při deskriptivním porovnání různých metod ukaž jednotlivé foldy, PnL/s, různé délky a pokrytí trhu; nevyvozuj statistickou nezávislost z překrývajících se tréninkových množin. Výběr metody/modelu podle této evidence je součást tuning budgetu, ne další nezávislý test.

Historické příklady bez nutnosti nového měření: [HB5 – všech 15 foldů, agregáty a limity](r1-20261107-165500z-hb5-cross-validation/COMPARISON.md), [vybraná konfigurace](r1-20261107-165500z-hb5-cross-validation/selected_configuration.json), [souvislý full replay](r1-20261107-165500z-hb5-cross-validation/FULL_REPLAY.md), [novější default walk-forward baseline](r1-20261107-175800z-walk-forward-baselines/README.md). HB5 historicky preferoval expanding před rolling; to není obecný pokyn pro jiné modely nebo data.

## Explicit historical R2 + R3 fit

`--fit hb25-r2r3-ols-v1` is an opt-in all-trades HB25 recipe for the user's
2026-11-08 historical transfer request. Candidate artifacts must contain one
`r2-hb25-history.json`: frozen QR sufficient statistics of separately extracted
R2 observations, with data hash, extraction hash, feature order and information
interval containment. It combines equal-weight historical observations with each
R3 fold's legal prefix and jointly demeans the target. Other C006 learned overlays
remain fixed. This does not authorize future archive access or open R3 holdouts.
