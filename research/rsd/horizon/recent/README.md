# Does a branch-aware data buffer beat ordinary load reuse?

**Reject.** Read a delayed table by address and load kind before inserting the current load. The [plan](PLAN.md) required a 25% coverage advantage over ordinary insertion at both sizes, with and without SMAZ. No selective policy reaches that level. Out of 96,562 direct misses whose other register had an older writer, these are the covered errors.

| Entries | Admit all loads | Admit on direct branch use | Admit on a missed branch |
|---|---:|---:|---:|
| 32 | 23,778 | 20,253 | 18,677 |
| 128 | 34,835 | 31,067 | 29,939 |
| 32, omit SMAZ | 8,964 | 9,680 | 8,796 |
| 128, omit SMAZ | 14,774 | 15,021 | 11,772 |

Of the ordinary 128-entry hits covering errors, 12,085 accessed RAM and the rest ROM. Simply checking the prior 15 register-writing loads covers 17,248 errors including 4,816 in RAM. This proximity check does not establish that a queue holds the data when needed. [All results](summary.csv) · [Per program](images.csv) · [Prior work](PRIOR.md).

All loads here write an integer destination. Branch policies enqueue on a direct use within 32 instructions, before checking the older co-operand restriction used for scoring. They queue at the consuming branch, ordinary insertion queues at the load. Insertion lags by 64 instructions. Overlapping stores invalidate by byte. Tags, value, valid and three kind bits require 2,016 or 7,808 bits even if index and high address recover the low address bits. Invalidation, ports and pending data cost more. This is a matched array comparison, with no complete hardware budget or measured IPC. Run `python3 -B evaluate.py` offline or with the four [input directories](../README.md).
