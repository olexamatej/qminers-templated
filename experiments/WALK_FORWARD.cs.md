# Jak hodnotit nové experimenty

Výchozí evaluátor je `expanding-walk-forward-v1`. Pro nového kandidáta spusť:

```bash
uv run python experiment.py run --config experiments/configs/<candidate>.json
uv run python experiment.py compare <candidate-run> --baseline <baseline-run>
```

Příkaz zmrazí zdroje a plán před měřením. Použije pouze zamčený segment `train`: prvních 37,5 % času pro první fit, zbytek rozdělí na pět navazujících hodnocených oken. Před každým oknem se trénovací prefix rozšíří. Validation, check ani test se automaticky neotevírají. Tento výběr zachovává existující rezervy; historická HB5 studie měla jiný, výslovně autorizovaný rozsah.

Každý fold má nový účet a strategii, market kniha a FIFO se rekonstruují z prefixu. Online stav vzniká znovu v daném okně. Nejde o souvislý účet s živým přepínáním koeficientů. Takový další protokol musí mít vlastní identitu a společné baseline.

## Volitelné metody nad stejným evaluátorem

Expanding zůstává výchozí beze změny. Přepínač `--training-method rolling` používá stejná validační okna a pevnou délku trénování; `--training-method purged-kfold` dělí pouze zamčený train segment a smí trénovat také z budoucích bloků. Je to doplňková diagnostika, nikoli forward-only odhad. Každá metoda má samostatnou identitu protokolu a oddělený dashboard segment. [Společný návod](TRAINING.cs.md) ukazuje `--plan-only`, embargo, délku rolling okna a použití pro jiné strategie. Historické výsledky se kvůli této nadstavbě znovu nespouštějí.

## Rychlé série kandidátů

Zaregistrované kandidáty lze vyhodnotit souběžně na výchozích pěti expanding foldech:

```bash
uv run python experiment.py batch --workers 4 --config experiments/configs/moje-serie-*.json
```

Výchozí počet workerů je 2. Každý kandidát má vlastní proces, účet, seed, zdrojový snapshot a centrální záznam. Batch nastavuje jeden fold na kandidáta, aby se počet kandidátů nenásobil počtem souběžných foldů. Samostatný `run` dál používá paralelní foldy řízené přes `QMINERS_FOLD_JOBS`. Timeout platí pro celou evaluaci jednoho kandidáta. Výstup obsahuje všechny výsledky a chyby; selhání jednoho kandidáta nezruší ostatní. Pokud některý kandidát selže, příkaz vrátí nenulový exit code. Batch používá pouze train a neotevírá validation ani test.

HB25 features a foldové fity se automaticky sdílejí mezi kompatibilními běhy a worktrees stejného uživatele. Změna obchodního parametru je znovu nevytváří. Klíče zahrnují příslušné zdroje, prostředí, toolchain, hash datasetu a konec dostupného prefixu. Fit navíc zahrnuje přesný fold. Změna těchto vstupů vytvoří nový klíč. Hotové artefakty se kontrolují podle hashů; poškozená cache se sestaví znovu. Souběžní zapisovači stejného klíče čekají na jediný kompletní výsledek.

Trénovací cache standardně leží v systémovém dočasném adresáři pod `qminers-experiment-cache-<uid>`. Cestu lze změnit přes `QMINERS_CACHE_DIR`. Nastavení `QMINERS_CACHE=0` vypne cache features a fitů. Native build dál používá existující cache v `build_native.py`, řízenou přes `QMINERS_NATIVE_CACHE`; hodnota `off` vypne její používání. Trénovací cache nemaže starší klíče automaticky. Její odstranění mezi běhy neodstraní záznamy experimentů.

Záznam `performance.json` a pole `performance` v `outcome.json` obsahují doby přípravy a stavy trénovací cache `hit`, `miss` nebo `disabled`. `backend`, `prepare` a `folds_wall` měří skutečně uplynulý čas. `fit` a `replay` jsou součty časů jednotlivých foldů, které při souběhu mohou přesáhnout `folds_wall`. Původní `evaluation_result.json` i ekonomické foldové artefakty si zachovávají svůj formát. První běh nových vstupů stále platí jejich přípravu. Replay a obchodní stav se mezi kandidáty nesdílejí. Po změně runneru zaregistruj nové kandidáty se současnými zdroji; původní zmrazené konfigurace a běhy nepřepisuj.

## Fit modelu

`--fit auto` rozpozná přesnou existující HB25 implementaci v HB1, G, V a HB5. Převezme feature extraction a OLS z dokončené HB5 CV studie, fituje de-meaned target a před každým oknem nahradí jen `COEF` a `INTERCEPT`. Parametry obchodování zůstanou zmrazené. Všechny feature/label informační intervaly musejí ležet uvnitř trénovacího prefixu; zaznamenává se i delší závislost posledního cenového pohybu. Změna `_features` vyžaduje odpovídající a ověřenou změnu trénovacího adaptéru.

Politiky bez deklarovaného HB modelu se hodnotí jako `fixed`, bez tvrzení o train-only fitu koeficientů. U jiných naučených modelů je potřeba implementovat fit adaptér. Pro výslovně zmrazený model lze použít `--fit fixed --model-available-us <čas>`, pokud byl celý artefakt dostupný před prvním hodnoceným oknem. Tento údaj je prohlášení výzkumníka, nikoli automatický důkaz původu modelu. Samotné rozdělení replaye neodstraní budoucnost z dříve natrénovaných vah.

Počet oken a počáteční podíl lze před měřením změnit přes `--folds` a `--initial-train-fraction`. Jiný plán vyžaduje přeměření baseline. Neměň jej podle právě získaného výsledku.

## Porovnání a historie

`compare` kontroluje verzi protokolu, přesný plán, data, prostředí, engine settings, zdroje evaluátoru a account policy. Ukazuje součet PnL resetovaných účtů, PnL/s, nejhorší fold, pokuty a párové rozdíly v jednotlivých oknech. Součet není PnL jednoho souvislého účtu. Největší fold drawdown není drawdown fiktivní spojené křivky.

Staré záznamy bez pole `evaluation` zůstávají `legacy-single-window-v1` při čtení. Jejich JSON ani původní výsledky se nepřepisují. Starý full replay, původní k-fold a nový walk-forward nepatří do jednoho pořadí. Klíčové modely mají nový společný [baseline experiment](r1-20261107-175800z-walk-forward-baselines/README.md).

Explicitní původní replay je nadále dostupný:

```bash
uv run python experiment.py run --config <candidate.json> --split train --legacy-replay
uv run python experiment.py run --from <train-run> --split validation
```

To je cesta pro historickou reprodukci nebo samostatné potvrzení zmrazeného artefaktu. Walk-forward batch nelze předat jako jeden fitted model do `--from` nebo `final`: nejdřív zmraz a zaregistruj vybranou konkrétní strategii s finálními vahami. Původní final-opening pravidla zůstávají v platnosti.

## Záznamy a diagnostika

Všechno patří do `experiments/runs/<run>/`: společný `request.json`, jediný frozen `source/`, celkový `outcome.json` a `folds/<n>/` s requestem, fitem, výsledkem, metadaty a PnL křivkou. Velké trénovací arrays a stdout/stderr jsou v ignorovaných logs. Selhání libovolného foldu znamená selhání celého batch; dokončená okna se neztrácejí, ale nehodnotí se jako kompletní výsledek.

Native backend se sestaví jednou ze zachycených zdrojů. Celý batch má nejvýš 900 sekund a numerické knihovny jeden thread. Pro souběžné experimenty koordinuj počet procesů podle dostupné kapacity stroje.

Dashboard odděluje nové záznamy do `walk-forward`, aby se nemíchaly s původním train leaderboardem. Samostatné křivky jsou v jednotlivých foldech; nejsou vydávány za jednu souvislou obchodní historii. Plné fill logy a post-fill markouty tento rychlý evaluátor nesbírá. Pro takovou diagnostiku proveď samostatný zmrazený replay s plnými logy.

Walk-forward řeší čas fitu, nikoli předchozí výběr politiky na stejných datech. Všechny varianty, včetně neúspěšných, započítej do tuning budgetu. Public Round 1 a Round 2 jsou prozkoumaná vývojová evidence a jsou archivované. Nové experimenty a baseline spouštěj na Round 3 (`experiment.py new <id> --dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`); čísla z walk-forwardu různých kol se nesčítají ani neřadí do jednoho pořadí.

Volitelné `--observe-execution` přidá do každého foldu `execution.json`: počty submit/cancel/modify, private statusů, matchů a lotů, ordered SHA-256 obou streamů a run/fold/source identitu. Observer nemění standalone strategii ani veřejný callback. Není to plný fill log; markout/queue/races zůstávají unavailable. `metadata.json` uvádí wall time samotného replaye a process peak RSS v KiB na Linuxu (může zahrnovat dřívější práci workeru). Vypnutí observeru je default; legacy replay tento flag nepřijímá.

`--observe-forecast` je samostatná HB8 diagnostika (25+105 feature kontrakt): `forecast.json` obsahuje causal sampled prediction moments, matured 1.005s labels, tail calibration, expert gates a takes/h po foldech a dostupných 300s blocích. Nemění váhy ani obchodní politiku; bez flagu je vypnutá. Nepodporovaný model odmítne.

### Complete HB8 fit

Explicit `--fit hb8-ols-v1` refits the audited 25+105 R/U stack, using actual online features and an expanding prefix only. It is not the historical HB8 training recipe. Sampling is 50ms, label is mid(t+1.005s)-mid(t+5ms); full-prefix feature information and label endpoints pass Fold.training_mask. Raw-unit least squares rcond=1e-8 fits base/U intercepts and spread-specific zero-intercept R alternatives; the complete artifact is archived per fold. U_MIX stays .5 and gate/execution stay unchanged. Sparse R subsets (<=25 rows) explicitly retain historical R weights. No rolling/purged fit support; `auto` does not silently choose this new recipe. See the Zx5 report for preregistered details.

`hb8-flow-ewma-v1` uses the same complete fit with the separately verified Zx7 flow-scale feature contract. It normalizes only six unbounded log volume/count terms; all bounded terms are preserved. Each feature's RMS uses half-life120s, floor1 and a fixed unit prior reset at each score start; fits never reuse historical weights on transformed inputs.

`hb8-winsor-v1` changes only the prefix fit target to clip(raw_label,-4.5,4.5) before demeaning. It uses original HB8 inputs, not rejected Zx7 normalization. Raw labels remain available; fits record clipping counts and both raw/fit-target errors, score metrics use unclipped labels. Execution observer schema3 adds net 1s fill markout by submission type with explicit missing/EOF counts; LIMIT is not necessarily passive liquidity.
