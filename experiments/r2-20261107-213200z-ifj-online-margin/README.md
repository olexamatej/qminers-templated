# r2-20261107-213200z-ifj-online-margin — Causal realized-edge calibration

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-astra · high.

Stav práce přebíráme z [evidence kampaně](../../research/ifj_astra_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](IMPLEMENTATION.md) |
| Měření | [Hotovo](../../research/ifj_astra_20261107/RESULTS.md) |
| Vyhodnocení | [Hotovo](WAVE2.md) |
| Začlenění | Čeká |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [client-ifj-B2_g0.5_t120.0_r0](../runs/client-ifj-B2_g0.5_t120.0_r0/outcome.json) | B2_g0.5_t120.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171764 | 3311 | 250 |
| [client-ifj-B2_g0.5_t120.0_r1](../runs/client-ifj-B2_g0.5_t120.0_r1/outcome.json) | B2_g0.5_t120.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170611 | 3311 | 250 |
| [client-ifj-B2_g0.5_t30.0_r0](../runs/client-ifj-B2_g0.5_t30.0_r0/outcome.json) | B2_g0.5_t30.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170280 | 3039 | 200 |
| [client-ifj-B2_g0.5_t30.0_r1](../runs/client-ifj-B2_g0.5_t30.0_r1/outcome.json) | B2_g0.5_t30.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172491 | 3199 | 250 |
| [client-ifj-B2_g0.5_t300.0_r0](../runs/client-ifj-B2_g0.5_t300.0_r0/outcome.json) | B2_g0.5_t300.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 173101 | 3311 | 250 |
| [client-ifj-B2_g0.5_t300.0_r1](../runs/client-ifj-B2_g0.5_t300.0_r1/outcome.json) | B2_g0.5_t300.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170977 | 3311 | 250 |
| [client-ifj-B2_g0.5_t60_c0.05](../runs/client-ifj-B2_g0.5_t60_c0.05/outcome.json) | B2_g0.5_t60_c0.05 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171257 | 3311 | 250 |
| [client-ifj-B2_g0.5_t60_c0.1](../runs/client-ifj-B2_g0.5_t60_c0.1/outcome.json) | B2_g0.5_t60_c0.1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171760 | 3311 | 250 |
| [client-ifj-B2_g1.0_t120.0_r0](../runs/client-ifj-B2_g1.0_t120.0_r0/outcome.json) | B2_g1.0_t120.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171024 | 3199 | 150 |
| [client-ifj-B2_g1.0_t120.0_r1](../runs/client-ifj-B2_g1.0_t120.0_r1/outcome.json) | B2_g1.0_t120.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171912 | 3311 | 250 |
| [client-ifj-B2_g1.0_t30.0_r0](../runs/client-ifj-B2_g1.0_t30.0_r0/outcome.json) | B2_g1.0_t30.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 167275 | 3140 | 482.79 |
| [client-ifj-B2_g1.0_t30.0_r1](../runs/client-ifj-B2_g1.0_t30.0_r1/outcome.json) | B2_g1.0_t30.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 169074 | 3140 | 300 |
| [client-ifj-B2_g1.0_t300.0_r0](../runs/client-ifj-B2_g1.0_t300.0_r0/outcome.json) | B2_g1.0_t300.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171882 | 3311 | 250 |
| [client-ifj-B2_g1.0_t300.0_r1](../runs/client-ifj-B2_g1.0_t300.0_r1/outcome.json) | B2_g1.0_t300.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170866 | 3311 | 250 |
| [client-ifj-B2_g1.0_t60_c0.05](../runs/client-ifj-B2_g1.0_t60_c0.05/outcome.json) | B2_g1.0_t60_c0.05 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171277 | 3199 | 250 |
| [client-ifj-B2_g1.0_t60_c0.1](../runs/client-ifj-B2_g1.0_t60_c0.1/outcome.json) | B2_g1.0_t60_c0.1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172826 | 3199 | 250 |
| [client-ifj-B2_g1.5_t120.0_r0](../runs/client-ifj-B2_g1.5_t120.0_r0/outcome.json) | B2_g1.5_t120.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171007 | 3039 | 150 |
| [client-ifj-B2_g1.5_t120.0_r1](../runs/client-ifj-B2_g1.5_t120.0_r1/outcome.json) | B2_g1.5_t120.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171611 | 3199 | 250 |
| [client-ifj-B2_g1.5_t30.0_r0](../runs/client-ifj-B2_g1.5_t30.0_r0/outcome.json) | B2_g1.5_t30.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 164222 | 3063 | 656.44 |
| [client-ifj-B2_g1.5_t30.0_r1](../runs/client-ifj-B2_g1.5_t30.0_r1/outcome.json) | B2_g1.5_t30.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 168783 | 3063 | 632.79 |
| [client-ifj-B2_g1.5_t300.0_r0](../runs/client-ifj-B2_g1.5_t300.0_r0/outcome.json) | B2_g1.5_t300.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171143 | 3311 | 250 |
| [client-ifj-B2_g1.5_t300.0_r1](../runs/client-ifj-B2_g1.5_t300.0_r1/outcome.json) | B2_g1.5_t300.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170513 | 3311 | 250 |
| [client-ifj-B2_g1.5_t60_c0.05](../runs/client-ifj-B2_g1.5_t60_c0.05/outcome.json) | B2_g1.5_t60_c0.05 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 169792 | 3039 | 250 |
| [client-ifj-B2_g1.5_t60_c0.1](../runs/client-ifj-B2_g1.5_t60_c0.1/outcome.json) | B2_g1.5_t60_c0.1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170967 | 3039 | 300 |
| [client-ifj-B_01_g0.25_t2.0_c0.25_r0](../runs/client-ifj-B_01_g0.25_t2.0_c0.25_r0/outcome.json) | B_01_g0.25_t2.0_c0.25_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 166351 | 3402 | 323.65 |
| [client-ifj-B_02_g0.25_t2.0_c0.25_r1](../runs/client-ifj-B_02_g0.25_t2.0_c0.25_r1/outcome.json) | B_02_g0.25_t2.0_c0.25_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 165357 | 3342 | 532.79 |
| [client-ifj-B_03_g0.25_t2.0_c0.5_r0](../runs/client-ifj-B_03_g0.25_t2.0_c0.5_r0/outcome.json) | B_03_g0.25_t2.0_c0.5_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 166132 | 3402 | 323.65 |
| [client-ifj-B_04_g0.25_t2.0_c0.5_r1](../runs/client-ifj-B_04_g0.25_t2.0_c0.5_r1/outcome.json) | B_04_g0.25_t2.0_c0.5_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 165357 | 3342 | 532.79 |
| [client-ifj-B_05_g0.25_t2.0_c1.0_r0](../runs/client-ifj-B_05_g0.25_t2.0_c1.0_r0/outcome.json) | B_05_g0.25_t2.0_c1.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 166132 | 3402 | 323.65 |
| [client-ifj-B_06_g0.25_t2.0_c1.0_r1](../runs/client-ifj-B_06_g0.25_t2.0_c1.0_r1/outcome.json) | B_06_g0.25_t2.0_c1.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 165357 | 3342 | 532.79 |
| [client-ifj-B_07_g0.25_t2.0_c2.0_r0](../runs/client-ifj-B_07_g0.25_t2.0_c2.0_r0/outcome.json) | B_07_g0.25_t2.0_c2.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 166132 | 3402 | 323.65 |
| [client-ifj-B_08_g0.25_t2.0_c2.0_r1](../runs/client-ifj-B_08_g0.25_t2.0_c2.0_r1/outcome.json) | B_08_g0.25_t2.0_c2.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 165357 | 3342 | 532.79 |
| [client-ifj-B_09_g0.25_t10.0_c0.25_r0](../runs/client-ifj-B_09_g0.25_t10.0_c0.25_r0/outcome.json) | B_09_g0.25_t10.0_c0.25_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171590 | 3311 | 200 |
| [client-ifj-B_10_g0.25_t10.0_c0.25_r1](../runs/client-ifj-B_10_g0.25_t10.0_c0.25_r1/outcome.json) | B_10_g0.25_t10.0_c0.25_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170504 | 3039 | 250 |
| [client-ifj-B_11_g0.25_t10.0_c0.5_r0](../runs/client-ifj-B_11_g0.25_t10.0_c0.5_r0/outcome.json) | B_11_g0.25_t10.0_c0.5_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171590 | 3311 | 200 |
| [client-ifj-B_12_g0.25_t10.0_c0.5_r1](../runs/client-ifj-B_12_g0.25_t10.0_c0.5_r1/outcome.json) | B_12_g0.25_t10.0_c0.5_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170504 | 3039 | 250 |
| [client-ifj-B_13_g0.25_t10.0_c1.0_r0](../runs/client-ifj-B_13_g0.25_t10.0_c1.0_r0/outcome.json) | B_13_g0.25_t10.0_c1.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171590 | 3311 | 200 |
| [client-ifj-B_14_g0.25_t10.0_c1.0_r1](../runs/client-ifj-B_14_g0.25_t10.0_c1.0_r1/outcome.json) | B_14_g0.25_t10.0_c1.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170504 | 3039 | 250 |
| [client-ifj-B_15_g0.25_t10.0_c2.0_r0](../runs/client-ifj-B_15_g0.25_t10.0_c2.0_r0/outcome.json) | B_15_g0.25_t10.0_c2.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171590 | 3311 | 200 |
| [client-ifj-B_16_g0.25_t10.0_c2.0_r1](../runs/client-ifj-B_16_g0.25_t10.0_c2.0_r1/outcome.json) | B_16_g0.25_t10.0_c2.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170504 | 3039 | 250 |
| [client-ifj-B_17_g0.25_t60.0_c0.25_r0](../runs/client-ifj-B_17_g0.25_t60.0_c0.25_r0/outcome.json) | B_17_g0.25_t60.0_c0.25_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172054 | 3311 | 250 |
| [client-ifj-B_18_g0.25_t60.0_c0.25_r1](../runs/client-ifj-B_18_g0.25_t60.0_c0.25_r1/outcome.json) | B_18_g0.25_t60.0_c0.25_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170774 | 3311 | 250 |
| [client-ifj-B_19_g0.25_t60.0_c0.5_r0](../runs/client-ifj-B_19_g0.25_t60.0_c0.5_r0/outcome.json) | B_19_g0.25_t60.0_c0.5_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172054 | 3311 | 250 |
| [client-ifj-B_20_g0.25_t60.0_c0.5_r1](../runs/client-ifj-B_20_g0.25_t60.0_c0.5_r1/outcome.json) | B_20_g0.25_t60.0_c0.5_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170774 | 3311 | 250 |
| [client-ifj-B_21_g0.25_t60.0_c1.0_r0](../runs/client-ifj-B_21_g0.25_t60.0_c1.0_r0/outcome.json) | B_21_g0.25_t60.0_c1.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172054 | 3311 | 250 |
| [client-ifj-B_22_g0.25_t60.0_c1.0_r1](../runs/client-ifj-B_22_g0.25_t60.0_c1.0_r1/outcome.json) | B_22_g0.25_t60.0_c1.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170774 | 3311 | 250 |
| [client-ifj-B_23_g0.25_t60.0_c2.0_r0](../runs/client-ifj-B_23_g0.25_t60.0_c2.0_r0/outcome.json) | B_23_g0.25_t60.0_c2.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172054 | 3311 | 250 |
| [client-ifj-B_24_g0.25_t60.0_c2.0_r1](../runs/client-ifj-B_24_g0.25_t60.0_c2.0_r1/outcome.json) | B_24_g0.25_t60.0_c2.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170774 | 3311 | 250 |
| [client-ifj-B_25_g0.5_t2.0_c0.25_r0](../runs/client-ifj-B_25_g0.5_t2.0_c0.25_r0/outcome.json) | B_25_g0.5_t2.0_c0.25_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 162718 | 3402 | 482.79 |
| [client-ifj-B_26_g0.5_t2.0_c0.25_r1](../runs/client-ifj-B_26_g0.5_t2.0_c0.25_r1/outcome.json) | B_26_g0.5_t2.0_c0.25_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 161356 | 3342 | 350 |
| [client-ifj-B_27_g0.5_t2.0_c0.5_r0](../runs/client-ifj-B_27_g0.5_t2.0_c0.5_r0/outcome.json) | B_27_g0.5_t2.0_c0.5_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 162502 | 3402 | 532.79 |
| [client-ifj-B_28_g0.5_t2.0_c0.5_r1](../runs/client-ifj-B_28_g0.5_t2.0_c0.5_r1/outcome.json) | B_28_g0.5_t2.0_c0.5_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 160567 | 3342 | 350 |
| [client-ifj-B_29_g0.5_t2.0_c1.0_r0](../runs/client-ifj-B_29_g0.5_t2.0_c1.0_r0/outcome.json) | B_29_g0.5_t2.0_c1.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 162502 | 3402 | 532.79 |
| [client-ifj-B_30_g0.5_t2.0_c1.0_r1](../runs/client-ifj-B_30_g0.5_t2.0_c1.0_r1/outcome.json) | B_30_g0.5_t2.0_c1.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 160567 | 3342 | 350 |
| [client-ifj-B_31_g0.5_t2.0_c2.0_r0](../runs/client-ifj-B_31_g0.5_t2.0_c2.0_r0/outcome.json) | B_31_g0.5_t2.0_c2.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 162502 | 3402 | 532.79 |
| [client-ifj-B_32_g0.5_t2.0_c2.0_r1](../runs/client-ifj-B_32_g0.5_t2.0_c2.0_r1/outcome.json) | B_32_g0.5_t2.0_c2.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 160567 | 3342 | 350 |
| [client-ifj-B_33_g0.5_t10.0_c0.25_r0](../runs/client-ifj-B_33_g0.5_t10.0_c0.25_r0/outcome.json) | B_33_g0.5_t10.0_c0.25_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 167073 | 3039 | 606.44 |
| [client-ifj-B_34_g0.5_t10.0_c0.25_r1](../runs/client-ifj-B_34_g0.5_t10.0_c0.25_r1/outcome.json) | B_34_g0.5_t10.0_c0.25_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 169086 | 3140 | 532.79 |
| [client-ifj-B_35_g0.5_t10.0_c0.5_r0](../runs/client-ifj-B_35_g0.5_t10.0_c0.5_r0/outcome.json) | B_35_g0.5_t10.0_c0.5_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 166270 | 3039 | 606.44 |
| [client-ifj-B_36_g0.5_t10.0_c0.5_r1](../runs/client-ifj-B_36_g0.5_t10.0_c0.5_r1/outcome.json) | B_36_g0.5_t10.0_c0.5_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 169086 | 3140 | 532.79 |
| [client-ifj-B_37_g0.5_t10.0_c1.0_r0](../runs/client-ifj-B_37_g0.5_t10.0_c1.0_r0/outcome.json) | B_37_g0.5_t10.0_c1.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 166270 | 3039 | 606.44 |
| [client-ifj-B_38_g0.5_t10.0_c1.0_r1](../runs/client-ifj-B_38_g0.5_t10.0_c1.0_r1/outcome.json) | B_38_g0.5_t10.0_c1.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 169086 | 3140 | 532.79 |
| [client-ifj-B_39_g0.5_t10.0_c2.0_r0](../runs/client-ifj-B_39_g0.5_t10.0_c2.0_r0/outcome.json) | B_39_g0.5_t10.0_c2.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 166270 | 3039 | 606.44 |
| [client-ifj-B_40_g0.5_t10.0_c2.0_r1](../runs/client-ifj-B_40_g0.5_t10.0_c2.0_r1/outcome.json) | B_40_g0.5_t10.0_c2.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 169086 | 3140 | 532.79 |
| [client-ifj-B_41_g0.5_t60.0_c0.25_r0](../runs/client-ifj-B_41_g0.5_t60.0_c0.25_r0/outcome.json) | B_41_g0.5_t60.0_c0.25_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172231 | 3311 | 150 |
| [client-ifj-B_42_g0.5_t60.0_c0.25_r1](../runs/client-ifj-B_42_g0.5_t60.0_c0.25_r1/outcome.json) | B_42_g0.5_t60.0_c0.25_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171760 | 3311 | 250 |
| [client-ifj-B_43_g0.5_t60.0_c0.5_r0](../runs/client-ifj-B_43_g0.5_t60.0_c0.5_r0/outcome.json) | B_43_g0.5_t60.0_c0.5_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172231 | 3311 | 150 |
| [client-ifj-B_44_g0.5_t60.0_c0.5_r1](../runs/client-ifj-B_44_g0.5_t60.0_c0.5_r1/outcome.json) | B_44_g0.5_t60.0_c0.5_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171760 | 3311 | 250 |
| [client-ifj-B_45_g0.5_t60.0_c1.0_r0](../runs/client-ifj-B_45_g0.5_t60.0_c1.0_r0/outcome.json) | B_45_g0.5_t60.0_c1.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172231 | 3311 | 150 |
| [client-ifj-B_46_g0.5_t60.0_c1.0_r1](../runs/client-ifj-B_46_g0.5_t60.0_c1.0_r1/outcome.json) | B_46_g0.5_t60.0_c1.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171760 | 3311 | 250 |
| [client-ifj-B_47_g0.5_t60.0_c2.0_r0](../runs/client-ifj-B_47_g0.5_t60.0_c2.0_r0/outcome.json) | B_47_g0.5_t60.0_c2.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172231 | 3311 | 150 |
| [client-ifj-B_48_g0.5_t60.0_c2.0_r1](../runs/client-ifj-B_48_g0.5_t60.0_c2.0_r1/outcome.json) | B_48_g0.5_t60.0_c2.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171760 | 3311 | 250 |
| [client-ifj-B_49_g1.0_t2.0_c0.25_r0](../runs/client-ifj-B_49_g1.0_t2.0_c0.25_r0/outcome.json) | B_49_g1.0_t2.0_c0.25_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 159048 | 3402 | 200 |
| [client-ifj-B_50_g1.0_t2.0_c0.25_r1](../runs/client-ifj-B_50_g1.0_t2.0_c0.25_r1/outcome.json) | B_50_g1.0_t2.0_c0.25_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 156116 | 3342 | 384.84 |
| [client-ifj-B_51_g1.0_t2.0_c0.5_r0](../runs/client-ifj-B_51_g1.0_t2.0_c0.5_r0/outcome.json) | B_51_g1.0_t2.0_c0.5_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 150739 | 4807 | 228.1 |
| [client-ifj-B_52_g1.0_t2.0_c0.5_r1](../runs/client-ifj-B_52_g1.0_t2.0_c0.5_r1/outcome.json) | B_52_g1.0_t2.0_c0.5_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 147918 | 3342 | 650.01 |
| [client-ifj-B_53_g1.0_t2.0_c1.0_r0](../runs/client-ifj-B_53_g1.0_t2.0_c1.0_r0/outcome.json) | B_53_g1.0_t2.0_c1.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 150424 | 4807 | 228.1 |
| [client-ifj-B_54_g1.0_t2.0_c1.0_r1](../runs/client-ifj-B_54_g1.0_t2.0_c1.0_r1/outcome.json) | B_54_g1.0_t2.0_c1.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 147710 | 3342 | 650.01 |
| [client-ifj-B_55_g1.0_t2.0_c2.0_r0](../runs/client-ifj-B_55_g1.0_t2.0_c2.0_r0/outcome.json) | B_55_g1.0_t2.0_c2.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 150957 | 4807 | 228.1 |
| [client-ifj-B_56_g1.0_t2.0_c2.0_r1](../runs/client-ifj-B_56_g1.0_t2.0_c2.0_r1/outcome.json) | B_56_g1.0_t2.0_c2.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 148108 | 3342 | 650.01 |
| [client-ifj-B_57_g1.0_t10.0_c0.25_r0](../runs/client-ifj-B_57_g1.0_t10.0_c0.25_r0/outcome.json) | B_57_g1.0_t10.0_c0.25_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 163061 | 3039 | 373.65 |
| [client-ifj-B_58_g1.0_t10.0_c0.25_r1](../runs/client-ifj-B_58_g1.0_t10.0_c0.25_r1/outcome.json) | B_58_g1.0_t10.0_c0.25_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 161732 | 3063 | 400 |
| [client-ifj-B_59_g1.0_t10.0_c0.5_r0](../runs/client-ifj-B_59_g1.0_t10.0_c0.5_r0/outcome.json) | B_59_g1.0_t10.0_c0.5_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 158507 | 3039 | 373.65 |
| [client-ifj-B_60_g1.0_t10.0_c0.5_r1](../runs/client-ifj-B_60_g1.0_t10.0_c0.5_r1/outcome.json) | B_60_g1.0_t10.0_c0.5_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 161799 | 3063 | 400 |
| [client-ifj-B_61_g1.0_t10.0_c1.0_r0](../runs/client-ifj-B_61_g1.0_t10.0_c1.0_r0/outcome.json) | B_61_g1.0_t10.0_c1.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 158507 | 3039 | 373.65 |
| [client-ifj-B_62_g1.0_t10.0_c1.0_r1](../runs/client-ifj-B_62_g1.0_t10.0_c1.0_r1/outcome.json) | B_62_g1.0_t10.0_c1.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 161799 | 3063 | 400 |
| [client-ifj-B_63_g1.0_t10.0_c2.0_r0](../runs/client-ifj-B_63_g1.0_t10.0_c2.0_r0/outcome.json) | B_63_g1.0_t10.0_c2.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 158507 | 3039 | 373.65 |
| [client-ifj-B_64_g1.0_t10.0_c2.0_r1](../runs/client-ifj-B_64_g1.0_t10.0_c2.0_r1/outcome.json) | B_64_g1.0_t10.0_c2.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 161799 | 3063 | 400 |
| [client-ifj-B_65_g1.0_t60.0_c0.25_r0](../runs/client-ifj-B_65_g1.0_t60.0_c0.25_r0/outcome.json) | B_65_g1.0_t60.0_c0.25_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 170722 | 3039 | 200 |
| [client-ifj-B_66_g1.0_t60.0_c0.25_r1](../runs/client-ifj-B_66_g1.0_t60.0_c0.25_r1/outcome.json) | B_66_g1.0_t60.0_c0.25_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172826 | 3199 | 250 |
| [client-ifj-B_67_g1.0_t60.0_c0.5_r0](../runs/client-ifj-B_67_g1.0_t60.0_c0.5_r0/outcome.json) | B_67_g1.0_t60.0_c0.5_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 168188 | 3039 | 200 |
| [client-ifj-B_68_g1.0_t60.0_c0.5_r1](../runs/client-ifj-B_68_g1.0_t60.0_c0.5_r1/outcome.json) | B_68_g1.0_t60.0_c0.5_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172826 | 3199 | 250 |
| [client-ifj-B_69_g1.0_t60.0_c1.0_r0](../runs/client-ifj-B_69_g1.0_t60.0_c1.0_r0/outcome.json) | B_69_g1.0_t60.0_c1.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 168188 | 3039 | 200 |
| [client-ifj-B_70_g1.0_t60.0_c1.0_r1](../runs/client-ifj-B_70_g1.0_t60.0_c1.0_r1/outcome.json) | B_70_g1.0_t60.0_c1.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172826 | 3199 | 250 |
| [client-ifj-B_71_g1.0_t60.0_c2.0_r0](../runs/client-ifj-B_71_g1.0_t60.0_c2.0_r0/outcome.json) | B_71_g1.0_t60.0_c2.0_r0 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 168188 | 3039 | 200 |
| [client-ifj-B_72_g1.0_t60.0_c2.0_r1](../runs/client-ifj-B_72_g1.0_t60.0_c2.0_r1/outcome.json) | B_72_g1.0_t60.0_c2.0_r1 | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 172826 | 3199 | 250 |
| [client-ifj-B_control_disabled](../runs/client-ifj-B_control_disabled/outcome.json) | B_control_disabled | Dominik Huml · gpt-6-astra · high | 88ff641e / train / walk-forward | Dokončeno | 171682 | 3311 | 250 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Attribution: Dominik Huml / gpt-6-astra / high. Branch: `experiments/r2-ifj-astra-20261107`.
Parent: [IFJ](../r2-20261107-205200z-insert-fair-jump-mm/README.md), base commit `4139a959b670905be7a3e971240eac216bfc7188`; submitted strategy SHA256 `e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b`.

## Hypothesis (preregistered before measurement)

Keep original fixed coefficients and adapt IOC margins using only matured forward markouts observed online in each fold, optionally separated by calm/gated state. No offline fold refit or future fold coefficients.

Compare to a fresh exact IFJ baseline (historical WF 171682, folds 31793/51006/40462/23242/25179, penalty 250). Success: aggregate >= 1.02 times fresh baseline, >=4/5 paired fold wins, total penalty <= baseline+250, maximum fold sampled drawdown <=1.15 times baseline. Smaller improvements remain development candidates, not qualified promotions. Report volume, ending inventory and inventory quantiles as well. Freeze and exactly repeat any qualifying source. All attempts, failures and negative families remain discoverable.

## Mechanism and protocol

Keep original fixed coefficients and adapt IOC margins using only matured forward markouts observed online in each fold, optionally separated by calm/gated state. No offline fold refit or future fold coefficients.

Only remote upload runner, wrapping `experiment.py run --config ...`: expanding-walk-forward-v1, five folds, initial fraction .375, locked Round2 train [67,3600000000) us, dataset SHA256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Fresh account and online state per fold; book reconstructed from market-only prefix. Original fixed IFJ OLS coefficients trained on first 1350s, label horizon .5s, remain unchanged. No claim of per-prefix refit. Preserve fit source/label boundaries from parent; no new fit artifacts.

Shared campaign budget: at most 360 submitted evaluations, initial wave up to 216 diverse variants across A/B/C, then up to 120 adaptive variants/combinations and 24 baselines/controls/repeats. Specific parameter manifests and exact source hashes are frozen before each wave. Single client owns bounded inflight (max 30, reduced by live capacity); backoff 409/429. No local economic substitute.

Verification: disabled controls must reproduce baseline fold metrics; synthetic examples check marginal price/side symmetry, causal maturity and cooldown behavior; exact source hashes and native backend must be checked. Economic criteria require remote fold measurements, not unit tests.

User exception on 2026-11-07: now explicitly requests a continuous full-public-R2 replay for every candidate as well as WF results. Full-tape data are exposed development data, never independent holdout. Selection protocol remains train WF. The verified API currently exposes only five-fold evaluation; full-tape metrics stay unavailable with this reason unless compatible remote support becomes available. Never equate sum of folds to full-tape PnL. No competition submission.

## Actual results

Not run at registration. Exact uploaded source, client receipt, job/run IDs and complete returned JSON will be retained. Endpoint does not currently export original filesystem receipts; returned evidence is explicitly labelled client-received, never fabricated as an original request.

## Progress

- 2026-11-07 preregistration: Dominik Huml / gpt-6-astra / high; no new economic measurements yet.

## Measured conclusion

See [WAVE2.md](WAVE2.md) and the [complete campaign table](../../research/ifj_astra_20261107/RESULTS.md). Decision: archive; failed the preregistered improvement gate despite minor positive variants. All attempts retained.
