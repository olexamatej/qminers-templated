# R30M — skutečné fill markouty z replay logů

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](markout_measure.json) |
| Měření | [Hotovo](markout_measure.json) |
| Vyhodnocení | [Hotovo](markout_measure.json) |
| Začlenění | [Začleněno](markout_measure.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Předregistrace nové revize analytické evidence R30; parent T18 a R30.
Pouze TRAIN [8661,7200000000)us, dataset362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.
Vstupy skutečné immutable tracker request/outcome a ignorované fills/book_deltas logy,
žádný nový replay ani zdrojová tape. Při registraci měření ještě neproběhlo. Aktuální stav je v generované části nahoře.

Předem zmrazená diagnostika: h=100000/1000000/5000000us;
sign(fill_side)*(market_mid_at_fill_plus_h-fill_price), perlot i perfill;
as-of stav po všech událostech se stejným timestampem, bez extrapolace po actual_end.
Tři pevné bloky [8661,2400000000),[2400000000,4800000000),[4800000000,7200000000).
Budoucí target zůstává ve stejném bloku; vyřazení na hranici a missing rozlišit.
Nezávislé množství vzorků není počet fillů;60s časové cluster uncertainty.
Market-owned kniha ze skutečného běhu obsahuje vliv našich exekucí.
Mid markout není obchodní PnL; terminal sweep převzít a ověřit podle enginu.
Riziko, fees0,5ms FIFO a account se nemění; validation/test zavřené.

Přístup pouze do vlastního experimentového adresáře; coordinator registruje/integruje.

## 3. Results and decision

`R30M.prepare` and `R30M.measure` complete. This is a read-only postprocess of the four completed TRAIN replays below. The diagnostic read each immutable `request.json` and `outcome.json`, then only the corresponding `fills.csv` and `book_deltas.csv`; both CSV SHA-256 values matched the outcome. It did not read the source tape, `events.csv`, D02 market data, validation/test, or run a replay.

The stream reconstructs market-owned quantity by side and price. It excludes `owner=user` deltas from mid, nets all market deltas at each timestamp before querying, and asserts nonnegative quantity after each timestamp group. Targets use the state after deltas with `timestamp_us <= fill_timestamp_us + horizon`; no target exceeds `actual_end_us` or its fixed block end. Purges at the block edge take precedence over actual-end censoring. All four runs ended at `7199997241` us. No eligible in-block target was censored by actual_end; missing mid means either market-owned side was empty at target.

Every fill row passed the cash/inventory identity, and ledger totals matched each outcome. Terminal sweep values below are copied from the outcome and satisfy `cash + terminal_sweep_markout - breach_penalty = pnl` and `mark_price * inventory = terminal_sweep_markout`; they are not midpoint values. All fills were one lot, so per-fill and quantity-weighted per-lot means coincide. The 60-second cluster SE uses fill-time clusters and is descriptive; 40 clusters contribute to each reported cell.

| Candidate | Run | Fill rows / lots | Block fills (1 / 2 / 3) | Cash | Inventory | Outcome terminal sweep | Penalty | PnL |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |

| T18 | `20261107T123924222920Z-86e76db35419` | 17,572 / 17,572 | 5,866 / 5,822 / 5,884 | 22,942 | -2 | -20,106 | 0 | 2,836 |

| T20 | `20261107T125519628183Z-ea8aed8cea8e` | 16,440 / 16,440 | 5,502 / 5,411 / 5,527 | -18,514 | 2 | 20,104 | 0 | 1,590 |

| T21 | `20261107T125520781258Z-7582baa6c91c` | 2,647 / 2,647 | 875 / 882 / 890 | -129,599 | 13 | 130,676 | 0 | 1,077 |

| T22 | `20261107T125627781749Z-74ceb63b207e` | 2,120 / 2,120 | 717 / 705 / 698 | -19,877 | 2 | 20,104 | 0 | 227 |


Signed markout is `sign(fill side) * (mid_at_h - fill_price)` in ticks. `Purged / censored / missing` are counts; actual-end censoring counts only targets still inside the fixed block. Each cell reports per-fill and quantity-weighted per-lot mean ± 60-second cluster SE. `valid` shows fills/lots retained after the three exclusions.


### T18 — `20261107T123924222920Z-86e76db35419`

| Horizon | Block | Valid fills / lots | Mean per fill ± 60s SE (ticks) | Weighted per lot ± 60s SE (ticks) | Purged / censored / missing |
| ---: | ---: | ---: | ---: | ---: | ---: |


| 0.1s | 1 | 5,864 / 5,864 | 0.2162 ± 0.0065 | 0.2162 ± 0.0065 | 0 / 0 / 2 |

| 1s | 1 | 5,863 / 5,863 | 0.0719 ± 0.0129 | 0.0719 ± 0.0129 | 2 / 0 / 1 |

| 5s | 1 | 5,858 / 5,858 | 0.0796 ± 0.0234 | 0.0796 ± 0.0234 | 8 / 0 / 0 |

| 0.1s | 2 | 5,821 / 5,821 | 0.2237 ± 0.0059 | 0.2237 ± 0.0059 | 0 / 0 / 1 |

| 1s | 2 | 5,821 / 5,821 | 0.0873 ± 0.0115 | 0.0873 ± 0.0115 | 1 / 0 / 0 |

| 5s | 2 | 5,814 / 5,814 | 0.0744 ± 0.0215 | 0.0744 ± 0.0215 | 8 / 0 / 0 |

| 0.1s | 3 | 5,880 / 5,880 | 0.2105 ± 0.0056 | 0.2105 ± 0.0056 | 0 / 0 / 4 |

| 1s | 3 | 5,881 / 5,881 | 0.0907 ± 0.0116 | 0.0907 ± 0.0116 | 1 / 0 / 2 |

| 5s | 3 | 5,871 / 5,871 | 0.1182 ± 0.0237 | 0.1182 ± 0.0237 | 11 / 0 / 2 |


### T20 — `20261107T125519628183Z-ea8aed8cea8e`

| Horizon | Block | Valid fills / lots | Mean per fill ± 60s SE (ticks) | Weighted per lot ± 60s SE (ticks) | Purged / censored / missing |
| ---: | ---: | ---: | ---: | ---: | ---: |


| 0.1s | 1 | 5,500 / 5,500 | 0.2252 ± 0.0072 | 0.2252 ± 0.0072 | 0 / 0 / 2 |

| 1s | 1 | 5,499 / 5,499 | 0.0796 ± 0.0136 | 0.0796 ± 0.0136 | 2 / 0 / 1 |

| 5s | 1 | 5,494 / 5,494 | 0.0659 ± 0.0208 | 0.0659 ± 0.0208 | 8 / 0 / 0 |

| 0.1s | 2 | 5,410 / 5,410 | 0.2331 ± 0.0061 | 0.2331 ± 0.0061 | 0 / 0 / 1 |

| 1s | 2 | 5,410 / 5,410 | 0.0942 ± 0.0116 | 0.0942 ± 0.0116 | 1 / 0 / 0 |

| 5s | 2 | 5,403 / 5,403 | 0.0642 ± 0.0235 | 0.0642 ± 0.0235 | 8 / 0 / 0 |

| 0.1s | 3 | 5,523 / 5,523 | 0.2196 ± 0.0056 | 0.2196 ± 0.0056 | 0 / 0 / 4 |

| 1s | 3 | 5,524 / 5,524 | 0.1018 ± 0.0113 | 0.1018 ± 0.0113 | 1 / 0 / 2 |

| 5s | 3 | 5,515 / 5,515 | 0.1128 ± 0.0248 | 0.1128 ± 0.0248 | 11 / 0 / 1 |


### T21 — `20261107T125520781258Z-7582baa6c91c`

| Horizon | Block | Valid fills / lots | Mean per fill ± 60s SE (ticks) | Weighted per lot ± 60s SE (ticks) | Purged / censored / missing |
| ---: | ---: | ---: | ---: | ---: | ---: |


| 0.1s | 1 | 874 / 874 | 0.4090 ± 0.0142 | 0.4090 ± 0.0142 | 0 / 0 / 1 |

| 1s | 1 | 875 / 875 | 0.1983 ± 0.0363 | 0.1983 ± 0.0363 | 0 / 0 / 0 |

| 5s | 1 | 875 / 875 | 0.1749 ± 0.0722 | 0.1749 ± 0.0722 | 0 / 0 / 0 |

| 0.1s | 2 | 882 / 882 | 0.4031 ± 0.0146 | 0.4031 ± 0.0146 | 0 / 0 / 0 |

| 1s | 2 | 881 / 881 | 0.1958 ± 0.0372 | 0.1958 ± 0.0372 | 1 / 0 / 0 |

| 5s | 2 | 879 / 879 | 0.2457 ± 0.0752 | 0.2457 ± 0.0752 | 3 / 0 / 0 |

| 0.1s | 3 | 890 / 890 | 0.4096 ± 0.0142 | 0.4096 ± 0.0142 | 0 / 0 / 0 |

| 1s | 3 | 888 / 888 | 0.1802 ± 0.0349 | 0.1802 ± 0.0349 | 1 / 0 / 1 |

| 5s | 3 | 887 / 887 | 0.2531 ± 0.0783 | 0.2531 ± 0.0783 | 2 / 0 / 1 |


### T22 — `20261107T125627781749Z-74ceb63b207e`

| Horizon | Block | Valid fills / lots | Mean per fill ± 60s SE (ticks) | Weighted per lot ± 60s SE (ticks) | Purged / censored / missing |
| ---: | ---: | ---: | ---: | ---: | ---: |


| 0.1s | 1 | 717 / 717 | 0.1562 ± 0.0173 | 0.1562 ± 0.0173 | 0 / 0 / 0 |

| 1s | 1 | 716 / 716 | 0.0601 ± 0.0299 | 0.0601 ± 0.0299 | 1 / 0 / 0 |

| 5s | 1 | 714 / 714 | 0.0441 ± 0.0652 | 0.0441 ± 0.0652 | 3 / 0 / 0 |

| 0.1s | 2 | 705 / 705 | 0.1319 ± 0.0157 | 0.1319 ± 0.0157 | 0 / 0 / 0 |

| 1s | 2 | 704 / 704 | 0.0589 ± 0.0339 | 0.0589 ± 0.0339 | 1 / 0 / 0 |

| 5s | 2 | 704 / 704 | 0.1300 ± 0.0726 | 0.1300 ± 0.0726 | 1 / 0 / 0 |

| 0.1s | 3 | 698 / 698 | 0.1203 ± 0.0164 | 0.1203 ± 0.0164 | 0 / 0 / 0 |

| 1s | 3 | 697 / 697 | 0.0646 ± 0.0276 | 0.0646 ± 0.0276 | 0 / 0 / 1 |

| 5s | 3 | 697 / 697 | 0.1112 ± 0.0817 | 0.1112 ± 0.0817 | 0 / 0 / 1 |

Across all 36 run/horizon/block cells, the point estimate is positive. This describes markouts conditional on these candidates' fills and their own impacted replay paths; it does not show market-wide alpha, strategy PnL contribution, or unseen performance. Longer-horizon uncertainty is larger, and cells share runs and time clusters. The registered broader quote-availability question remains unmeasured here.

Artifacts: [stream diagnostic](stream_diagnostic.py), [machine-readable markout output](markout_measure.json), and [measurement handoff](handoff.measure.json). No tracker run or PnL was fabricated.
