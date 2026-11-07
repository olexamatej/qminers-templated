# Šest Astra/high auditů IFJ a HB25

Dominik Huml; šest pracovníků gpt-6-astra/high, integrace a navazující měření gpt-6.1-sol/high.

## Přesný cíl

Uživatel dodal kód regime-switch IFJ s druhým HB25 prediktorem, SHA25680123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da. Původní předpoklad parenta byl jiný IFJ stack e20f0871; jeho výsledky jsou oddělené a neslouží jako baseline správného modelu. Přiložený hidden-validation výsledek se nepoužívá pro ladění; přibližný490k public-full údaj není srovnatelný s train-only foldy.

## Co šest agentů skutečně zjistilo

| Větev | Ověřený výsledek | Ekonomické omezení |
| --- | --- | --- |
| Forecast | HB25 má all-train váhy; připraven ověřený1350s prefix fit469502 řádků, QR/SVD shoda5.8e-15;3000 feature případů a469 prefix predikcí | Žádný tržní běh správného modelu u pracovníka; IFJ recipe mismatch0.048561363 přetrvává |
| Execution |600 fill/cancel historií,234 sizing případů,12 native historií; cancel race a hb_takes počítá pokusy | Rezervace na starém cíli ztratila11453PnL; nepřenášet na HB25 |
| Inventory |1098 kapacitních případů/backend; rezervace a jednostranný unwind řeší konkrétní syntetické expozice | Frekvence a přínos na tržních datech neodvozeny ze syntetiky |
| Regimes |8/8 testů v obou enginech; zvýšení IFJ prahu může přes HB fallback obrátit směr | Přísnější práh není monotónní filtr obchodů |
| Ablations |9/9 consumer testů; HB fallback až po IFJ, strict prahy a priority doloženy | HB_OFF/HB_AGREE u pracovníka ekonomicky neměřené |
| Compliance |HB25 prořezávání historie vyvolá IndexError v obou enginech;4seedy parity/prefix/accounting; jednostranná kniha může vynechat flow a odložit expiry | Static scan není server acceptance ani resource certifikace |

Všech šest větví je sloučeno s původními commity, včetně záporných a přerušených pokusů. Reports: ../../experiments/r2-20261107-230400z-hb25-gauntlet-<lane>/README.md. Jednotlivé skutečné testy a omezení jsou v těchto reportech; počty se nesčítají jako nezávislé statistické důkazy.

## Proč byl nutný další běh parenta

Původní HB25 váhy přesně odpovídají fitu do3600s s posledním label endpoint3599995512us, takže překrývají všechny požadované foldy. Parent použil výslovně nový1350s-prefix HB25 fit, ponechal původní IFJ15 literály a opravil jen chybný compaction guard. Všechna porovnání používají stejný nový baseline. Model zůstává fixní v pěti expanding hodnoticích oknech, nikoli refitnutý před každým foldem. Předchozí výběr policy na již zkoumané veřejné pásce zůstává omezením.

Oprava pádu byla ověřena failing-before/passing-after regresí v obou enginech a shodou s neprořezávanou historií. Nemění flow při jednostranné knize ani optimistické rezervace; tyto změny mají samostatné ekonomické tradeoffy.

Dokončené porovnání: baseline175994; HB_OFF176779 (+785,4/5 foldů, stejné penalty200 a nižší max sampledDD3223 proti3413); HB_AGREE176035 (+41,2/5); sparse175994 (identické křivky). HB_OFF splnil předem zapsaný lokální gate, ale jde o malý train-only přínos, ne o přenos původního hidden/public-full skóre. Všechny4×5native foldy dokončené. Oprava pádu má failing-before/passing-after regresi v obou enginech.

Přesné source/fit/runner IDs, alternativy, metriky a omezení: [navazující report](../../experiments/r2-20261107-231500z-hb25-prefix-economics/README.md). Žádná automatická promotion nebo submission.

## Uzavření uživatelem — 2026-11-07 23:27 UTC

**Archive, bez promotion.** Uživatel nepovažuje naměřené drobné rozdíly za prakticky užitečný obchodní přínos a uzavírá tento směr. Všechny experimenty, neúspěšné pokusy, původní naměřené výsledky, technické nálezy a ověřená oprava pádu zůstávají zachované. Další výzkum ani submission nejsou plánované. Uzavření: Dominik Huml / gpt-6.1-sol / high.
