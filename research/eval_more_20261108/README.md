# Eval more: C009, C010, C012 cross-round and full tape (2026-11-08)

Run by Padias, claude-opus-5-5. Native simulator; full tape opens validation and test (user-requested "eval more" after the C008 authorization).
`fullmain/` are parallel `simulator.main` replays (C008 parity: 582 485.56, identical to the recorded value); recorded values come from `tools.replay_full_tape`.

| Candidate | Full tape | R1 archive | R2 archive |
| --- | ---: | ---: | ---: |
| C003 (parent of C009/C010) | 546 432.76 | 496 308.57 | 419 907.52 |
| C006 | 565 994.56 | 496 125.56 | 425 751.72 |
| C008 | 582 485.56 | 493 079.56 | 424 033.72 |
| C009 | 555 710.76 | 496 308.57 | 415 127.04 |
| C010 | 558 236.76 | 496 308.57 | 414 407.04 |
| C012 (C008, 150 ms hold) | 582 488.56 | 494 115.56 | 424 527.72 |

- Deep-insert IOC (C009/C010): +9.3k/+11.8k on full tape vs C003, inactive on R1, -4.8k/-5.5k on R2. Below C006/C008 on full tape.
- C012 ties C008 on full tape (+3); +1.0k R1, +0.5k R2. No reason to switch.
- C008 remains the submission recommendation.
