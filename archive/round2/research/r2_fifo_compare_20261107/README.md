# R2 train FIFO comparison

Attribution: Dominik Huml / `gpt-6.1-sol` / low. Date: 2026-11-07.

Offline accounting of the nine supplied complete flat-start R2 train replay ledgers. No replay, fitting, parameter search or strategy change was performed. This is a diagnostic comparison of existing evidence, not a new strategy experiment or promotion.

Policies supplied by the lead: `hb5` = HB5 fixed; `tsl0` = `TSL_MIN_US=0`; `tc` = TSL0 with `CAL_MODE=0`; `vol21` = TSL0 with passive edge +1 tick when trailing 10 s sum of absolute midpoint changes exceeds 21. Policy labels are supplied descriptions, not independently inferred from trades. Only HB5 has a supplied fold 1 ledger; no missing combinations were replayed.

All nine ledgers PASS exact reconciliation of final inventory, cash, traded lots and distinct filled user order IDs against their own `result.json`. Each `fifo_<name>.json` retains the four observed/expected values and input hash. `compare.csv` retains unrounded metrics.

| Log | L lots | S lots | L PnL/lot | S PnL/lot | L hold s | S hold s | Mean abs I | Edge frac | Cross zero | Maker reduce/increase | Taker reduce/increase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hb5-f1 | 23298 | 23104 | 0.5165 | 0.1893 | 0.7192 | 0.7821 | 77.4430 | 0.5506 | 473 | 41170/41586 | 5232/4916 |
| hb5-f2 | 27090 | 28286 | -0.4425 | -0.5320 | 0.6023 | 0.6750 | 78.7061 | 0.5837 | 557 | 49402/49488 | 5974/5896 |
| hb5-f3 | 22850 | 24629 | -0.2112 | -0.2090 | 0.7627 | 0.7032 | 77.5693 | 0.5298 | 477 | 43684/44022 | 3795/3557 |
| tc-f2 | 28347 | 29574 | -0.3093 | -0.3893 | 0.5710 | 0.6475 | 78.5404 | 0.5833 | 583 | 48735/49317 | 9186/8612 |
| tc-f3 | 25399 | 26567 | -0.0180 | -0.0460 | 0.6971 | 0.6339 | 77.1295 | 0.5294 | 530 | 43210/43501 | 8756/8565 |
| tsl0-f2 | 28347 | 29574 | -0.3093 | -0.3893 | 0.5710 | 0.6475 | 78.5404 | 0.5833 | 583 | 48735/49317 | 9186/8612 |
| tsl0-f3 | 23978 | 25482 | -0.0701 | -0.0852 | 0.7182 | 0.6824 | 77.2716 | 0.5247 | 502 | 43993/44563 | 5467/4997 |
| vol21-f2 | 17291 | 18228 | -0.1751 | -0.2728 | 1.0023 | 1.0790 | 82.2415 | 0.6550 | 359 | 29051/29146 | 6468/6381 |
| vol21-f3 | 18121 | 19518 | 0.1815 | 0.1547 | 1.0332 | 0.8815 | 80.1937 | 0.5875 | 379 | 33701/33632 | 3938/4107 |

Long and short metrics describe closed FIFO lots. Holding times are quantity weighted. PnL per lot is in price ticks. Mean absolute inventory and edge fraction use the full account interval from `summary.start_us` through `summary.engine_final_us`, including flat prefix and pending-action tail. Edge means exact occupancy at +100 or -100. Cross-zero fills require a strict sign change; a fill ending at zero does not count. Reduce/increase quantities split a crossing fill at zero.

FIFO PnL is not simulator PnL: this attribution excludes penalties and terminal liquidation valuation, and leaves open lots right-censored. Differences across policies do not establish causality. Compare only common folds; these diagnostics do not establish statistical significance or economic superiority.

Verification: the analyzer's four unittest cases passed, including 100 seeded accounting histories, time scaling and mirror properties. Isolated unittest discovery initially failed because `research` was absent from `sys.path`; rerunning with the read-only lead root explicitly inserted passed. Saved-artifact checks also passed for all nine outputs: inventory-duration conservation, traded lots = twice closed lots plus open lots, and cash plus signed open cost basis = realized FIFO PnL. `git diff --check` passed. Analysis CLI used `python3 -I` for every ledger. All market windows end at or before 3600 s (locked R2 train). Engine tails are retained as recorded, rather than clipped. No validation or test logs were read.

Source analyzer: `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py`.
Analyzer SHA-256: `7be4867164e819efc300906f74133e145201469ab9adb467ac98f07ea55fc5a0`.
Lead Git HEAD at analysis: `e10c49304fb729a5c3534a0e21aa9dad4e50ab0f`.
Python: `3.12.3`.

Reproduction commands and source receipts (paths refer to the supplied read-only lead checkout):

```json
[
  {
    "name": "hb5-f1",
    "command": [
      "python3",
      "-I",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py",
      "--trades",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if/hb5-f1/trades.csv",
      "--start-us",
      "1350000041",
      "--end-us",
      "1800005001"
    ],
    "summary_sha256": "aef50e1c2876808e0005d3357b3a4c9b20c1b963aa641e7f1a4be815efe87ecf",
    "trades_sha256": "5d30bf61cd85b2608e23c548bb5257cffc001430e490f9685b81871cad98b8ec",
    "result_sha256": "2e6d96822464b1193120bff756c8ee29608f134480a28ff8c8ce4ef5f613eaab",
    "checks": {
      "final_inventory": {
        "analyzer": 100,
        "result": 100,
        "pass_check": true
      },
      "cash": {
        "analyzer": -974793,
        "result": -974793.0,
        "pass_check": true
      },
      "traded_lots": {
        "analyzer": 92904,
        "result": 92904,
        "pass_check": true
      },
      "distinct_filled_order_ids": {
        "analyzer": 918,
        "result": 918,
        "pass_check": true
      }
    }
  },
  {
    "name": "hb5-f2",
    "command": [
      "python3",
      "-I",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py",
      "--trades",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if/hb5-f2/trades.csv",
      "--start-us",
      "1800000032",
      "--end-us",
      "2249997460"
    ],
    "summary_sha256": "10e9dc204a6d616621c8cd937afcc99d8f252965f8315431f046b1492e605702",
    "trades_sha256": "287b5abcada9176a64ac5c16cfa9abd34654b27742038b64f5689ced0696ba1a",
    "result_sha256": "81dc8465ec6a035eb019608f8d0e2380065547ec94c80d6dbde25ca269d9d924",
    "checks": {
      "final_inventory": {
        "analyzer": -8,
        "result": -8,
        "pass_check": true
      },
      "cash": {
        "analyzer": 52486,
        "result": 52486.0,
        "pass_check": true
      },
      "traded_lots": {
        "analyzer": 110760,
        "result": 110760,
        "pass_check": true
      },
      "distinct_filled_order_ids": {
        "analyzer": 1120,
        "result": 1120,
        "pass_check": true
      }
    }
  },
  {
    "name": "hb5-f3",
    "command": [
      "python3",
      "-I",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py",
      "--trades",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if/hb5-f3/trades.csv",
      "--start-us",
      "2250000024",
      "--end-us",
      "2699997440"
    ],
    "summary_sha256": "d335f75fea6fb32ba884b6ce631e739df7cf2bc7330e3e6797d296710972909d",
    "trades_sha256": "56ac5dc3b73ba160e30508089496a70f26ccf92f229d263c6a5bf79f848c5c8b",
    "result_sha256": "4f68819218f72d336fc8e95b94670b707107d26e58d8ae914c5854e029a5672c",
    "checks": {
      "final_inventory": {
        "analyzer": -100,
        "result": -100,
        "pass_check": true
      },
      "cash": {
        "analyzer": 987027,
        "result": 987027.0,
        "pass_check": true
      },
      "traded_lots": {
        "analyzer": 95058,
        "result": 95058,
        "pass_check": true
      },
      "distinct_filled_order_ids": {
        "analyzer": 1001,
        "result": 1001,
        "pass_check": true
      }
    }
  },
  {
    "name": "tc-f2",
    "command": [
      "python3",
      "-I",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py",
      "--trades",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if/tc-f2/trades.csv",
      "--start-us",
      "1800000032",
      "--end-us",
      "2249997460"
    ],
    "summary_sha256": "fc0e3a7a6c9028f341e76053ea906c0a696fa885c782443628e36742343fa008",
    "trades_sha256": "08582388f1a9135d79663b9fe878ccba801a307af16e61bd9496b5f2dc5f3456",
    "result_sha256": "d3ee3f342379ab485c0dec1b7a6094d3cd6f26d9deca7fa4c1828bd3cfbd1d5e",
    "checks": {
      "final_inventory": {
        "analyzer": -8,
        "result": -8,
        "pass_check": true
      },
      "cash": {
        "analyzer": 59238,
        "result": 59238.0,
        "pass_check": true
      },
      "traded_lots": {
        "analyzer": 115850,
        "result": 115850,
        "pass_check": true
      },
      "distinct_filled_order_ids": {
        "analyzer": 1161,
        "result": 1161,
        "pass_check": true
      }
    }
  },
  {
    "name": "tc-f3",
    "command": [
      "python3",
      "-I",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py",
      "--trades",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if/tc-f3/trades.csv",
      "--start-us",
      "2250000024",
      "--end-us",
      "2699997440"
    ],
    "summary_sha256": "6b67122216e83fc4637b97091574fd81beff1fe4be8d31fd467deaa9cbf93c05",
    "trades_sha256": "e5b2735ec67cf5eda2627d914e0add403dbf386e9b8d8817e2b178251cacd6b6",
    "result_sha256": "8ba200dbb48b98ff6ff3c4c10004956bff1d015bd1ec3b43ae227bcac2df6c80",
    "checks": {
      "final_inventory": {
        "analyzer": -100,
        "result": -100,
        "pass_check": true
      },
      "cash": {
        "analyzer": 995321,
        "result": 995321.0,
        "pass_check": true
      },
      "traded_lots": {
        "analyzer": 104032,
        "result": 104032,
        "pass_check": true
      },
      "distinct_filled_order_ids": {
        "analyzer": 1064,
        "result": 1064,
        "pass_check": true
      }
    }
  },
  {
    "name": "tsl0-f2",
    "command": [
      "python3",
      "-I",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py",
      "--trades",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if/tsl0-f2/trades.csv",
      "--start-us",
      "1800000032",
      "--end-us",
      "2249997460"
    ],
    "summary_sha256": "abd8a01613c6777ec1d3c9d2ab138e7bc7f72c9af66ce2afb25d29b680ac375d",
    "trades_sha256": "08582388f1a9135d79663b9fe878ccba801a307af16e61bd9496b5f2dc5f3456",
    "result_sha256": "d3ee3f342379ab485c0dec1b7a6094d3cd6f26d9deca7fa4c1828bd3cfbd1d5e",
    "checks": {
      "final_inventory": {
        "analyzer": -8,
        "result": -8,
        "pass_check": true
      },
      "cash": {
        "analyzer": 59238,
        "result": 59238.0,
        "pass_check": true
      },
      "traded_lots": {
        "analyzer": 115850,
        "result": 115850,
        "pass_check": true
      },
      "distinct_filled_order_ids": {
        "analyzer": 1161,
        "result": 1161,
        "pass_check": true
      }
    }
  },
  {
    "name": "tsl0-f3",
    "command": [
      "python3",
      "-I",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py",
      "--trades",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if/tsl0-f3/trades.csv",
      "--start-us",
      "2250000024",
      "--end-us",
      "2699997440"
    ],
    "summary_sha256": "2b7302e2cc212dc68f245f0d3552c5d183fc3751ad0fb6344442c688a6b0d0d5",
    "trades_sha256": "ebf59cc31e2b843423da91d311ab8528495017ae3d18d9122cc0601bb2b5c3e8",
    "result_sha256": "2db2bbc3e58a74eb6e9a640659fe7b7f999edd55a881c931cab28c6e0f6003ee",
    "checks": {
      "final_inventory": {
        "analyzer": -100,
        "result": -100,
        "pass_check": true
      },
      "cash": {
        "analyzer": 993148,
        "result": 993148.0,
        "pass_check": true
      },
      "traded_lots": {
        "analyzer": 99020,
        "result": 99020,
        "pass_check": true
      },
      "distinct_filled_order_ids": {
        "analyzer": 1041,
        "result": 1041,
        "pass_check": true
      }
    }
  },
  {
    "name": "vol21-f2",
    "command": [
      "python3",
      "-I",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py",
      "--trades",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if/vol21-f2/trades.csv",
      "--start-us",
      "1800000032",
      "--end-us",
      "2249997460"
    ],
    "summary_sha256": "0ede4af641452256087391ca9cce025414d0d0a7b9b72b6eb375b648caf2b95f",
    "trades_sha256": "6f8d98606d2cf4fc2f986a41245ee8757b7312e3c073f800984f8168a548de9a",
    "result_sha256": "2896e93d5f1854597994b63c819665df5b84539465de7af9bc871dbb3149cf16",
    "checks": {
      "final_inventory": {
        "analyzer": -8,
        "result": -8,
        "pass_check": true
      },
      "cash": {
        "analyzer": 71520,
        "result": 71520.0,
        "pass_check": true
      },
      "traded_lots": {
        "analyzer": 71046,
        "result": 71046,
        "pass_check": true
      },
      "distinct_filled_order_ids": {
        "analyzer": 647,
        "result": 647,
        "pass_check": true
      }
    }
  },
  {
    "name": "vol21-f3",
    "command": [
      "python3",
      "-I",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/research/r2_diagnostic_tools_20261107/analyze.py",
      "--trades",
      "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if/vol21-f3/trades.csv",
      "--start-us",
      "2250000024",
      "--end-us",
      "2699997440"
    ],
    "summary_sha256": "53bfb2b220bc9b57364e377f1693f6e4726d14e24482cf6fa3483a3674433d87",
    "trades_sha256": "c70e05572591e45a808119570012a126f538cf54de2b053ebac60ca1282d4983",
    "result_sha256": "552d30728d9f9e9b06547d52a684c59814c47a3804ff9f4d1179227310063d20",
    "checks": {
      "final_inventory": {
        "analyzer": -100,
        "result": -100,
        "pass_check": true
      },
      "cash": {
        "analyzer": 1003308,
        "result": 1003308.0,
        "pass_check": true
      },
      "traded_lots": {
        "analyzer": 75378,
        "result": 75378,
        "pass_check": true
      },
      "distinct_filled_order_ids": {
        "analyzer": 784,
        "result": 784,
        "pass_check": true
      }
    }
  }
]
```
