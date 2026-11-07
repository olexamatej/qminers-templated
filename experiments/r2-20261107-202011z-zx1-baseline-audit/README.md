# Zx1 — reprodukovateľné fixed HB8/HB5 kontroly

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

**NEPOTVRDENÉ / not run.** Registrácia pred meraním. Runner vlastní request/source/outcome/folds. Úspech vytvorí baseline odkazy, nie promotion. Markout a callback timing: unavailable.

### Reprodukcia a dôkazy

Drafty `hypothesis.json`, `candidate.json`, `candidate-hb5.json`; publikované konfigurácie budú v `../configs/`. Pred behmi vykonať `doctor`, native build/assert a `--plan-only`. Zachovať všetky chyby a nekompletné batche. `compare` iba medzi kompatibilnými novými behmi.

### Záver a rozhodnutie

Pending. Ďalší krok: Zx2, samostatný evaluator observer s deterministickou kontrolou orders/fills/PnL a overheadom; zatiaľ not run.

### Priebežné pokusy

| UTC / run / commit | Člen / model / effort | Čo sme skúsili | Výsledok / poučenie |
| --- | --- | --- | --- |
| 2026-11-07 20:20:11 / registrácia | LufyCZ / gpt-6-astra / xhigh | Audit kontrol, R/U kontraktu a remote API | Nové batche not run; U má 105 extra features |
