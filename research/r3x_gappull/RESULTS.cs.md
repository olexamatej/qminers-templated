# Výsledky sdíleného harnessu

PARITY gp_off: OK  val 103492.00 (C006 103492.00)  train 341238.56 (C006 341238.56)

| name | train | Δtrain | ΔH1 | ΔH2 | val | Δval | WF Σ | ΔWF | folds won | t60 (80 min) | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gp_off | 341239 | +0 | +0 | +0 | 103492 | +0 | 221018 | +0 | 0/5 | +0.00 | **FAIL** |
| gp_h50 | 335980 | -5259 | -3664 | -1595 | 119022 | +15530 | 218631 | -2387 | 0/5 | +0.85 | **FAIL** |
| gp_h200 | 331594 | -9645 | -3443 | -6202 | 118878 | +15386 | 200104 | -20914 | 1/5 | +0.23 | **FAIL** |
| gp_h200m2 | 339842 | -1397 | -1612 | +215 | 108158 | +4666 | 220846 | -172 | 3/5 | +0.68 | **FAIL** |
| gp_h200shift | 335875 | -5364 | -9120 | +3756 | 120032 | +16540 | 220547 | -471 | 1/5 | +0.77 | **FAIL** |

Attribution: Dominik Huml / gpt-6.1-sol / medium.

Verdikty jsou doslovné výstupy harnessu. gp_off je kontrola parity; jeho FAIL vzniká pevným pravidlem vyžadujícím kladné zlepšení. Žádná změna parametrů po výsledcích, žádná promotion ani submission.

[SHA256SUMS](SHA256SUMS) obsahuje identity všech pěti kandidátů. Souhrny a doslovné stdout jsou v [evidence/](evidence/); plné curves zůstávají v /tmp/qm-paired/harness/runs/. Ověřeno všech 35 receipt hashů proti konečným souborům, všechna okna končí nejpozději 4800 s.
