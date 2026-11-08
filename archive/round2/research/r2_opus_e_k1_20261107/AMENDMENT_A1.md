# Opus E — dodatek A1 (commitnut před spuštěním seedů 11–15 a 21–30)

Kdo: Dominik Huml / `claude-opus-5-5` / xhigh. Přidáno po původním testu, viditelné výsledky v době psaní:
P_imp seedy 1–10 (validní, PASS), P_flip seedy 1–10 (**MATCHING_INVALID**: medián MV 49 584 vs cíl 44 901 = +10.4 %;
všech 10 placebo Δ +22 715…+37 204 > noflip Δ +17 535), P_joint seedy 1–2 (Δ +29 979, +37 630; MV nad cílem).
Původní verdikty z `PREREG.md` (seedy 1–10) zůstávají v reportu beze změny.

**Proč:** kalibrace na jednom seedu 0 trefila MV náhodou nízko (P_flip seed 0: 44 850, seedy 1–10 medián 49 584).
Placebo tak odebírá *méně* redukčních lotů ve vhi, než předregistrace dovoluje.

**Rekalibrace (jen loty, kalibrační seedy 11–15, jejich PnL se nepoužije):**
- P_flip: p2 = 0, pv ∈ {0.55, 0.60, 0.65}; zvolí se pv s minimem |medián MV(11–15) / 44 901 − 1|.
- P_joint: kandidáti p2 ∈ {0, 0.05} × pv ∈ {0.55, 0.60, 0.65} (p2 = 0 = tytéž běhy jako P_flip); minimum
  max(|medián M2 / 56 469 − 1|, |medián MV / 42 325 − 1|).
- **Test:** seedy 21–30 se zmrazenými p, stejné pass/fail prahy jako v `PREREG.md` (WF +5 000; F4+F5 +2 000;
  PK B1+B2 +3 200 jen P_joint). Validita: medián lotů seedů 21–30 do ±10 % od cíle, jinak MATCHING_INVALID.
- A1 se použije jen pro placeba, jejichž původní test je MATCHING_INVALID. Kde je původní test validní, je primární
  původní verdikt a A1 je jen robustnost.
