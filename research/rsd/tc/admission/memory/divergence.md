# Memory training under ordinary direction updates

For each of 45 RV32 programs compare P12 with raw independently in the compact TAGE table (ct) and the three-way loop control (cl). Each predictor has 4,096 logical bits. Both use the same native 1,024-entry memory-dependence table. These are the ordinary runs, with no admission rule or memory intervention. Deltas are P12 minus raw.

| Model | Programs | Equal final sets | Different final sets | Unknown final sets | Differ by committed count | Differ by cycle |
|---|---:|---:|---:|---:|---:|---:|
| ct, earlier programs | 37 | 26 | 6 | 5 | 17 | 19 |
| cl, earlier programs | 37 | 26 | 6 | 5 | 13 | 17 |
| ct, transfer | 8 | 3 | 3 | 2 | 4 | 4 |
| cl, transfer | 8 | 3 | 3 | 2 | 4 | 4 |

For each model, 9 pairs certainly finish with different sets and 7 more reach the logging cap. Thus between 9 and 16 of 45 may finish different. The identities of programs in the different-set class vary between models. Among the 29 pairs per model with provably equal final sets, 7 ct and 4 cl pairs differ at some committed count. Equal final sets alone miss these earlier differences. The last two columns include any provable divergence within the common observed prefix, including capped cases.

## GSM

| Model | Raw cycles | P12 cycles | Direction miss delta | Arm writing index 14 | First applied cycle | Committed count |
|---|---:|---:|---:|---|---:|---:|
| ct | 877,686 | 889,103 | −3,346 | P12 | 394,291 | 536,517 |
| cl | 891,205 | 825,374 | −176 | Raw | 395,269 | 536,517 |

All four runs write 737 and 967. For ct, the first write to 737 occurs at committed counts 49,476 and 49,477, so index 14 is already preceded by a transient difference. For cl the first difference by committed count is index 14. In both comparisons the slower arm writes 14. These observations motivate the [separate intervention](PLAN.md). They cannot apportion cycles to that bit, establish which dynamic instructions caused a write, or isolate effects of other execution changes.

## Method and reproduction

Run `python3 -B divergence.py` here. It writes 90 paired CSV rows to stdout and coverage counts to stderr. The [reader](divergence.py) uses the six [earlier archives](../../run/README.md) and `../train_0_transfer.tar.xz`. Alternatively pass `--scratch ROOT` to read only the transfer logs from `ROOT/train_0_transfer`. Adding `--partial` explicitly omits unfinished scratch pairs. The counts above use the complete grid.

* Checks include job and image identities, matching architectural work, table and history modes, default native memory settings, no clears or injections, retirement and service counts, and agreement with earlier scalar rows or the transfer [branch reference](../../transfer/branches.csv). The script checks one write per cycle, index bounds, monotone coordinates and exact agreement between logged requests and applied native writes. The first 20 events independently check the [earlier edge convention](../../../preliminary/memory.patch).
* The [write probe](../../../experiments/instrument.py) prints at most 40 requests and native applications per run. Repeated writes consume this allowance. Recovery counts cannot substitute for logged writes. For example, tarfind ct30 has three recoveries and five writes. Exactly 40 records are conservatively treated as potentially incomplete. If either arm is capped, final set equality is unknown. The two observed-only fields compare logged prefixes and may include indices later written by the other arm.
* Each first-write field lists `index@cycle/committed` in index order. For either coordinate, compare cumulative sets of indices written through each value, grouping equal committed counts. The first unequal value is the earliest unequal first-write time for any index, counting absence as infinity. Stop at the shorter observed range. A capped arm is complete through its last logged cycle but only through one less than its last committed count, since successive cycles can share a count. Blank means no proven difference through the stated limit. Equal cycle numbers need not describe equal architectural progress. Neither coordinate describes the full microarchitectural state.
