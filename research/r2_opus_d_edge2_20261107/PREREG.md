# Opus D — předregistrace rozhodujícího testu mechanismu EDGE2 (zapsáno PŘED měřením G/Ḡ)

Autor: Dominik Huml (tým) / AI `claude-opus-5-5`, reasoning effort xhigh. 2026-11-07.
Scope: R2 train `[67, 3_600_000_000)` µs, refit `hb25-ols-v1` (koeficienty z
`experiments/runs/20261107T183344112005Z-a7af836057c5/folds/k/fit.json`), expanding WF 5 foldů, init 0.375.
Validation/test zavřené, nic se nesubmituje. Diagnostický mechanismový test, ne kandidát k promoci.

## Hypotéza M5 (post-take unwind)
Škoda z pasivního kotování při spreadu ≥2 v TSL0 je soustředěna do fills, které do 2 s po vlastním take
redukují čerstvou take pozici (pasivní fill opačného znaménka). EDGE2 1.5 pomáhá jen tím, že těchto
fills ubere (spolu s jinými, neškodnými).

## Varianty (TSL0 = `hb5_tsl0.py`, EDGE2 0.5; jediný rozdíl níže; soubory `variants/d_*.py`)
- **G** (`d_g2`): při spread ≥2 a do `G_US = 2 s` od posledního vlastního take fillu nekotovat pasivně
  stranu, která take pozici redukuje (po buy take žádný pasivní ask; po sell take žádný pasivní bid).
- **Ḡ** (`d_g2c`, komplement): při spread ≥2 blokovat všechny pasivní kotace KROMĚ té, kterou blokuje G.
- Reference: ΔA = A − TSL0 = +22 923 (54 420.87 − 31 497.52).

## Pass/fail (5-fold součet Δ vs TSL0 31 497.52, refit replay = WF fold PnL)
- **PASS (M5 podpořena):** ΔG ≥ +18 300 (≥ 0.8·ΔA) **a** ΔḠ ≤ +3 000 **a** ΔG − ΔḠ ≥ +15 000
  **a** ΔG > 0 v ≥ 3/5 foldech.
- **FAIL (objemová hypotéza / jiný mechanismus):** ΔG < +12 000 **nebo** ΔḠ ≥ +8 000.
- Mezi tím: nerozhodné (zapsat, nepřeinterpretovat).

Varianty `d_fk075` (FAIR_K_S2 0.75) a `d_e15` (kontrola reprodukce A) běží spolu, nejsou součástí kritéria.
