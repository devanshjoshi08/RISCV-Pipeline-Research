# Register scheduling and dependence controls

This is a simulation audit using three selected Pin-style x86 windows and DPC4 1C.fullBW.nopref. It adds no discovery claim about partial-register aliases. Earlier public discussions already cover both [missed register dependencies](https://github.com/ChampSim/ChampSim/issues/30) and [excess distinct register identifiers](https://github.com/ChampSim/ChampSim/issues/575).

## Scheduling guard

In [DPC4 at 6513c5c, O3_CPU::schedule_instruction](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/src/ooo_cpu.cc#L427-L463), capacity is tested before checking whether an entry is already scheduled. Scheduling overwrites source register IDs with physical IDs, yet [isAllocated](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/src/register_allocator.cc) expects an architectural ID for a [256-name table](https://github.com/CMU-SAFARI/ChampSim/blob/6513c5c45212ca677a9f046a51f278a70b0360f0/inc/register_allocator.h). The selected configuration has 288 physical registers. All audit runs guard the capacity lookup so only unscheduled instructions enter it. The upstream tree is unmodified. The guard preserves the source-count policy including potential duplicate unmapped sources.

Triangle raw with this guard shows 20,960,581 of 218,384,987 hypothetical scheduled-source probes beyond ID 255. Without ever looking these up, the meter counts 96,522 cycles where charging the hypothetical scheduled entry would definitely break the scan using in-range information alone, and 96,687 where it might. Of the definitely affected cycles, 440 contain a later instruction actually scheduled after that position. These are guarded-path diagnostics. They do not estimate how the original unguarded program would behave. Raw and a bijective GPR renaming match on all timing and pressure checks.

## Dynamic control

The official warmup clears sources and destinations at instruction initialization. The first detailed macro is 150,328 for triangle, 150,182 for gcc and 150,146 for cam4 (one-based), whereas warmup retires 150,004, 150,003 and 150,004. Count unique names from the true detailed boundary after stack folding. A source-only remap preserves destination IDs but can eliminate source-only names.

The monitor independently accounts for every allocation and retirement. A first source establishes an architectural mapping. A first destination of an unseen name consumes one slot, while writes of seen names consume an additional live version. A retiring destination releases an old slot only when a backend mapping existed. The invariant on the guarded run is 288 = free slots + distinct detailed names seen + extra versions. For every schedule attempt the normalized run additionally reserves the difference between that variant's distinct count after the instruction and the largest such count through the same ordinal across raw, full, last and byte. These profiles are computed from the prefix alone using stack folding and actual warmup boundaries. The cap does not change the source or destination mapping. It does not equalize temporary version lifetimes. `reg_scan.cc` separately compares producer-instruction sets against full-parent and byte-lane lookup using the interactions agent's register table. The test excludes aliases of the stack pointer, overflows and same-parent double writes by assertions on these particular windows.

| Program | Mapping | Detailed names | Extra versions peak | PRF-block cycles | PRF-block cycles normalized | Cycles both |
|---|---|---:|---:|---:|---:|---:|
| Triangle | raw | 47 | 252 | 90,779 | 90,779 | 1,900,261 |
| Triangle | full | 18 | 261 | 0 | 8,971 | 2,414,063 |
| Triangle | last or byte | 35 | 261 | 7,474 | 8,971 | 2,414,063 |
| GCC | raw | 31 | 263 | 451,901 | 451,901 | 1,544,572 |
| GCC | full | 16 | 272 | 37,173 | 459,141 | 1,543,995 |
| GCC | last | 28 | 266 | 438,025 | 459,140 | 1,543,995 |
| GCC | byte | 28 | 266 | 437,976 | 458,487 | 1,543,995 |
| cam4 | raw | 17 | 271 | 568 | 568 | 983,618 |
| cam4 | full | 12 | 276 | 566 | 568 | 983,618 |
| cam4 | last or byte | 16 | 272 | 566 | 568 | 983,618 |

All twelve independent guarded results agree with the separate main panel's cycles, retired counts, input digests and branch-miss totals. Normalizing capacity changed none of the cycle counts despite large differences in pressure. The peak extra versions after normalization equal the raw peak for each case. Raw already supplies the largest name count for every prefix; normalized raw reuses its identical control. Identical trace hashes share one simulation.

Across the detailed portion including lookahead, raw producer sets differ from the byte reference on 170,683 triangle, 181,229 GCC and 27,766 cam4 records. Byte-remapped records match the reference in all three. GCC full and last still differ from byte on 10,588 records, with no measured difference in cycles. Producer sets check missing dependencies, not an x86 implementation of partial-register merge, zero idioms or bypass costs.

All mappings have identical branch type/outcome and miss hashes on the common interval from first detailed fetch through macro 1,000,000. Triangle has 41,234 common misses with five further fetched misses in raw and one in the edited runs. This explains the apparent four-miss difference in the simulator's reported totals. Simulator counts include fetched instructions beyond the retirement endpoint. Register pressure counts are schedule blocks, not necessarily lost cycles. The data do not establish that permanent register capacity is immaterial on other workloads.

## Reproduction

Use the original DPC4 objects and trace setup in `../correction/build.py` and `../correction/panel.py`, then execute in this directory. `reg_audit.py` expects the five staged triangle files under `../scratch/champ/triangle` from the team. Reconstruct them with the same `map.cc`, 1,008,192 raw records and all five modes if needed. `reg_norm.py` reconstructs its variants in disposable directories directly from the archived prefixes. The GCC case is 602.gcc_s-734B and the late cam4 case is 627.cam4_s-573B.

```sh
shasum -a 256 -c reg_checksums.sha256
python3 -B reg_audit.py > replay_triangle.csv
cmp replay_triangle.csv reg_triangle.csv
python3 -B reg_norm.py > replay_norm.csv
cmp replay_norm.csv reg_norm.csv
python3 -B reg_verify.py | cmp - reg_summary.csv
```

`REG_PROTOCOL.md` and `REG_NORMALIZE.md` specify the sequence. Parent-panel mapping and timing files are used for comparison in `reg_verify.py` only. No PRF-size sweeps or prefetcher ranking tests are part of this independent check.
