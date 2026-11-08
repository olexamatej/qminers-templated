# Lane G — kauzální věk touche / zánik nejlepší ceny

Dominik Huml · gpt-6.1-sol · high. Start 2026-11-08 01:18:58 UTC.

## Hypotéza a předem dané rozhodnutí

Staré a málo obnovované ordery na jedné straně touche mění očekávaný zbývající objem za 0,3–0,5 s. Jeho asymetrie přidá informaci k C003 pro horizont 0,5–1 s. Incumbent: `sprint/lane2/both-w0.5-f1.py`, train PnL 330084.76. Vstup pouze `data/round3_train.csv`; žádná validace/test.

Fit survival funkce a lineárních převodů pouze [0,1350) s. Hodnocení [1350,3600) s, vzorkování nejvýše jednou za 50 ms, target mid(t+h)−mid(t+5ms). Fit labely jsou purged: končí před 1350 s. Kaplan–Meier z naplánovaných cancelů všech G orderů v prefixu, včetně cancelů již vyplněných ID a pravého cenzorování na hranici 1350 s. Live signál má jen kauzální první výskyt ID ve veřejném snapshotu; nesmí číst budoucí cancely.

Měříme objemové podíly starších než 200/300 ms, imbalance přeživšího objemu za 300/500 ms a její rozdíl proti qi, 100ms čerstvý touch objem/počet a imbalance objemu váženého 1/(1+věk/300ms). Směr je kladný pro očekávaný růst midu. U čerstvých insertů počítáme první zpozorování rostoucích ID na aktuálním touchi.

C003 forecast rekonstruujeme bez obchodování přes stejné `_features` a `_fv_update`; zahrnuje HB25 + 0,5 FV. Reziduální corr = corr(feature, target−pred). Dále uvádíme partial corr po odstranění interceptu, pred a qi z feature; převod fit jen na prefixu. To rozliší prostou velikost touche od informace o věku.

Pokud žádný věkový signál nepřidá přibližně |0,05| reziduální OOS korelace, končíme bez replayů. Jinak předem zapíšeme nejvýše 6 konfigurací (varianty × dvě váhy) do `grid.txt`, nezměníme exekuci/risk a přijmeme pouze zlepšení obou půlek proti C003. WF dělá lead.

## Ověření

Použity skills market-experiment a feature-verification; explicitní sprintové zadání má přednost před registrací/commity/WF. Native backend ověřen `ExchangeSimulator.__module__ == 'simulator._engine_native'`. Případná implementace: bounded age dictionary jen aktuálně viditelných ID, zásobník insertů jen posledních 100 ms; vypnutý člen musí přesně reprodukovat C003. Změny pouze `sprint/laneG/` a `sprint/runs/laneG-*`, žádné commity, push ani submit.

## Výsledky

Běží výzkum; skutečná čísla doplní `research.json` a závěrečný report.

Dokončeno: gate nesplněn; viz RESULTS.cs.md, research.json a verification.json. Žádné nové replaye ani změna strategie.
