# Local manifest contract v1

JSON written by `harness.py plan` is the frozen data/window manifest.
Creation uses exclusive write and refuses overwriting an existing plan.

| Key | Type / meaning |
| --- | --- |
| schema_version | integer 1 |
| data.path | absolute original gzip or CSV path |
| data.origin, data.round | string, explicitly unknown unless verified |
| data.archive_sha256 | hexadecimal SHA-256 of gzip bytes, null for CSV |
| data.csv_sha256 | hexadecimal SHA-256 of decompressed original CSV bytes |
| data.row_count | integer number of original CSV records excluding header |
| data.first_us, data.last_us | integer endpoints, using official float/round parser |
| data.access | prior access disclosure; development is never private holdout |
| windows | train, validation1, validation2, final |
| windows.*.start_us, end_us | inclusive integer simulation microseconds |
| windows.*.reserved | boolean; final requires explicit opt-in |
| endpoint | isolated prefix with standard engine EOF drain |

Default cuts are 40%, 60%, 80% of elapsed time. Endpoints are disjoint:
[a,c1-1], [c1,c2-1], [c2,c3-1], [c3,last]. Equal-time rows stay together.
All rows from tape origin through E are replayed in original order, including ties at E.
No fitting or parameter selection is performed. The final portion is reserved from
trading/diagnostic runs; manifest hashing/counting still scans its bytes.

Each run preserves the manifest as plan.json, source.py, generated strategy.py,
command.txt, provenance.json/md, code.diff, stdout/stderr, status.json, exit-code.txt.
Provenance includes exact original and prefix data identity, source/snapshot identity,
engine revision, engine file hashes, lockfile, settings, Python, baseline and window.
Only successful CLI processes receive original result.json, metadata.json and pnl.csv.
summary.json contains derived metrics; original engine outputs are never augmented.
Full debug logs/prefixes remain in ignored logs; compact diagnostics are archived.
