# QA čísel reportu R2 information-first

Audit porovnal report v read-only worktree `L` na commitu `15334b5296c6be14b8b07d10b3d7b8b685f39cd6` s raw záznamy běhů, ledgerem a registrovanými hypotézami. V `L` jsem nic neměnil a nespouštěl žádné experimenty ani testy.

Auditor: Dominik Huml / gpt-6-luna / xhigh.

## Souhrn

- Prošel jsem číselné údaje v tabulkách revizí 1–13, sekci 3a, grafu a navazujících run-linked výsledcích v README. Zkrácená ID v tabulkách se všechna jednoznačně rozvinula na raw run ID.
- Nenašel jsem chybnou hodnotu PnL, penalty, lotů, drawdownu, Δ ani fold PnL mimo povolenou toleranci zaokrouhlení ±1.
- Z 59 řádků automatického katalogu má 54 dokončených běhů; zobrazené PnL, sampled DD a penalty se shodují s `outcome.json` i ledgerem v toleranci ±1. Pět nedokončených řádků správně neuvádí metriky.
- Porovnal jsem všech 315 raw souborů `folds/<k>/outcome.json` s příslušným agregovaným `outcome.json`; PnL, penalta, objem a sampled drawdown souhlasí přesně.
- Zkontrolované párové rozdíly odpovídají `paired.csv` a referenční běhy mají stejný protokol i fit. V ověřených srovnáních jsem nenašel smíchání fixed a refit výsledků.
- Našel jsem tři zastaralá tvrzení o přenosu TSL0 refit a jednu chybějící položku v ledgeru. Detail je v [qa.csv](qa.csv).

## Kritéria PASS/FAIL

Kritéria revizí 1–13 jsem porovnal s příslušnými `hypothesis-r*.json`. Kromě zastaralých tvrzení uvedených níže ostatní výslovné PASS/FAIL/inconclusive verdikty sedí: fixed TSL0 splnil své fixed kritérium; CAL0 nesplnil limit penalty; TSL0+CAL0 fixed splnil kritérium; testy hloubky a velikosti nesplnily podmínky pokračování; VOL21 splnil fixed i refit podmínky; RAND20 kontrola podpořila časování podle volatility; v revizi 8 výsledek odpovídá registrovanému prahu pro stranu snižující inventory; C−A v revizi 9 neprošlo, zatímco původní VOL21−A je v reportu správně označeno jako jiná, původně navržená formulace; kritéria revize 10 prošla; v revizi 11 se nepřenesly A ani C do obou prefixových bloků, mechanismus MAX_IMPROVE 0 splnil hranici zisku; revize 12 je pro expanding NOFLIP nerozhodná a její out-of-discovery/PK kontroly prošly; kombinace v revizi 13 splnila předem dané podmínky.

V samostatné revizi 14 je výsledek „nerozhodný“ správný podle `hypothesis-r14.json`: součet B−A mimo blok 3 je +2027, ale kladné jsou jen 2 ze 4 bloků. Run `20261107T205417000973Z-ff88833c3cf6` chybí v `ledger.csv` i `paired.csv`, přestože jeho hodnoty jsou v README a raw souboru správné.

## Výjimky

1. README v řádku 157 říká, že zisk TSL0 refit „drží“. Raw zisk proti HB5 refit je skutečně +21502.88, ale test přenosu vyžadoval také alespoň 3/5 párových výher a penalty nejvýše 1009.36. TSL0 má 2/5 výher a penalty 1125.48, proto kritérium nesplnil. Pozdější oprava v řádku 240 už tento závěr uvádí správně.
2. Graf v uzlu R1 (řádek 197) stále označuje přenos TSL0+CAL0 jako „partly supported“; kombinovaný refit měl 2/5 výher a penalty 1401.28 proti limitu 1009.36, takže předem stanovené kritérium nesplnil. Tentýž uzel také opakuje zastaralé tvrzení, že samostatný TSL0 refit drží.
3. Revize 14 je mimo hlavní tabulky požadovaných revizí 1–13, ale obsahuje run-linked metriky v README. Raw hodnoty souhlasí v toleranci; ledger nemá záznam tohoto běhu ani párový záznam vůči A.

## Rozsah a omezení

V README jsem našel 61 plných run ID a 27 zkrácených suffixů; všechny suffixy odpovídají právě jednomu raw ID. Graf obsahuje 43 plných ID v `evidence`; všechna jsou rozpoznána. QA je čtecí kontrola konzistence čísel a kritérií, nikoli nové ověření simulátoru, diagnostických logů nebo tvrzení bez přiřazeného run ID.
