# Režim trhu v R2 train po WF foldech

## Souhrn

| Okno | Čas s trailing 10 s Σ abs(Δmid) > 21 | Medián trailing 10 s Σ abs(Δmid) (ticks) | Spread = 1 | Agresivní objem (loty/s) | abs(mid konec − mid začátek) / range (ticks) | ACF lag-1 změn midu po 1 s | HB5 refit PnL | TSL0 refit PnL | TSL0 + VOL21 refit PnL | Δ VOL21 − TSL0 refit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Prefix | 18.70% | 15.0 | 89.27% | 1,107.4 | 140.5 / 150.5 | +0.1134 | — | — | — | — |
| F1 | 14.83% | 15.0 | 88.69% | 1,156.2 | 53.0 / 113.5 | −0.0978 | +18,840 | +18,230 | +21,907 | **+3,677** |
| F2 | 42.48% | 18.0 | 76.18% | 1,181.8 | 28.0 / 107.0 | −0.0052 | −32,968 | −16,090 | +11,496 | **+27,586** |
| F3 | 23.09% | 15.0 | 86.19% | 1,139.5 | 28.0 / 115.0 | −0.1496 | −8,679 | +547 | +13,922 | **+13,375** |
| F4 | 12.85% | 14.0 | 91.55% | 1,095.6 | 18.0 / 64.0 | −0.0086 | +13,766 | +11,446 | +9,823 | **−1,623** |
| F5 | 13.24% | 15.5 | 91.41% | 1,160.6 | 5.0 / 75.0 | +0.0307 | +19,036 | +17,365 | +18,123 | **+758** |

## Hypotéza, mechanismus a výsledek

- **Hypotéza:** podíl času s trailing 10s pohybem nad 21 souvisí s relativním přínosem VOL21 vůči TSL0.
- **Možný mechanismus:** vysoký podíl rychlých pohybů může zvýšit počet situací, kde VOL21 mění expozici vůči TSL0. Market-only výpočet neobsahuje obchodní akce politik, proto tento mechanismus netestuje a nepovažuje ho za potvrzený.
- **Výsledek:** Pearsonova korelace statistiky 1 s Δ VOL21 − TSL0 refit přes F1–F5 je **r = 0.985** (`n = 5`). Je to popisná asociace; netestoval jsem významnost ani z ní nevyvozuji kauzalitu. Největší část vztahu tvoří F2 a F3: vyšší podíl času nad prahem 21 doprovází větší kladnou změnu PnL VOL21 vůči TSL0. F4 má při nízké volatilitě zápornou Δ, F5 při podobně nízké volatilitě malou kladnou Δ. Statistika 1 tedy dobře řadí relativní výsledek v těchto pěti bodech, ale sama nevysvětluje celý výsledek: ve F2 například HB5 i TSL0 prodělaly, zatímco VOL21 skončila v plusu.

Ostatní popisy ukazují F2 jako nejživější úsek: 42.48 % času nad prahem, nejvyšší vážený medián a nejnižší podíl spreadu 1. F4 a F5 měly nízký podíl nad prahem a přibližně 91 % času spread 1. Lag-1 autokorelace 1s změn ve foldových oknech je malá (−0.150 až +0.031), takže v těchto datech sama nenabízí srovnatelně výrazné oddělení výsledků.

Historické fixed-run hodnoty se do aktuální tabulky ani korelace nemíchají. Původní fixed Δ v pořadí F1–F5: `[+2,025, +12,404, +10,110, +361, −2,410]`.

## Metoda a hranice

- Vstup: `L/data/round2.csv`, SHA-256 poskytnutý zadáním: `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Replay měl `end_us=3600000000` (exclusive); nepoužil callback ani událost s časem na či za touto hranicí.
- Byl použit pouze market-only observer bez strategie a bez uživatelských příkazů. Nativní backend zaznamenal 1,313,134 callback řádků. První validní oboustranný book v prefixu začíná v 23,793 µs, proto časové podíly a medián prefixu váží 1,349,976,248 µs platného callback pokrytí; dalších 23,726 µs nemá midpoint a není ve jmenovateli.
- Midpoint a spread callbacku platí do dalšího validního callbacku. Statistika 1 používá trailing 10s součet absolutních změn midpointu a přísný práh `> 21`; statistiky 1–3 a mid rozsah jsou vážené dobou platnosti callback stavu. Medián je časově vážený. Agresivní objem je součet buy a sell agresivních lotů z callbacků v okně, dělený dobou expozice.
- Pohyb midu je absolutní rozdíl posledního a prvního midpointu s platným stavem v okně; range je maximum minus minimum těchto midpointů. ACF je Pearsonova korelace sousedních, stejně dlouhých 1s změn, vzorkovaných od začátku okna; prefix začíná od prvního validního midpointu.
- PnL hodnoty jsou refit běhy R2 dodané v zadání. Strategie se při této analýze nespouštěly. Korelace porovnává pouze pět foldových hodnot statistiky 1 a Δ refit PnL.
- První replay skončil při postprocessingu chybou kontroly plného pokrytí; nic tehdy nebylo uloženo. Po opravě jmenovatele proběhl jeden autorizovaný opakovaný replay, který uložil callback cache do `/tmp` a souhrn po každém okně do `summary.json`. Další výpočet ACF běžel pouze nad uloženou cache.

## Artefakty

- `summary.json` — plná nezaokrouhlená tabulka, PnL, okna, zdrojový hash a korelace.
- `analyze_regimes.py` — observer a výpočet; `--cache <path>` obnoví výpočet bez replaye.
- Výzkumník: Dominik Huml / gpt-6-luna / xhigh.
