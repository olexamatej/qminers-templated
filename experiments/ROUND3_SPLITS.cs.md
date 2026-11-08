# Round 3: zamknuté časové splity

Zamknuto 8. 11. 2026 kolem 00:02 UTC před ekonomickou analýzou tohoto souboru. Autoritativní je neměnný [dataset manifest](datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json).

| Část | Sekundy CSV `[od, do)` | Mikrosekundy `[od, do)` | Eventy | Použití |
| --- | --- | --- | --- | --- |
| train | `[0.001095, 3600)` | `[1095, 3600000000)` | 1 439 836 | Vývoj, fit a walk-forward uvnitř train |
| validation | `[3600, 4800)` | `[3600000000, 4800000000)` | 486 907 | Omezený výběr zmrazených kandidátů |
| test | `[4800, 5999.994334)` | `[4800000000, 5999994334)` | 486 062 | Rezerva pro jednoho předem vybraného kandidáta |

**Původ a identita:** Matyas dodal 8. 11. 2026 podepsaný odkaz organizátorů na R3 (`backtests/public/1986cadb-e116-4447-bc2e-68ff66829bc0/round3_public.csv`, podepsáno 00:00:03 UTC, platnost 1 h). Stáhl a importoval Padias s `claude-opus-5-5` (effort low). Soubor `data/round3.csv` je bajtově shodný se staženým; `data/round3.csv.gz` vznikl `gzip -9 -n`. CSV SHA-256 `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`, gzip SHA-256 `9709d7e20406524a39389ce6a44b7635f181c1e18d06db94118eb9acb518f100`. Celkem 2 412 805 eventů, první čas 0.001095 s, poslední 5999.994333 s (100 minut). Hlavička odpovídá schématu Arény (CRLF jako Round 2), `Time` je neklesající. Překryv s Round 1/2 nebyl zkoumán; jiný hash ho nevylučuje.

**Proč 60/20/20 minut:** stejná délka pásky jako Round 2, takže hranice jsou totožné (3600 s / 4800 s). Výchozí walk-forward plán (5 foldů, počáteční podíl 0.375) tak dává stejné časové okna jako na Round 2. Volba vznikla jen z délky pásky, bez sledování cen, režimů nebo PnL.

**Expozice (8. 11. 2026):** na výslovný pokyn uživatele byl zmrazený `regime_ifj_joint6` (`1d9c33c2…`) přehrán souvisle přes celou pásku Round 3 (PnL 429023.64), takže validation i test jsou prozkoumané a už nejsou nedotčeným holdoutem. Důkazy: [experiment](r3-20261108-020000z-regime-ifj-joint6-transfer/README.md).

**Dosavadní přístup:** při importu se četla hlavička, `Time`, monotonicita, počty v blocích a hashe. Kontrola stažení navíc vypsala 2 první a 2 poslední řádky; jejich hodnoty se nikam nezapisují. Nic jiného: žádné grafy, LOB, příznaky ani backtest. `initial_exposure: uninspected` je prohlášení podle těchto záznamů, ne audit celého týmu.

**Pravidla práce** (stejná jako u [Round 2](ROUND2_SPLITS.cs.md) před jeho otevřením):

- Výzkum, grafy a hledání příznaků pouze na train. Žádná celosouborová analýza ani plný `exchange-simulator` na Round 3, dokud je test uzavřený.
- Před validation stanovit baseline, číselný risk budget a pravidlo výběru. Omezený počet konfigurací na validation; každou zaznamenat.
- Scaler, feature selection a model fit pouze na train; vyřadit příklady, jejichž label sahá do dalšího bloku (pro 5s label příklady od 3595 s).
- Na každém bloku nový účet a stav strategie; kniha se rekonstruuje ze starší historie bez callbacků strategie.
- Po validation zmrazit jednoho kandidáta. Test otevřít pouze `experiment.py final --from <validation-run-id>`.
- Lokální public split není private soutěžní skóre a nepovoluje upload.
- Modely a koeficienty fitované na Round 2 (např. `ifj`, HB25 refit) jsou pro Round 3 hypotézy; baseline znovu změř na Round 3 train.

V nové cloně/worktree:

```bash
uv sync --frozen
gzip -dk data/round3.csv.gz
.venv/bin/python experiment.py cache \
  --dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15 \
  --file data/round3.csv.gz
.venv/bin/python experiment.py doctor \
  --dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15
```

Registrace je hotová; `dataset` znovu nevolej.

**Round 2 je archivovaný:** páska `88ff641e…` je přesunuta do `data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz` a je celá prozkoumaná. Nepoužívat pro nový výzkum ani výběr; slouží jen k reprodukci historických záznamů (`experiment.py cache --dataset 88ff641e… --file data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz`). Round 1 zůstává archivovaný (`data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz`).
