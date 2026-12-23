# Why the store-queue fallback gets busy

Run from the research directory, after preparing the traces described in [inputs](../inputs/README.md).

```
python3 -B interval/census.py > interval/census.csv
python3 -B interval/report.py
python3 -B interval/replay.py > interval/replay.csv
python3 -B interval/check_replay.py
```

All use the shared *frozen* scheduler, cfg 9 (including limits of three load and two store starts), 400k warmup, then 2M instructions per CBP first sample, 1.6M per primary SPEC26 prefix or 1.4M per secondary SPEC26 prefix. Within-program phases are correlated. The separate coverage check uses cfg 1 in [replication](../replication/README.md). Units below are pooled dynamic counts rather than averages over applications.

## Can an arithmetic sequence predict the displaced predecessor?

When younger resolved stores occupy both available choices in the offset table, a repeated store-slot stride might identify the most recent older matching store. Using the gap between the two newest IDs, project backwards to the most recent slot preceding the load. Census counts even accidental successes without requiring a safe proof, so this is an optimistic diagnostic. At zero tail just 9 / 22,959 slow CBP fragments have a complete matching store at the projected position. SPEC26 gives 8,231 / 54,136 across both phases, including 5,767 in a single primary program. Partial hits and aliases are dominant in other programs. No design escalation.

## Independent bounded scan and sensitivity

With K=2, 512 eight-byte offset rows, two newest store witnesses and third address-ready ID as an upper bound, a slow partial hit begins scanning at the witness. A slow miss begins at the smaller of the third ID and the last older store. Scan backwards until each byte is covered by the latest older ready store or the store head is reached. One shared FIFO search port examines an aligned group per cycle and merges slow fragment ranges within a load. The static check matches counts and service pressure by trace for 32 cases against the independent memory code. This tests timing arithmetic on shared inputs, with no realistic dependence feedback. The reclaim columns optimistically skip slots already released under the original, unchanged schedule. Real service must account for blocked retirement, pointer reuse and merged bytes. No speedups are measured.

| Granularity / rows / candidates | Reads per load | Writes per store | Slow loads | Total queue wait | Peak wait |
|---|---:|---:|---:|---:|---:|
| 8 / 512 / 1 | 1.055 | 1.089 | 2.709% | 1,742,820 | 810 |
| 8 / 512 / 2 | 1.055 | 1.089 | 0.610% | 176,802 | 73 |
| 8 / 512 / 3 | 1.055 | 1.089 | 0.374% | 102,521 | 54 |
| 4 / 512 / 2 | 1.689 | 1.876 | 0.566% | 106,317 | 166 |
| 4 / 1024 / 2 | 1.689 | 1.876 | 0.389% | 44,800 | 73 |
| 2 / 512 / 2 | 3.167 | 3.648 | 0.769% | 15,615,102 | 4,459 |

Total wait and peak wait are in cycles with eight tags per cycle. At K=2 / 8 B, optimistic releases reduce total wait to 144,472 and peak to 56. Direct multi-source merging is an optimistic separate option in the CSV. The mixed hash uses upper VA bits and assumes no harmful synonyms. Page-offset-only primary results avoid that assumption for the index, though the supplied addresses lack translations for final comparisons. Splitting more finely raises access cost and can increase tail pressure under the same directory size.
