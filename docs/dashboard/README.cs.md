# Výzkumný dashboard

Dashboard jen čte uložené registry, ověřené research artefakty a hashované logy. Nespouští experimenty, nečte raw pásku a nic nezapisuje do evidence.

Ze svého checkoutu:

```bash
PYTHONPATH="$PWD" /home/dev/projects/personal/qminers-templated/.venv/bin/python -m dashboard --port 8051
```

Otevři `http://127.0.0.1:8051`. V instalovaném balíku funguje také `research-dashboard`. Parametry: `--root <checkout>`, opakované `--logs-root <adresář běhů>`, `--baseline <run-id>`, `--port` (8051), `--debug` (výchozí vypnuto). Server naslouchá pouze na 127.0.0.1. Instalace do sdíleného venv není nutná.

„Upravit kontext“ otevře dataset, split, explicitní baseline, detail/overlay a časový řez v absolutních mikrosekundách. Kontext navigace je v URL; baseline se nikdy neodhaduje. Tabulka neřadí napříč splity a bez baseline nemá pořadí podle PnL. Test je serverově zamčený do ověření opening, request payloadu a final authorization. Ani otevřený final nemá leaderboard.

Klik na běh otevře detail, Esc ho zavře. „Ukázat na trhu“ přenese běh jako overlay a nastaví jeho segment. V grafu trhu lze zoomovat; zoom zapíše řez do URL. Na mobilu lze použít číselné hranice, celý split nebo čtvrtinu řezu. „Načíst znovu“ načte aktuální soubory; automatický polling neběží.

Trh nabízí mid/bid/ask a candle buckety **30 s / 60 s / 5 min**. Jde o **OHLC ze sekundových vzorků mid, nikoli všech tržních trade eventů**. Chybějící vzorky nejsou nuly. Hloubka do 20 ticků používá `bid_visible/ask_visible`, celá kniha `bid_total/ask_total`, imbalance pouze množství na nejlepší ceně `bid_q/ask_q`. Grid neobsahuje časovou řadu obchodního objemu.

Poslední bod PnL na čase posledního market eventu obsahuje final_pnl **včetně EOF doběhu**. Je to syntetické přiřazení pro shodu vzorků, nikoli čistě kauzální stav v tomto čase. Fills mohou doběhnout až do `actual_end_us`. Řezová změna používá poslední uložený vzorek ≤ každá hranice, bez interpolace; bez vzorku před hranicí chybí. Rozdíl křivek se počítá jen na shodných časech.

Lokální logy dashboard hledá ve svém `logs/experiments/<run>`, v omezené absolutní cestě původního workeru a v `--logs-root`. Přijme je jen při shodě SHA-256 s outcome. Chybějící nebo poškozené logy neodstraní výsledné metriky. Symlinky, traversal, nekonečná čísla a nadlimitní soubory se odmítají.

Ověření:

```bash
PYTHONPATH="$PWD" /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s tests -p 'test_dashboard_*.py' -v
```

Testy A1–A12 pokrývají bezpečné načítání, explicitní baseline, srovnatelnost uložených prostředí, řezy, hash corruption, legitimní EOF fills, zámek testu přes HTTP callbacky, čtení bez zápisů a skutečné 3 běhy + 5 750 bodů. Browser smoke a screenshoty se drží mimo repository. Přesné desktop/mobile výsledky předává implementační worker při handoffu.

Návrh: [UI/UX](UI-UX.cs.md). Při rozporu platí opravy zadání popsané výše (EOF, top-price imbalance, science presence/null, ověřená final autorizace a bezpečný loader místo neomezeného `Store.list_runs`).
