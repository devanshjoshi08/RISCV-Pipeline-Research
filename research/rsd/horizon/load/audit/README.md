# Independent check of load-dependent correction

**Decision.** Prioritize the value-reuse baseline. An exact RV32 predictor that matches the other 32-bit input and saves a direction bit has a serious coverage and storage objection. On the six longer programs the unbounded predicate table covers 43,175 direction errors. Keeping the loaded value instead covers every one of those plus 2,093 more. This is an ideal correct-path replay. It establishes neither schedule feasibility nor saved cycles.

## Why the simpler baseline covers at least as much

Retain branch PC, producer PC, side and effective address, with the same exact byte-store invalidation. Remove the co-operand from the key and store the extended 32-bit load result in place of the 32-bit co-operand and direction. Re-evaluate the comparison with the current co-operand. In a fixed program each producer PC fixes access width and extension. For any confirmed predicate hit a previous insertion occurred in the same memory version. Every subsequent accepted insertion to the shorter key in that version stores the identical value. Hence the value table hits too, even if intervening branches used other co-operands. This is pointwise inclusion for unlimited entries and identical immediate training and eligibility. Distinct finite indexing, different admission, compression of common co-operands and unequal timing can change the tradeoff. An equality check for the full co-operand already has logic cost. Comparison for the value baseline may require a signed or unsigned less-than unit.

## Independent replay

From this directory with the original batch and retirement logs, run

    python3 -B check.py /tmp/tc-cross.yYVNyBxk > replay.csv
    diff -u six.csv replay.csv

The script reads apps/batch/manifest.csv, the six matching .trace files and dynamic/PROGRAM.log. It verifies trace hashes, decoded RV32 branch results, dynamic MISS ordinals and PCs, per-site counts, taken counts and direction errors, and OBS totals. It uses no simulator. Each source must have a last writer that is a load at distance 1 through 32. Choose the newer producer, preferring rs1 in a tie. A last-store ordinal per byte gives a memory version equal to the maximum ordinal across the loaded bytes. Even a silent overlapping store changes this version. Check both the loaded value and the predicate on each validated hit, including a pointwise assertion for the value baseline.

Across 19,099,946 instructions, 1,278,866 of 3,275,629 conditional branches qualified, including 58,374 of 95,036 direction errors. Both sources qualified 221,287 times. The full table validated 717,108 hits and covered 43,175 errors, of which smaz accounted for 41,937 (97.1%). Each hit had an insertion in its current version before the current load in program order. Restricting to cases where the other input's last writer also precedes the load leaves 41,408 covered errors. That order test cannot establish readiness on an out-of-order machine. The value table covers 45,268. Quadsort's 18 eligible errors yield zero for both.

In six.csv, store_after_load counts intervening overlapping stores between the selected load and its consumer (290, all in tomlc99). Those examples cannot train. old_invalidated counts comparisons against a previously trained entry from an older version, including repeated checks against the same stale entry. valid_at_load uses the load's version at branch lookup. valid_at_branch additionally demands no intervening store. train_by_load also checks the first training ordinal for the current version against the current load. Columns beginning with avoided count baseline direction errors on these opportunities. No overrides were executed.

Actual redirection requires identifying the correct dynamic consumer, timely operand and address availability, older-store disambiguation and handling faults, wrong-path actions and late updates. Committed ordinals and retire cycles cannot supply this timing. Exact memory versions here assume single-threaded ordinary memory and fixed code. Other agents, virtual aliases, coherence, MMIO or version wrap require additional handling.

## Closest disclosures

* [Sodani and Sohi, Dynamic Instruction Reuse, ISCA 1997](https://ftp.cs.wisc.edu/pub/sohi/papers/1997/isca.inst-reuse.pdf) already use operand-value matching and store invalidation of reused loads. Their discussion includes partitioning off the load-value buffer.
* [Gao et al., Address-Branch Correlation, HPCA 2008](https://hzhou.wordpress.ncsu.edu/files/2022/12/hpca08_ieee.pdf) use producer addresses to predict or override a fetched branch, including a queue to link instances. Their performance reasoning explicitly considers when the address and branch resolution occur.
* [Al-Otoom et al., EXACT, CF 2010](https://ericrotenberg.wordpress.ncsu.edu/files/2022/08/conference_CF-7.pdf) define identity using branch PC and producer addresses. Their practical predictor uses older retired context and history, with stores actively updating predictions. This is especially close to the proposed address identity and store awareness.
* [US20260050443A1, 2026, Figs. 3–4 and associated description](https://patents.google.com/patent/US20260050443A1/en) describes tracking load data through observed load and store transactions and applying a conditional relationship to override a default predictor. [BALL, CBP 2025](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final56-Fan.pdf) predicts addresses and accesses cached values to evaluate dependence chains.

I did not verify an identical combination of full current co-operand, current effective address, cached direction and rejection on even silent overlapping stores. This narrow distinction offers no basis for a priority claim. A useful next test would need to show a concrete timing or resource advantage against loaded-value reuse under matched memory validity.
