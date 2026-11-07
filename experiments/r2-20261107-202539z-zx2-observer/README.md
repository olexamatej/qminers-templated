# Zx2 — kompaktný execution observer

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
| ID / kolo | r2-20261107-202539z-zx2-observer / Round 2 |
| Člen / model / effort | LufyCZ / gpt-6-astra / xhigh |
| Vetva | `experiments/r2-20261107-202539z-zx2-observer` |
| Parent / baseline | [Zx1](../r2-20261107-202011z-zx1-baseline-audit/README.md); HB8 run 20261107T202313047998Z-d693bc2476ba, HB5 20261107T202324265195Z-a5b69ec7272a |
| Experimentálny / povýšený kód | evaluator observer / none |

## 1. Hypotéza

Voliteľný observer iba meria odoslané submit/cancel/modify a private udalosti bez zmeny obchodnej politiky. Kritérium: presná zhoda orders/private events/PnL na riadenom native replayi a všetkých päť výsledkov HB8 off/on zhodných so Zx1. Overhead zmerať, bez tvrdenia o zrýchlení či PnL. Rozpočet pred meraním: 2 HB8 batche off/on a 1 HB5 current-source kontrola. Každý retry navyše evidovať.

R2 locked train SHA `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, expanding 5 × initial 0.375, fixed celý artefakt available 67 µs, embargo 0. Presné score okná zo Zx1. Účet/online features reset, prefix market FIFO bez callbackov. Žiadny fit, validation/test/submission. Public páska preskúmaná, T1 not evaluated.

## 2. Čo funguje a ako to funguje

Navrhnuté, zatiaľ neoverené. Observer v spoločnom evaluátore, flag `--observe-execution`, bez zmeny standalone súborov. Kompaktný sidecar: requests, requested lots, private statuses, fill matches/lots, deterministické action/private SHA-256. Provenance: run/fold/source hash a definície. Nepridáva public wrapper ani plné arrays. Markout, queue, forecast, race a callback latency zatiaľ **unavailable**; patria do príslušných ďalších izolovaných diagnostík. Runtime per fold a batch; RSS označíme process peak, nie izolovaný fold peak.

Scope: experiment.py CLI/spec, evaluation.py, nový execution observer, cielené behavior/integration testy, workflow dokumentácia. Zachovať legacy CLI: nový observer flag sa s legacy split odmieta. Native source/invalidácia/replay okná sa nemenia. Zmena evaluátora znamená nové immutable candidates a aktuálne baseline. Remote API stále nemá požadovaný fixed protokol, preto lokálny native fallback.

## 3. Výsledky po spustení

**NEPOTVRDENÉ / not run.** Runner vlastní run/fold artefakty. Výstupom je merateľný observer, nie promotion stratégie.

### Záver a rozhodnutie

Pending. Ďalší krok po deterministickej kontrole: Zx3 safe reservation.

### Priebežné pokusy

| UTC / run | Člen / model / effort | Pokus | Výsledok |
| --- | --- | --- | --- |
| 2026-11-07T20:25:39.777711+00:00 / registrácia | LufyCZ / gpt-6-astra / xhigh | Izolovaný observer | not run |
