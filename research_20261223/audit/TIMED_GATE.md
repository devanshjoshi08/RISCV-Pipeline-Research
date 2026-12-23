# Archived direction and recovery audit

Run python3 timed_gate.py from this directory. Each input prediction and completed-event file is hash checked against its parent CSV. Compare all fixed-ordinal conditional IDs, PCs and outcomes with the independently decoded edge cache. Verify each delayed update obeys max(ready+2,previous training+1), with one update slot, and verify time-origin shifts between event logs. Compare matched branches in [500000,1500000) after excluding any fast-warmup or incomplete execution in either run. The five programs are the exploratory parent panel. Counts are pooled, not independent samples.

|Baseline and intervention|Saved issued over full range|Matched raw|Matched issued|Saved conditional recoveries|
|---|---:|---:|---:|---:|
|20-bank keyed versus key3|726|730|726|708|
|20-bank keyed versus paid 19-bank key3|726|734|726|708|
|20-bank native versus key3|752|749|751|737|
|PC-only versus key3|115|112|116|110|

For the first comparison, 2,063 saved direction errors include 27 remaining target misses. 1,337 new errors include 9 that had already stalled on targets. Fast warmup or unexecuted branches removed 337 observations. Three labels remain untrained in at least one arm at exit. The basic BTB index and tag discard two PC bits. All 1,113 forced-taken flags in the matched baseline prefix coincide with a previous taken nonconditional at a different PC in the same four-byte block, with 796 overrides of the raw direction. Forced flags match exactly across all pairs. This architectural mismatch matters for absolute error accounting and does little to change the measured difference.

This check does not resolve asynchronous timing, wrong-path omission, unbounded backward-target tracking, checkpoint costs, and unpriced update bandwidth. Correct-path histories use outcomes at forecast while detailed conditional training is delayed. Fixed replay tests the functional implementations and is not a score for actual hardware.
