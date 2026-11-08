# Lane E: čištění HB25 vstupů C003

Dominik Huml · gpt-6.1-sol · high. Start 2026-11-08 01:15 UTC. Uživatel výslovně zvolil sprint bez registrace, commitů, pushů a WF; lead provede WF případného kandidáta. Jen Round 3 train, žádné validační/test replaye.

## Hypotéza a plán před měřením

Walls a ladder mohou zkreslovat HB25 imbalance. Při původních Round 1 koeficientech má jejich kauzální odstranění z HB25 vstupů zvýšit PnL v obou půlkách bez zvýšení penalty. Vedlejší ablace vynuluje signed flow. Grid osmi běhů včetně kontroly byl předem zmrazen v `grid.txt`.

## Mechanismus

Rodič `sprint/lane2/both-w0.5-f1.py` je byte-preserved v `parent.py`; hash rodiče, všech kandidátů, dat a uv.lock v `manifest.json`. Přesná změna mechanismu je v `mechanism.diff`. Každý kandidát je samostatný odevzdatelný soubor.

Filtruje se quantity a počet market orderů na původní raw BBO a o jeden tick za ní. Wall má aktuální quantity >= 1000 nebo >= 500. Ladder je identifikovaný kauzálně: nový order v hloubce 2–7 ticků vůči předchozí touch, stejná strana a přesně 2000 us od předchozího takového insertu. Teprve příchod druhého orderu zablokuje oba identifikované členy série. Identifikované ordery se vyřadí i když se následně dostanou na touch. Stav identifikace se udržuje jen pro aktuálně viditelné ordery; order opustivší snapshot a vracející se později není znovu identifikován, stejně jako aproximace insert detekce u rodičovského FV.

Čištěné vstupy ovlivní qi, qi3, qi_sp2, qi2, qid, ni, half, lbq, laq, qi_f1s. Pokud filtr odstraní celý relevantní book, nulový jmenovatel znamená neutrální imbalance 0. Raw mid/price/spread history, QMM qi, kontrola dostupné liquidity, exekuce, rizikové limity a FV zůstávají beze změny. Toková ablace vynuluje f100/f300/f1s/f3s/f10s i interakci qi_f1s; zachová v1s. State-only varianty používají poslední dokončený regular/volatile stav (kauzální zpoždění jednoho callbacku).

## Ověření

Native backend `simulator._engine_native` předem potvrzen. `check.py` a `verification.json` zaznamenávají devět cílených kontrol filtrace, kauzální identifikace, obou režimů, nulového booku, rovnosti off forecastu a přesných nulovaných tokových členů, plus statickou kontrolu povolených importů/názvů a velikosti všech osmi souborů. To není vzdálené ověření pořadatelem.

Vypnutý mechanismus reprodukuje C003: celý `pnl.csv` byte-identický, PnL 330084.76, H1 139981.05, H2 190103.71, penalty 889.24. Výsledky v `results.json` a `table.md`; nezkrácené CLI logy a receipts jsou v této složce, `result.json`, `metadata.json`, `pnl.csv` v `sprint/runs/laneE-<cfg>/`. Nejvýše tři replaye této linie současně, příkaz zaznamenán v receipts. Okenní diagnostika používá 144 nepřekrývajících se 25s oken dle `sprint/windows.py`.

## Skutečné výsledky

Po dokončení všech osmi běhů viz `table.md` a finální verdikt níže.

| cfg | PnL | Δ | ΔH1 | ΔH2 | penalty | ztrátová okna /144 |
|---|---:|---:|---:|---:|---:|---:|
| off | 330,084.76 | +0.00 | +0.00 | +0.00 | 889.24 | 5 |
| w1000 | 326,070.27 | -4,014.49 | +587.53 | -4,602.02 | 1,103.73 | 5 |
| w500 | 327,452.22 | -2,632.54 | +1,002.48 | -3,635.02 | 888.78 | 5 |
| wl1000 | 326,364.56 | -3,720.20 | -192.47 | -3,527.73 | 929.44 | 6 |
| wl500 | 327,125.51 | -2,959.25 | -55.52 | -2,903.73 | 714.49 | 5 |
| wl1000-noflow | 280,838.00 | -49,246.76 | -19,754.05 | -29,492.71 | 0.00 | 16 |
| wl1000-reg | 326,199.56 | -3,885.20 | -864.47 | -3,020.73 | 929.44 | 6 |
| wl1000-vol | 329,790.76 | -294.00 | +506.00 | -800.00 | 889.24 | 5 |

**Verdikt: nepřijmout žádnou variantu; ponechat C003.** Všech 8 předem stanovených běhů dokončeno, všech 7 změn má nižší celkové PnL a nesplní zlepšení obou půlek. Nejlepší změna `wl1000-vol.py` má PnL 329790.76 (−294.00), penalty stejnou; čistění forecastu s pevnými koeficienty v tomto gridu nepomohlo. Toková ablace ztratila 49246.76 při nulové penalty; neinformativní strana IOC sama o sobě neprokazuje, že tokové členy škodí celé strategii. Dopad parametrů/režimů je pouze train screening, nikoli WF potvrzení. Výsledek nevylučuje přínos nově přefitovaných koeficientů nad čistými features, což nebylo předmětem zadání.

Nejlepší soubor celkově: `sprint/laneE/off.py` (ověřeně shodný s C003). Nejlepší změněný soubor pro případné další zkoumání: `sprint/laneE/wl1000-vol.py`. Žádný WF, registrace, submit, push ani commit nebyl proveden. Dokončeno 2026-11-08 01:20 UTC, přibližně 5 minut od startu.
