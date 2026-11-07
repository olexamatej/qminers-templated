# Výzkumný dashboard

Dashboard jen čte uložené registry, ověřené research artefakty a hashované logy. Nespouští experimenty, nečte raw pásku a nic nezapisuje do evidence.

Ze svého checkoutu:

```bash
PYTHONPATH="$PWD" /home/dev/projects/personal/qminers-templated/.venv/bin/python -m dashboard --port 8051
```

Otevři `http://127.0.0.1:8051`. V instalovaném balíku funguje také `research-dashboard`. Parametry: `--root <checkout>`, opakované `--logs-root <adresář běhů>`, `--baseline <run-id>`, `--port` (8051), `--debug` (výchozí vypnuto). Server naslouchá pouze na 127.0.0.1. Instalace do sdíleného venv není nutná.

Základní rozsah po UI cleanupu je záměrně menší než historický [návrh UI/UX](UI-UX.cs.md): dvě záložky, jedna tabulka nebo jeden detail, jeden cenový graf. Dataset a split jsou nahoře. Baseline se nikdy neodhaduje: výchozí je běh připnutý pro daný dataset a split v [`experiments/baselines.json`](../../experiments/baselines.json) (`{dataset: {split: run_id}}`), jinak ji vybereš v Experimentech. Připínáme nejlepší strategii, kterou bychom dnes poslali (nyní `strategies/inventory_market_maker.py` na Round 1 train), takže kladné Δ znamená „nahradilo by submission“. Ukázková strategie organizátorů (`trend_follower.py`) platí spread na každém obchodu a porazí ji téměř cokoliv, takže by Δ nic neříkalo. Při změně šampiona uprav jeden řádek. Baseline je v grafu i tabulce **jasně oranžová** a přepínač „Zobrazit“ ji vypne včetně Δ (`ref=off` v URL). Bez baseline není Δ ani pořadí podle PnL. Tabulka obsahuje strategii/variantu, PnL, případný rozdíl vůči baseline, stav a penalizaci. Chyby a nedokončené pokusy jsou ve sbalené části pod tabulkou. Test je serverově zamčený do ověření opening, request payloadu a final authorization; přímá URL zámek neobchází. Ani otevřený final nemá leaderboard.

Klik na běh nahradí tabulku jedním detailem s jediným PnL grafem kandidát/baseline a uloženým závěrem. Esc nebo „Zpět na výsledky“ vrátí tabulku. Nenulová penalizace a chyba zůstávají viditelné. Celé metriky, srovnatelnost prostředí, hashe, Git, runtime a logy jsou v „Podrobnosti běhu“. Hypotézy/reporty i původ datasetu mají vlastní sbalené podrobnosti pod hlavním obsahem.

Trh má jediný velký cenový graf: výchozí **60s svíčky**, přepínač **Linie / Svíčky** a interval **30 s / 60 s / 5 min**. Malý trvalý popisek připomíná, že jde o **OHLC ze sekundových vzorků mid, nikoli plné trade OHLC**. Chybějící vzorky nejsou nuly. Časová osa používá min:ss, cena ticks. Zoom funguje běžnou Plotly interakcí a uloží hranice do URL; „Celý rozsah“ vrátí celý zvolený split. Změna splitu zruší předchozí zoom. Výchozí graf nemá značky obchodů ani splitové pásy. Volitelný overlay a číselné hranice v µs jsou v „Pokročilé volby“. „Obchody na trhu“ v detailu otevře overlay vybraného běhu. „Načíst znovu“ načte aktuální soubory; polling neběží.

Hloubka, spread a imbalance už nemají samostatné grafy na hlavní stránce. Základní číselné diagnostiky jsou ve sbalených „Podrobnosti trhu“; ověřený datový mechanismus zůstává zachován. Hloubka do 20 ticků používá `bid_visible/ask_visible`, celá kniha `bid_total/ask_total`, imbalance pouze množství na nejlepší ceně `bid_q/ask_q`. Grid neobsahuje časovou řadu obchodního objemu. Dataset Round 1 (`362e8208…`) nemá registrovaný market artefakt: UI to oznámí bez čtení raw dat. Candle demo používá původní dataset `dd4e00e2…`.

Poslední bod PnL na čase posledního market eventu obsahuje final_pnl **včetně EOF doběhu**. Je to syntetické přiřazení pro shodu vzorků, nikoli čistě kauzální stav v tomto čase. Fills mohou doběhnout až do `actual_end_us`. Řezová změna používá poslední uložený vzorek ≤ každá hranice, bez interpolace; bez vzorku před hranicí chybí. Detail kreslí uloženou křivku kandidáta nad širší oranžovou křivkou baseline ze stejného datasetu a splitu, bez interpolovaného rozdílového panelu. Nesrovnatelná baseline (jiný simulátor, Python, …) je v legendě označená a Δ se pro ni nepočítá. Chybí-li lokální log baseline, detail to oznámí.

Rozdílný zdroj simulátoru (Python vs. native replay) a jiná patch verze Pythonu jsou jen varování („podmíněné Δ“), ne blokace: na Round 1 dávají běhy téže strategie bajtově shodné `pnl.csv`/`fills.csv` napříč Python 3.13.9/3.13.15/3.13.18 i oběma enginy (např. `e23134dc6c55` vs `0a0eb06d4931`). Jiná minor verze Pythonu, dataset, segment, risk nastavení a vědecké balíky zůstávají tvrdé.

Křivky dostupných dokončených běhů jsou commitnuté v [`experiments/baseline-curves/`](../../experiments/baseline-curves/): `pnl.csv` a `fills.csv` pro každý run ID. Dashboard je načítá před lokálními logy, takže grafy kandidátů i baseline fungují po klonování bez `logs/`. CSV jsou přesné kopie původních dat se SHA-256 z `outcome.json`; původní logy se nemažou. [Manifest](../../experiments/baseline-curves/manifest.json) uvádí pokryté běhy i historické běhy bez dostupných dat. Všech 76 dokončených kanonických tradingových běhů TRAIN/EVAL je pokryto.

Po nových bězích zachovej jejich křivky příkazem `python -m dashboard.export_curves`; pro jiné umístění logů přidej `--logs-root /cesta/k/logs`. Export čte pouze dokončené train/validation běhy, ověřuje původní hashe a nic znovu nesimuluje. Pak commitni změny v `experiments/baseline-curves/`.

Lokální logy dashboard hledá ve svém `logs/experiments/<run>`, v omezené absolutní cestě původního workeru a v `--logs-root`. Přijme je jen při shodě SHA-256 s outcome. Chybějící nebo poškozené logy neodstraní výsledné metriky. Symlinky, traversal, nekonečná čísla a nadlimitní soubory se odmítají.

Ověření:

```bash
PYTHONPATH="$PWD" /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s tests -p 'test_dashboard_*.py' -v
```

Testy A1–A12 pokrývají bezpečné načítání, explicitní baseline, srovnatelnost uložených prostředí, řezy, hash corruption, legitimní EOF fills, zámek testu přes HTTP callbacky, čtení bez zápisů a uložené smoke běhy + 5 750 bodů. UI testy navíc ověřují zkrácenou tabulku, sbalené chyby, ovladače podle záložky, jedinou cenovou osu, přepínání linie/svíček a viditelnou penalizaci. Browser smoke a screenshoty se drží mimo repository. Aktuální rozsah ověření je desktop; mobil není součástí tohoto cleanupu.
