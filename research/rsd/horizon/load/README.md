# Reusing direct load comparisons

**Reject the comparison table.** The [frozen test](PLAN.md) covered 56,931 direction misses in the best case. Twenty-eight applications reached 0.1 per thousand, but SMAZ alone supplied 41,937. With 128 direct-mapped entries and 64 architectural instructions of training delay the model retained 12,063, or 21.19%, below the required 25%. Of these 6,878 came from SMAZ. The [independent audit](audit/README.md) explains why retaining the load data presents a stronger baseline.

The observer relinks the exit-only loop SoomRV harness. The [68 archived logs](captures.tar.xz) reproduce every original native log after stripping diagnostic markers. Among 50,937,474 retired instructions there were 9,367,841 conditional branches and 251,258 direction misses. Selecting the most recent direct register producer if it was a load within 32 instructions left 2,934,974 branches and 108,382 misses. PC, producer PC, source position and address are the default key. The full version includes the other operand and rejects overlapping stores by byte. Hits only change a prediction on this fixed stream. Timing and feedback are absent.

| Replay | Incorrect decisions corrected | Correct decisions spoiled | Net |
|---|---:|---:|---:|
| Just branch PC on eligible instances | 49,092 | 308,567 | −259,475 |
| Address key | 62,046 | 96,128 | −34,082 |
| Include other operand only | 71,311 | 51,776 | 19,535 |
| Reject intervening stores only | 51,450 | 36,078 | 15,372 |
| Both, unbounded | 56,931 | 0 | 56,931 |
| Both, 128 entries delayed | 12,063 | 0 | 12,063 |
| Store value and compare, unbounded | 63,719 | 0 | 63,719 |
| Store value and compare, 128 entries delayed | 24,594 | 0 | 24,594 |

[Full results](summary.csv) · [All programs](programs.csv) · [Follow-up controls](CONTROL.md). The two partial tests with positive net totals lose without SMAZ. The value control with the same key and hash as the finite predicate matches all counts exactly. Removing the other operand from that key allows more reuse. This control still costs comparison logic. Exact store visibility and fixed code in a single address space are generous assumptions. A hit in a replay need not be early enough to matter. See [data retention](../recent/README.md) and the [timing experiment](../timeliness/README.md).

Run `python3 -B score.py` here offline to reconcile miss lists and summary rows. With [input directories](../README.md) the program recompiles [the replay](reuse.cc) and checks all data. The [first pass](initial/) is a historical source snapshot originally run from this directory. Its per-program rows are all checked by the current script. Use a new destination for live collection and a disposable export if regenerating evidence.
