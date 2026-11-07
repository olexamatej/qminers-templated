# HB8: import existujícího kandidáta

Import provedl Dominik Huml / gpt-6.1-sol / medium dne 7. 11. 2026 na výslovnou žádost uživatele. Nejde o nový experiment ani promotion nad HB5.

[Standalone HB8](../../strategies/hybrid_mm_hb8.py) je byte-identická kopie Track Z z původní kampaně `qm-mmpush/experiments/r1-20261107-144000z-push-1m/candidates/hb8.py`. SHA-256: `e1cfb6f564f6d8abc7ae9e4710987ee817d3d8d418a66c27240940924250c257`. Původní autorství import nepřipisuje sobě; zdrojový soubor a receipty autora/model původního běhu neuvádějí.

Mechanismus zdroj popisuje jako HB5 s kauzálním výběrem expertů R a bohatším forecastem U. Oba přepínače jsou zapnuté. Literální fitted váhy pocházejí ze starších dat, import je nemění.

[Původní native receipty](r1-receipts.jsonl) zaznamenávají R1 okna a/b/c 153425 / 145979 / 143855,16, validation 144072,90 a full 724382,96. [Starší páska](old-tape-receipt.jsonl) má 295882. Jde o převzatou historickou evidenci, nikoli nové nezávislé ověření či společný walk-forward. Receipty samy neobsahují úplný data/plan/source hash kontext.

HB5 zůstává baseline. HB8 je dostupný kandidát, jeho R2 výsledek ani zlepšení proti HB5 není doložené. Další měření musí použít společný expanding walk-forward pouze na aktuálním R2 train a stejný plán jako baseline. Import neotevírá validation/test a neprovádí submission.
