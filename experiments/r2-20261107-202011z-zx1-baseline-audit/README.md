# Zx1 — reprodukovateľné fixed HB8/HB5 kontroly

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6-astra · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T202313047998Z-d693bc2476ba](../runs/20261107T202313047998Z-d693bc2476ba/outcome.json) | r2-20261107-202011z-zx1-baseline-audit-Zx1-hb8-fixed | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T202324265195Z-a5b69ec7272a](../runs/20261107T202324265195Z-a5b69ec7272a/outcome.json) | r2-20261107-202011z-zx1-baseline-audit-Zx1-hb5-fixed | LufyCZ · gpt-6-astra · xhigh | 88ff641e / train | Dokončeno | 14498.9 | 42910 | 545.13 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2899.77 | 386.637 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16207.0; F2: -27092.0; F3: -10118.13; F4: 13082.0; F5: 22420.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r2-20261107-202011z-zx1-baseline-audit / Round 2 |
| Člen / model / effort | LufyCZ / gpt-6-astra / xhigh (session) |
| Vetva | `experiments/r2-20261107-202011z-zx1-baseline-audit` |
| Vytvorené | 2026-11-07 20:20:11 UTC |
| Parent | [HB8 import](../../research/hb8_import_20261107/README.cs.md), [HB8 parametre](../r2-20261107-191000z-hb8-params/README.md) |
| Baseline | HB8 `e1cfb6f564f6d8abc7ae9e4710987ee817d3d8d418a66c27240940924250c257`, HB5 `f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58`; params `{}` |
| Experimentálny / povýšený kód | Žiadna zmena stratégie / none |

## 1. Hypotéza

Ak zachováme celé pôvodné artefakty HB8 a HB5, aktuálny native evaluátor poskytne reprodukovateľné kontroly pre ďalšie izolované Zx iterácie. Infra/audit úloha, nie tvrdenie o vyššom PnL.

Kritérium: oba kompletné päťfoldové batche, rovnaký plán, dataset, prostredie, engine a účetný kontrakt; overené frozen zdroje. Každá odchýlka PnL/penalty/fills od historických kontrol sa musí vysvetliť pred pokračovaním. Rozpočet pred meraním: jeden batch na kontrolu; oprava znamená evidovaný nový pokus.

Round 2 SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, locked train `[67,3600000000)` µs, expanding 5 foldov, initial fraction 0.375, embargo 0, `--fit fixed --model-available-us 67`. Žiadny offline fit. Váhy z R1/starších pások podľa zachovaného importu a parent reportu; 67 µs je deklarácia dostupnosti pred R2 skórovaním, nie nový dôkaz coefficient OOS. Online gates/features sa resetujú vo folde. Market FIFO sa rekonštruuje bez callbackov, účet/objednávky sa resetujú. Súčet účtov nie je súvislý účet. Validation/test sa neotvárajú; public páska bola preskúmaná. T1 PnL: **not evaluated**.

## 2. Čo funguje a ako to funguje

Obchodná politika sa nemení. HB8 používa R expert selection a U blend s pôvodnými váhami/interceptmi/časovaním. Source audit: 25 základných features a **105 dodatočných U koeficientov**, nie plánovaných 103. `_extra` má 52 hodnôt, EMA 18 a robust flow 35: celkom 130 vstupov U vrátane 25 základných. Zx5 musí fitovať skutočný kontrakt; pôvodný HB8 zostáva zmrazený.

Historické fixed kontroly [HB8](../runs/20261107T192013108087Z-c881f451ec1c/request.json) a [HB5](../runs/20261107T192013103481Z-de135a3e1941/request.json) majú rovnaké stratégie/parametre/plán/prostredie, ale odlišné SHA-256 `build_native.py`, `experiment_tools/evaluation.py`, `experiment_tools/runner.py`. Nepreberáme ich ako kompatibilný benchmark aktuálnych zdrojov. Duplicitné historické batche zostávajú zachované.

Pred registráciou prehľadané reporty, research, runtime súbory, konfigurácie a Git vetvy: žiadna kolízia Zx čísla; dostupná HB8 práca je parameter retune, ZB8x report tu nenájdený. Cudzie súbory sa nemenia. `gpt-plan.md` sa v checkout nenašiel a nemení sa.

Remote: Barbora2 job 50934 RUNNING, HTTPS health OK a voľný. Nasadené API nemá fixed/model-available parametre; auto upload nie je požadovaná kontrola celého HB8. Použije sa lokálny native fallback, bez úpravy služby. Attribution overená: `LufyCZ / gpt-6-astra / xhigh`.

## 3. Výsledky po spustení

**Zx1 dokončené: kontroly reprodukované.** Registrácia bola commitnutá na main pred meraním. Runner vlastní request/source/outcome/folds. Úspech vytvorí baseline odkazy, nie promotion. Markout a callback timing: unavailable.

### Reprodukcia a dôkazy

Drafty `hypothesis.json`, `candidate.json`, `candidate-hb5.json`; publikované konfigurácie budú v `../configs/`. Pred behmi vykonať `doctor`, native build/assert a `--plan-only`. Zachovať všetky chyby a nekompletné batche. `compare` iba medzi kompatibilnými novými behmi.

### Záver a rozhodnutie

Rozhodnutie: archive ako dokončenú kontrolnú evidenciu, bez promotion. Ďalší krok: Zx2, samostatný evaluator observer s deterministickou kontrolou orders/fills/PnL a overheadom; zatiaľ not run.

### Priebežné pokusy

| UTC / run / commit | Člen / model / effort | Čo sme skúsili | Výsledok / poučenie |
| --- | --- | --- | --- |
| 2026-11-07 20:20:11 / registrácia | LufyCZ / gpt-6-astra / xhigh | Audit kontrol, R/U kontraktu a remote API | Nové batche not run; U má 105 extra features |

### Výsledok auditu (2026-11-07 20:24 UTC)

Nové native runy: [HB8](../runs/20261107T202313047998Z-d693bc2476ba/outcome.json), [HB5](../runs/20261107T202324265195Z-a5b69ec7272a/outcome.json). [Kompatibilné porovnanie](comparison.json); [audit zhody](audit.json). Celé per-fold `result.json` sa rovnajú historickým kontrolám vo všetkých 10 účtoch. HB8 súčet PnL 9324.23, penalty 437.77, najhorší fold −25763, max fold drawdown 41813; HB5 14498.87, penalty 545.13, najhorší fold −27092, drawdown 42910. HB8 zaostáva o 5174.64; to nevolí nový model. Oba majú 3/5 kladných foldov.

Doctor ready (Python 3.13.6, data SHA overený), native build obnovený cez existujúci source-hash cache a backend assert prešiel. Riadený feature check vytvoril knihu 100/101 s 200/150 lotmi: skutočne 25 základných + 52 extra + 18 EMA + 35 robust = 130 U vstupov, 105 extra váh bez truncation. Žiadna engine/evaluator zmena. Oba plan-only výstupy byte-identické; presné okná sú v [pláne](plan.json), score začína 1350000041 µs. Native/Python parity suite sa nemenila ani znovu nespúšťala, pretože engine kód sa nemenil. Nové modely/refity/telemetria neboli predmetom Zx1.

| UTC / run / commit | Člen / model / effort | Čo sme skúsili | Výsledok / poučenie |
| --- | --- | --- | --- |
| 2026-11-07 20:23 / oba runy vyššie | LufyCZ / gpt-6-astra / xhigh | Dva fixed native batche, spolu 10 foldov | Všetky výsledky presne reprodukované; rozpočet 2/2, bez retry |

### Remote continuation registered 2026-11-07T20:35:14.649724+00:00

User explicitly requests the deployed HTTP runner defaults and says not to block on local fixed-fit flags. New remote control budget: one HB8 and one HB5 upload, before any safe-reservation comparison. These are new environment/protocol controls, not replacements for immutable local evidence. Record actual returned fit recipe, source, environment and plan; do not silently compare incompatible runs. Every upload including pre-run validation failure is retained with its remote job ID. Attribution: LufyCZ / gpt-6-astra / xhigh. Existing report statements about HTTP flags explain the previous local decision; user now overrides that execution choice. No active strategy or submission changes.

Remote HTTP outcomes: [HB8 failed receipt](remote-hb8-response.json), [HB5 receipt](remote-hb5-response.json), [complete remote HB5 record](../runs/20261107T203536990802Z-291173ca1b5b/request.json). HB8 upload failed before run allocation; its actual stderr is `HB25 feature computation changed; update and verify its training adapter`. The API parse error hid that cause. HB5 used `hb25-ols-v1` auto refit, Python 3.13.18, PnL 9994.64, penalty 1009.36. This is not comparable with the fixed local controls and is not selected as a replacement. Both uploads count as attempts. Following work uses the existing experiment.py directly in the remote runner allocation, within the same bwrap isolation; the shared HTTP service is untouched.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:35 / e1bb44c45a6e454d9170b03e75ae13fe | LufyCZ / gpt-6-astra / xhigh | HTTP default HB8 | failed before replay; retained error |
| 2026-11-07 20:35 / 104dd60b0385442b9df12c0cd5eb3c11 | LufyCZ / gpt-6-astra / xhigh | HTTP default HB5 | completed 5 folds with automatic refit; retained separately |
