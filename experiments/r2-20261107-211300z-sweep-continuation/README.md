# Sweep-continuation quote withdrawal above the volatility gate

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padi142 · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T211507319518Z-3873c3dd248a](../runs/20261107T211507319518Z-3873c3dd248a/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w0-h250-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 78532 | 6737 | 350 |
| [20261107T211507862384Z-fe56e32d1fc8](../runs/20261107T211507862384Z-fe56e32d1fc8/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w0-h250-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 73860 | 7430 | 350 |
| [20261107T211508240639Z-f8d502053834](../runs/20261107T211508240639Z-f8d502053834/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w0-h3000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 75762 | 4841 | 250 |
| [20261107T211519542683Z-8a658301e9bf](../runs/20261107T211519542683Z-8a658301e9bf/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w200-h3000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 72334 | 5278 | 350 |
| [20261107T211519545699Z-e28da43a93a1](../runs/20261107T211519545699Z-e28da43a93a1/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w200-h1000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 73939 | 4841 | 350 |
| [20261107T211520459471Z-910bad723a25](../runs/20261107T211520459471Z-910bad723a25/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w200-h1000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 69480 | 5032 | 350 |
| [20261107T211521123458Z-4be200ab5ccb](../runs/20261107T211521123458Z-4be200ab5ccb/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w200-h250-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 92424 | 4841 | 200 |
| [20261107T211521741027Z-a5816fa54ec4](../runs/20261107T211521741027Z-a5816fa54ec4/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w0-h3000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 73217 | 4841 | 300 |
| [20261107T211521763963Z-a9a9d0921dbf](../runs/20261107T211521763963Z-a9a9d0921dbf/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w0-h1000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 87082 | 4841 | 250 |
| [20261107T211521805806Z-fa87c5a93aa3](../runs/20261107T211521805806Z-fa87c5a93aa3/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w200-h250-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 94287 | 4750 | 250 |
| [20261107T211521890283Z-c299bf97aad9](../runs/20261107T211521890283Z-c299bf97aad9/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w0-h3000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 60778 | 5045 | 350 |
| [20261107T211522578735Z-cf26ece7730f](../runs/20261107T211522578735Z-cf26ece7730f/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w200-h1000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 82233 | 4750 | 250 |
| [20261107T211535119553Z-668922efe695](../runs/20261107T211535119553Z-668922efe695/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w0-h1000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 85024 | 4750 | 250 |
| [20261107T211536731626Z-79e433720e2e](../runs/20261107T211536731626Z-79e433720e2e/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w200-h3000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 72772 | 5032 | 250 |
| [20261107T211538018436Z-3f0f822ec84d](../runs/20261107T211538018436Z-3f0f822ec84d/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w200-h3000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 68024 | 4979 | 250 |
| [20261107T211538211600Z-028b2563baf9](../runs/20261107T211538211600Z-028b2563baf9/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w200-h250-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 90379 | 4841 | 200 |
| [20261107T211551638463Z-4cd8bc0e2c40](../runs/20261107T211551638463Z-4cd8bc0e2c40/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w0-h250-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 94976 | 4750 | 250 |
| [20261107T211553299182Z-2d09e61a6d49](../runs/20261107T211553299182Z-2d09e61a6d49/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w200-h3000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 57913 | 6204 | 150 |
| [20261107T211553373479Z-aea8cabd9435](../runs/20261107T211553373479Z-aea8cabd9435/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w0-h250-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 91869 | 4841 | 250 |
| [20261107T211554392781Z-9b0bc132f272](../runs/20261107T211554392781Z-9b0bc132f272/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w0-h250-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 96966 | 4750 | 250 |
| [20261107T211555603500Z-bf0f69ea1e13](../runs/20261107T211555603500Z-bf0f69ea1e13/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w0-h3000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 82775 | 4750 | 300 |
| [20261107T211602388356Z-2ba65c06aa35](../runs/20261107T211602388356Z-2ba65c06aa35/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w0-h1000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 91771 | 4750 | 250 |
| [20261107T211602570149Z-801f66b8c63d](../runs/20261107T211602570149Z-801f66b8c63d/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w0-h250-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 94694 | 4750 | 250 |
| [20261107T211603484969Z-452285e95bb1](../runs/20261107T211603484969Z-452285e95bb1/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w0-h1000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 88995 | 4750 | 350 |
| [20261107T211605851842Z-02f512953546](../runs/20261107T211605851842Z-02f512953546/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w200-h3000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 68904 | 4750 | 250 |
| [20261107T211606062403Z-a3a8c8c0e639](../runs/20261107T211606062403Z-a3a8c8c0e639/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w0-h3000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 82499 | 4750 | 350 |
| [20261107T211606220356Z-815252261305](../runs/20261107T211606220356Z-815252261305/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w0-h3000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 77885 | 4841 | 350 |
| [20261107T211607667797Z-c5a210881866](../runs/20261107T211607667797Z-c5a210881866/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w200-h1000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 88770 | 4750 | 250 |
| [20261107T211622974257Z-77a62946a692](../runs/20261107T211622974257Z-77a62946a692/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w0-h1000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 93552 | 4750 | 250 |
| [20261107T211636039966Z-ef6025ed1fe5](../runs/20261107T211636039966Z-ef6025ed1fe5/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w200-h3000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 53085 | 5092 | 350 |
| [20261107T211715851964Z-17ea1ae1752f](../runs/20261107T211715851964Z-17ea1ae1752f/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w0-h1000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 75193 | 4741 | 400 |
| [20261107T211715859856Z-b3593482a0b1](../runs/20261107T211715859856Z-b3593482a0b1/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w0-h3000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 67069 | 7139 | 200 |
| [20261107T211715867592Z-bf5e58c8ff0b](../runs/20261107T211715867592Z-bf5e58c8ff0b/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w0-h3000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 54471 | 8591 | 150 |
| [20261107T211726474234Z-f748f634a28d](../runs/20261107T211726474234Z-f748f634a28d/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w0-h250-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 90657 | 4750 | 250 |
| [20261107T211726482817Z-2e96bdeb9d61](../runs/20261107T211726482817Z-2e96bdeb9d61/outcome.json) | r2-20261107-211300z-sweep-continuation-baseline-vol | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 97133 | 4750 | 250 |
| [20261107T211726496091Z-fdaab51cf1da](../runs/20261107T211726496091Z-fdaab51cf1da/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w0-h1000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 56187 | 8005 | 200 |
| [20261107T211726518653Z-3b2b8c27e790](../runs/20261107T211726518653Z-3b2b8c27e790/outcome.json) | r2-20261107-211300z-sweep-continuation-disabled-parity | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 97133 | 4750 | 250 |
| [20261107T211736864953Z-325a32e02dde](../runs/20261107T211736864953Z-325a32e02dde/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w0-h1000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 64264 | 7666 | 400 |
| [20261107T211747100171Z-3a2c01bb0e69](../runs/20261107T211747100171Z-3a2c01bb0e69/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w200-h250-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 74562 | 5542 | 250 |
| [20261107T211747113188Z-0981c6532e88](../runs/20261107T211747113188Z-0981c6532e88/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w200-h250-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 85427 | 5164 | 300 |
| [20261107T211747182121Z-3138f804bd94](../runs/20261107T211747182121Z-3138f804bd94/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w200-h250-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 81748 | 5177 | 350 |
| [20261107T211756903591Z-fa0af0297441](../runs/20261107T211756903591Z-fa0af0297441/outcome.json) | r2-20261107-211300z-sweep-continuation-q300-w200-h1000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 60041 | 5367 | 250 |
| [20261107T211756911414Z-1b9fd49b6666](../runs/20261107T211756911414Z-1b9fd49b6666/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w0-h250-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 96324 | 4750 | 250 |
| [20261107T211756920023Z-fd43022ef21c](../runs/20261107T211756920023Z-fd43022ef21c/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w0-h250-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 93788 | 4841 | 250 |
| [20261107T211757067162Z-7b5264c7c8f6](../runs/20261107T211757067162Z-7b5264c7c8f6/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w0-h1000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 80508 | 4841 | 250 |
| [20261107T211808093239Z-cbf623c0fe23](../runs/20261107T211808093239Z-cbf623c0fe23/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w0-h3000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 70929 | 4990 | 300 |
| [20261107T211818202839Z-4504f465d0e4](../runs/20261107T211818202839Z-4504f465d0e4/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w200-h1000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 81903 | 4741 | 150 |
| [20261107T211818203074Z-732df3873a37](../runs/20261107T211818203074Z-732df3873a37/outcome.json) | r2-20261107-211300z-sweep-continuation-q600-w200-h1000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 76302 | 4963 | 150 |
| [20261107T211818206011Z-cf2f6a9ef4fd](../runs/20261107T211818206011Z-cf2f6a9ef4fd/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w200-h250-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 96419 | 4750 | 250 |
| [20261107T211828324941Z-41f5ad512888](../runs/20261107T211828324941Z-41f5ad512888/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w200-h250-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 93490 | 4841 | 250 |
| [20261107T211828492891Z-6ebbbbd04218](../runs/20261107T211828492891Z-6ebbbbd04218/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w200-h250-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 92952 | 4841 | 250 |
| [20261107T211828504639Z-1f8f1f39dd40](../runs/20261107T211828504639Z-1f8f1f39dd40/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w200-h1000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 86876 | 4841 | 250 |
| [20261107T211828645668Z-d2968139b3af](../runs/20261107T211828645668Z-d2968139b3af/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w200-h1000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 83376 | 4841 | 250 |
| [20261107T211838825897Z-31966d25dfc7](../runs/20261107T211838825897Z-31966d25dfc7/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w200-h3000-pull | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 83142 | 4841 | 250 |
| [20261107T211849783923Z-d8ff231a98c5](../runs/20261107T211849783923Z-d8ff231a98c5/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w200-h3000-sh0p5 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 77182 | 4841 | 300 |
| [20261107T211849787104Z-d3764e753630](../runs/20261107T211849787104Z-d3764e753630/outcome.json) | r2-20261107-211300z-sweep-continuation-q1000-w200-h3000-sh1 | Padi142 · claude-opus-5-5 · high | 88ff641e / train / walk-forward | Dokončeno | 69625 | 4841 | 350 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-211300z-sweep-continuation / 2 |
| Team member / model / reasoning effort | Padi142 / claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-211300z-sweep-continuation` |
| Created | 2026-11-07 21:13 UTC |
| Parent | [Volatility-aware HB5](../r2-20261107-202500z-hb5-vol-extension/README.md) (pull-all 10 s realized-vol gate) |
| Related, not duplicated | [shock recovery](../r2-20261107-210000z-shock-recovery/README.md), [spread gate](../r2-20261107-211000z-spread-vol-gate/README.md), [fill feedback](../r2-20261107-205000z-fill-feedback/README.md) (all symmetric or own-fill based); [channel break](../r2-20261107-205000z-channel-break-short/README.md) and [directional efficiency](../r2-20261107-204000z-directional-efficiency/README.md) (price-path triggers, not trade-size tails) |
| Baseline | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) SHA-256 `1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c`, remeasured on the same runner |

## 1. Hypothesis (written before any PnL measurement)

**If** the volatility-gated maker withdraws (or shifts away) the passive quote on the side a large one-directional aggressive sweep is heading into, for a short hold after the sweep, **then** walk-forward PnL improves over HB5-R2-VOL, **because** large sweeps are informed and continue by more than the half-spread, while the realized-volatility gate rarely fires on them.

Pre-measurement calibration ([calib.py](calibration/calib.py), [calib2.py](calibration/calib2.py)) used only the first fold's fit prefix `[67, 1350) s` with a no-trade observer. This is descriptive and involves no PnL or strategy run. Measurements were taken at callbacks where the 10 s realized volatility was ≤ 1.5, i.e. the gate was off. Signed forward midpoint move in the sweep direction, after a callback with aggressive market quantity Q:

| Q (lots, one callback) | n | E[sign·Δmid] 0.5 s | 2 s | 5 s | P(gate fires within 0.5 s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| ≥300 | 1050 | +0.65 | +0.75 | +0.69 | 0.7 % |
| ≥600 | 414 | +0.87 | +0.95 | +0.90 | 0.2 % |
| ≥1000 | 148 | +1.06 | +1.23 | +1.07 | 0.0 % |

Unconditional ungated E|Δmid| at 0.5 s is 0.47. Median aggressive quantity per trade-carrying callback is 59 lots and p99 is 1140. The continuation is quick, completes mostly within 0.5 s, and does not revert by 5 s. The forward move is measured from the post-trade snapshot, so the trade's own impact is excluded. Whether the HB25 linear forecast (which includes signed flow terms) already prices this tail is **unknown**. The PnL measurement decides it.

- Prediction target: none fitted. This is a fixed, causal, nonlinear tail rule on the current callback's `trades`. The HB25 forecast, `_features` AST and FEATS contract are untouched, and the runner's per-fold OLS refit is unchanged.
- What changes: one overlay, disabled by `SW_Q = 0`. The disabled copy must equal the baseline on every fold.
- Success criterion (same hurdle as the sibling campaigns): aggregate PnL ≥ max(1.05 × baseline, baseline + 1000), ≥3/5 paired fold wins, ≥4/5 positive folds, total penalty ≤ baseline + 500, max fold sampled drawdown ≤ 1.10 × baseline. Select the maximum PnL among passing configurations; within 2 %, prefer pull over shift, then larger Q. The selected file is re-uploaded once to confirm reproducibility. Failure of every configuration refutes the hypothesis for this execution use.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67, 3600000000)` µs only. The whole public tape was already economically explored by earlier experiments. No validation/test/full replay here.
- Protocol: remote HTTP runner ([runner/README.md](../../runner/README.md)), unchanged `expanding-walk-forward-v1`, 5 folds, initial fraction 0.375, extra embargo 0, scored `[1350000041, 3600000000)` in five ~450 s reset accounts, book/FIFO rebuilt from the market prefix, HB25 OLS refit per prefix via `--fit auto`.

## 2. Mechanism (proposed, unverified)

At each public callback, sum the quantities of `trades` with `taker_owner == 'market'`: aggressive buys (`book_side == 'ask'`) minus aggressive sells. With `SW_WIN_US > 0` the net is summed over a trailing window instead of the single callback. If |net| ≥ `SW_Q`, set `sw_dir = sign(net)` and `sw_until = now + SW_HOLD_US`. A newer trigger replaces the direction and extends the hold. While `now < sw_until`:

- `SW_PULL`: no passive quote on the side the sweep heads into (asks after a buy sweep, bids after a sell sweep). Existing quotes there are cancelled through the normal `_side(…, 0, …)` path. The other side is unchanged.
- `SW_SHIFT` (ticks): `fair += SW_SHIFT · sw_dir`, which moves both quotes with the sweep.

The volatility gate, takes, unwind, reservations and limits are unchanged. Our own IOC takes (`taker_owner == 'user'`) are excluded.

Frozen stage-1 grid (54): `SW_Q` {300, 600, 1000} × `SW_WIN_US` {0, 200 ms} × `SW_HOLD_US` {0.25, 1, 3 s} × mode {pull, shift 0.5, shift 1.0}. Controls: the baseline file and the disabled copy. Stage 2 is at most 18 configurations around the stage-1 leader: neighbouring Q/hold, and pull+shift combined. Total ≤ 74, all recorded.

Failure modes: the forecast may already absorb the sweep, which would make the overlay redundant. Pulling the with-flow side can forgo fills that would have reduced inventory. Continuation measured at the midpoint need not equal executable fill markout. One exposed public tape and five folds establish neither significance nor private performance.

## 3. Results

**Decision: archive.** All 56 remote evaluations completed: 280/280 scored folds, native backend, identical fold plan and execution config ([analyze.py](analyze.py) asserts these). The baseline remeasured at **97133** (29014, 25885, 13601, 13091, 15542; penalty 250; max sampled DD 4750). The disabled copy equals it on every fold. **0/54 overlay configurations beat the baseline, and none passes the criterion.** [Full table](RESULTS.md), [results.json](results.json); runner records are under `experiments/runs/` (IDs in [remote-jobs.json](remote-jobs.json)).

| Best per mode (all at hold 250 ms) | PnL | Δ | Paired wins |
| --- | ---: | ---: | ---: |
| pull, Q 1000, single callback | 96966 | −167 | 1/5 |
| shift 0.5, Q 1000 | 94976 | −2157 | 1/5 |
| shift 1.0, Q 1000 | 94694 | −2439 | 0/5 |

Observed: the damage grows monotonically with intervention. Lower Q, a longer hold (250 ms → 1 s → 3 s), the 200 ms window and shift instead of pull are each worse. The worst configuration is 53085 (Q 600, 200 ms window, 3 s hold, shift 1). Fills fall as the hold lengthens: 3181 at the best configuration, about 1500 at the worst. The best configuration is effectively the least-active one, so the registered stage 2 (≤18 configurations around the leader) would only refine a near-no-op. **Stage 2 was not run.**

Interpretation (hypotheses, not verified):
- The +0.9-tick midpoint continuation after sweeps is real on the prefix, but it is not adverse selection for our passive quotes. After a buy sweep the old asks are consumed. The touch, our re-quote and the HB25 forecast (signed flow `f100` is a feature) have already moved, so the continuation is mostly priced in.
- Pulling also costs queue position and spread capture on the side that would have filled at the new, higher prices.
- Midpoint continuation is not executable fill markout. A future attempt should measure the strategy's own post-sweep fill markouts (for example via the [observer](../r2-20261107-202539z-zx2-observer/README.md)) before designing an overlay.

What not to repeat: one-sided withdrawal or fair-shift on trade-size tails above the volatility gate. Reusable: the `_sweep` detector and its flags in [strategy.py](strategy.py) (disabled by default), and [prepare.py](prepare.py)/[remote_batch.py](remote_batch.py). The batch client now retries 409/429/502–504, because the shared runner answered 26 uploads with 429/502 while saturated. Those uploads were rejected before any job was created and were resubmitted.

No promotion, no validation/test/full replay, no organizer submission.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:13 / registration | Padi142 / claude-opus-5-5 / high | Prefix-only flow calibration; register hypothesis, grid, criterion | not run |
| 2026-11-07 21:25 / implementation + smoke | Padi142 / claude-opus-5-5 / high | [strategy.py](strategy.py) overlay; local Python-engine parity/smoke on prefix [600, 900) s with fixed R2-fit weights ([parity_smoke.py](calibration/parity_smoke.py)); 56 candidates published by [prepare.py](prepare.py) | Disabled copy equals baseline result exactly. Smoke (not the benchmark): baseline 15070; q600 pull h1s 12808, q600 shift 1 9996, q600 w200ms pull 11847, an early negative sign |
| 2026-11-07 21:15–21:22 / stage-1 grid | Padi142 / claude-opus-5-5 / high | 54 overlay configs + baseline + disabled parity on the remote runner (two passes; 26 gateway rejections resubmitted) | 56/56 completed; parity exact; 0/54 beat 97133 (best −167); stage 2 skipped; archive |
