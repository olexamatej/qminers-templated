# Round 1 strategie na Round 2

Záložka **Round 1 → Round 2** (`?view=round2`) ukazuje Lukasovo uložené
srovnání HB5, V a G z `experiments/r2-20261107-183000z-top-three/`.

Hlavní graf a tabulka používají celé souvislé replaye s původními koeficienty.
Rozbalovací část odděleně ukazuje dřívější train-only walk-forward s refity
a resetem účtu v každém foldu. Globální výběr datasetu, splitu a běhů tuto
samostatnou záložku nefiltruje. Odkazy vedou na původní report a výsledky.

`GET /api/round2-transfer` čte pouze tento konkrétní publikovaný experiment.
Ověřuje identitu dat a protokolu, hash uložené strategie, dokončení všech
událostí, shodu původního výsledku s outcome a koncem PnL i vzorkovaný propad.
Chybějící či neověřitelné replaye hlásí zvlášť; nedoplňuje je součtem foldů.
Pásku ani simulátor nespouští a nemění přístup k uzamčeným běhům registru.

Celá Round 2 včetně původního testu byla těmito výslovně autorizovanými
replayi prozkoumána; nejde o nedotčený holdout ani soutěžní skóre.

Ověření: `uv run --no-sync python -m unittest discover -s tests -p 'test_dashboard_*.py'`;
frontend: `cd dashboard/web && pnpm build && pnpm lint` (Node 22+).
