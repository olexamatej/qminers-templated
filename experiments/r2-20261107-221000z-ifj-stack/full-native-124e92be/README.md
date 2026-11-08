# Full Round2 native replay of commit124e92be

User explicitly requested complete-tape replay; remote health did not advertise full-tape and SSH access was unavailable. User then explicitly selected local native execution. No remote upload was made for this request. Four byte-identical commit sources, frozen weights, no refit/tuning, all2,193,064 events from67us to5999996013us, one continuous account per source. Competition settings:5ms latency,20 ticks public depth,+/-100 band,1000 hard potential,10000/s penalty, terminal opposite-market sweep. Full public tape is already exposed development data, not holdout. This is frozen-candidate confirmation, not new strategy research.

Attribution: olexamatej / gpt-6.1-sol / medium. Source/model authorship remains as parent report.

Results completed below. Sources/hashes in manifest.json.

## Entire tape results

| Source | Full PnL | Delta IFJ | Penalty | Sampled DD | Volume | PnL/lot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ifj | 470459.05 | +0.00 | 916.95 | 10428.00 | 1324224 | 0.3553 |
| jk2 | 480099.05 | +9640.00 | 916.95 | 10428.00 | 1328908 | 0.3613 |
| jk2-fk07 | 481670.05 | +11211.00 | 666.95 | 10428.00 | 1239844 | 0.3885 |
| jk2-fk07-cf | 468065.05 | -2394.00 | 666.95 | 10651.00 | 1229802 | 0.3806 |

Each run retained the original CLI result.json/metadata.json/pnl.csv, command and source/data identity, stdout/stderr and runtime. Ten-minute block increments and exact curve duration are in summary.json. All sources are byte-identical to commit124e92be; no fitting or policy selection was performed. These are full continuous accounts, not the earlier WF totals173027–179431. Source/model authorship stays unchanged; this confirmation was run by olexamatej / gpt-6.1-sol / medium.

## Interpretation

The full confidence stack scores468065.05, **2394 below IFJ (-0.51%)**. The best frozen component combination here is jump-k2+FAIR_K0.7 at481670.05, **11211 above IFJ (+2.38%)**. Adding confidence to that combination costs13605 on this continuous tape, despite its better train WF179431 versus177456. This rejects extrapolating the WF ranking to full-tape PnL; it does not prove unseen/private performance or authorize new tuning. Both FAIR_K combinations have666.95 penalty versus baseline916.95.
