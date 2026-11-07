# Předregistrace (Opus verifier A) — sepsáno PŘED výpočtem výsledků, 2026-11-07

Kandidát: HB5+TSL0+VOL21 (L@e10c493, variants/tsl0_vol21.py). Pozorováno: Δ vs TSL0 fixed [+2025,+12404,+10110,+361,-2410].
Pouze R2 train, scored okna F1–F5 (<3600000000 µs). Diagnostické replaye nejsou benchmark.
Flag on := trailing 10 s Σ|Δmid| (market-only touch mid) > 21.

H1 exposure (jakékoli rozšíření/menší objem dá totéž)
 T1 random-widen: +1 tick obě pasivní edge v 10 s blocích, on s pravděpodobností = duty flagu v daném foldu
    (seeded hash bloku), 5 seedů, F1–F5 okenní replay. VYVRÁCENO, když průměr ΣΔ(random−TSL0) ≤ 25 % ΣΔ(VOL21−TSL0)
    a VOL21 > každý seed; PODPOŘENO, když průměr ≥ 50 %.
 T1b inverse flag: widen když vsum ≤ q(1−duty) (nejklidnější stejný podíl času). Selekce vyžaduje Δ ≤ 0.
H2 discovery/režim
 T2 duty flagu po foldech z dat; markout TSL0 pasivních fillů flag-on vs flag-off na F1 (log) a F4/F5 (nový diagnostický log).
    Mechanismus GENERALIZUJE (H2 vyvráceno), pokud ve F4 i F5 flag-on 5 s markout/lot < 0 a o ≥0.3 tick/lot horší než flag-off.
    H2 PODPOŘENO, pokud v F4/F5 (a F1) flag-on markout ≥ flag-off.
H3 proxy (spread>1 / trend / čas)
 T3 Na TSL0 pasivních fillech (F1–F5) 5 s markout/lot: flag efekt uvnitř strat |net 10 s Δmid| (trend ≤1 vs >1 ... terciles),
    spread při fillu, a s vol počítaným jen z b1 změn. Vol NENÍ proxy, když flag-on − flag-off ≤ −0.3 tick/lot v ≥2/3 trend strat
    s dostatečným počtem lotů (≥2000). Je proxy, když efekt zmizí (|rozdíl| < 0.15) po stratifikaci.
H4 inventář/penalty vs výběr fillů
 T4 a) rozklad Δ VOL21−TSL0 (edge, inventory MTM, terminal, penalty) F2/F3. b) −Σ lots×markout(30 s) pasivních TSL0 fillů ve flag-on
    = "selekční hodnota". Výběr fillů PODPOŘEN, pokud ≥50 % ΔPnL F2+F3. Penalty vysvětlení vyvráceno, pokud |Δpenalty| < 5 % Δ.
    c) VOL21 průměrné |inv| ve flag-on vs TSL0 — pokud selekční hodnota <50 % a |inv| klesá, podpořen inventář/exposure kanál.
Varování: markout ≠ realizovaný PnL; 5 foldů ≠ významnost; ~30 variant na týchž foldech.
