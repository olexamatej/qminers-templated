# Round 2: zamknuté časové splity

> **Archivováno 8. 11. 2026 při importu Round 3.** Soubor je nyní `data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz` (stejné bajty a hash); níže uváděná cesta `data/round2.csv.gz` znamená tento archiv. Pro nový výzkum používej [Round 3](ROUND3_SPLITS.cs.md).

**Current exposure, 18:43 UTC:** all three user-authorized full replays completed over every event. The whole tape is now explored development evidence; the original test is no longer untouched. [Full results and provenance](r2-20261107-183000z-top-three/README.md#full-round-2-outcome-2026-11-07-1843-utc). Original lock rules and the immutable manifest below record the initial partition.

Zamknuto 7. 11. 2026 kolem 18:20 UTC před ekonomickou analýzou tohoto souboru. Autoritativní je neměnný [dataset manifest](datasets/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.json).

| Část | Sekundy CSV `[od, do)` | Mikrosekundy `[od, do)` | Eventy | Použití |
| --- | --- | --- | --- | --- |
| train | `[0.000067, 3600)` | `[67, 3600000000)` | 1 313 720 | Vývoj, fit a walk-forward uvnitř train |
| validation | `[3600, 4800)` | `[3600000000, 4800000000)` | 440 688 | Omezený výběr zmrazených kandidátů |
| test | `[4800, 5999.996014)` | `[4800000000, 5999996014)` | 438 656 | Rezerva pro jednoho předem vybraného kandidáta |

**Původ a identita:** Matyas dodal 7. 11. 2026 podepsaný odkaz organizátorů na R2 (`backtests/public/b37ca084-2486-4ea5-bf65-c8cf910bb741/round2_public.csv`, podepsáno 18:15:55 UTC, platnost 1 h). Stáhl a importoval Padias s `claude-opus-5-5` (effort low). Soubor `data/round2.csv` je bajtově shodný se staženým; `data/round2.csv.gz` vznikl `gzip -9 -n`. CSV SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, gzip SHA-256 `def3c12fc72316da991c1b6ef08542b6146ffba7fe9cc1efb2656c1e2a0e8253`. Celkem 2 193 064 eventů, první čas 0.000067 s, poslední 5999.996013 s (100 minut). Hlavička odpovídá schématu Arény. Překryv s Round 1 ani se starším samplem nebyl zkoumán; jiný hash ho nevylučuje.

**Proč 60/20/20 minut:** stejné proporce jako Round 1 (120/40/40) na kratší pásce. Hodina train dovolí dvě postupné kontroly uvnitř train (prvních 20 min → dalších 20 min; prvních 40 min → posledních 20 min). Validation a test mají stejnou délku. Volba vznikla jen z délky pásky, bez sledování cen, režimů nebo PnL. 20 minut je krátký holdout; pokud budou obchodní cykly vzácné, výsledek označíme za neprůkazný a rezervu neposuneme.

**Dosavadní přístup:** při importu se četla hlavička, `Time`, monotonicita, počty v blocích a hashe. Kontrola stažení navíc vypsala 3 první a 2 poslední řádky; jejich hodnoty se nikam nezapisují. Nic jiného: žádné grafy, LOB, příznaky ani backtest. `initial_exposure: uninspected` je prohlášení podle těchto záznamů, ne audit celého týmu.

**Pravidla práce** (stejná jako u [Round 1](ROUND1_SPLITS.cs.md)):

- Výzkum, grafy a hledání příznaků pouze na train. Žádná celosouborová analýza ani plný `exchange-simulator` na Round 2, dokud je test uzavřený.
- Před validation stanovit baseline, číselný risk budget a pravidlo výběru. Omezený počet konfigurací na validation; každou zaznamenat.
- Scaler, feature selection a model fit pouze na train; vyřadit příklady, jejichž label sahá do dalšího bloku (pro 5s label příklady od 3595 s).
- Na každém bloku nový účet a stav strategie; kniha se rekonstruuje ze starší historie bez callbacků strategie.
- Po validation zmrazit jednoho kandidáta. Test otevřít pouze `experiment.py final --from <validation-run-id>`.
- Lokální public split není private soutěžní skóre a nepovoluje upload.

V nové cloně/worktree:

```bash
uv sync --frozen
gzip -dk data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz
.venv/bin/python experiment.py cache \
  --dataset 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4 \
  --file data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz
.venv/bin/python experiment.py doctor \
  --dataset 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4
```

Registrace je hotová; `dataset` znovu nevolej.

**Round 1 je archivovaný:** páska `362e8208…` je přesunuta do `data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz`. Nepoužívat pro nový výzkum ani výběr; slouží jen k reprodukci historických záznamů (`experiment.py cache --dataset 362e8208… --file data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz`).

## User-authorized full replay, 2026-11-07 18:41 UTC

The user explicitly requested the full Round 2 tape for HB5, V and G, superseding the reserved-test restriction for this comparison. The [registered follow-up](r2-20261107-183000z-top-three/README.md#authorized-full-round-2-replay--registered-before-measurement) uses unchanged source weights and one continuous account per strategy, without refitting. Runs were not yet started at registration. After they complete, all segments, including the originally reserved test, are exposed development evidence. The immutable manifest preserves the original partition and initial exposure; it does not establish current unseen status. This authorization does not permit a competition submission.

Completed at 18:43 UTC: `full-20261107T184256Z-hb5`, `full-20261107T184256Z-v` and `full-20261107T184256Z-g`, each all 2193064 events on the native engine, original source coefficients, no resets. Original validation/test are economically exposed. The initial `uninspected` manifest fields describe registration time only.
