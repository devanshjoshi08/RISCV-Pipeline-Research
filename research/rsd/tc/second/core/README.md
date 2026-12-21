# Running the second processor

[SoomRV at e680967](https://github.com/mathis-s/SoomRV/tree/e680967754fc79d727e9919011e5cdcaee2cdb25) is the out-of-order RV32 processor used here. The separate no-encoder build and the instrumented raw build have identical summaries and branch site records on all 45 reused programs. The [independent input and simulator audit](../inputs/README.md) describes the architectural reference and its limits. These checks establish agreement on the exercised traces. They are insufficient for general processor verification.

## Reproduction

Start here on a little-endian host with Verilator 5.052, Git, Make, Python 3.12 and a C++17 compiler. Supply a new absolute scratch path in Z. Supply the 45-image input directory in BATCH per the linked audit. Unset RAW_ONLY and EXTRA_PATCH before starting. SOOM_SOURCE may point to a pristine local clone of the pinned source. By default each build fetches the exact revision. Never run a build on the upstream checkout. Each target must be absent.

```bash
mkdir -p "$Z"
bash build.sh "$Z/normal"
RAW_ONLY=1 bash build.sh "$Z/native"
RAW_ONLY=1 EXTRA_PATCH="$PWD/../fold/patch.py" bash build.sh "$Z/fixed"
python3 -B grid.py "$Z/normal" "$BATCH" "$Z/grid" --jobs 4
python3 -B grid.py "$Z/native" "$BATCH" "$Z/anchors" --native --jobs 4
python3 -B grid.py "$Z/fixed" "$BATCH" "$Z/fold" --fold --jobs 4
python3 -B archive.py "$Z" "$Z"
python3 -B archive.py "$Z" "$Z" fold
```

The runner checks SHA-256 of all images and traces from the input manifest and reconstructs the ROM bytes from the simulator hex words. [Loop comparisons](../loop/README.md) and [new applications](../validation/README.md) use separate builds and output directories. Archive comparisons should use uncompressed tar members across different compression libraries. No upstream code, benchmarks or simulated memory images are required to recompute the scores from recorded logs.

## Compatibility and failed runs

The [adapter](adapter.py) changes entry and memory map, loads the hex file, binds read-only monitors and makes simulator compatibility edits. Early build attempts exposed a job flag syntax error and four unparseable reductions. A first executable with implicit static initializers produced latch/cycle warnings and failed an OHEncoder assertion at time 6. The [lifetime list](lifetime.txt) names each affected local declaration by source path and stripped-line digest, with multiplicity. Setting these 166 procedural initializers to automatic and fixing the four reductions allowed execution to proceed. The remaining MULTIDRIVEN warning concerns writeDone in the upstream external memory simulation model. A first edn smoke result of 118,563 cycles predates correction of redirect attribution. It is excluded as independent evidence. Only the final monitor runs enter the tables.

All builds share those edits. The separately built native anchor uses upstream TAGE history and hashes. It is a control for the encoding switches, not a comparison with untouched upstream simulator defaults. Controls changed neither memory policy nor the ISA at retirement.

## Measurements

A cycle is counted after reset through the first retired self-jump at 0x1004, inclusive. The first retirement occurs at cycle 4,113 in the main comparisons. The startup sensitivity counts from that first retirement through the same endpoint inclusive. Each [program](results.csv) gets equal weight in the geometric mean of candidate / control cycle ratios minus one, expressed in percent. Negative values favor the candidate. The median is over program percentages. The leave-one-out columns bracket the means after omitting each program in turn. Ties are exact cycle equality. Delta MPKI averages per-program changes in retired conditional direction errors per thousand instructions. Event and site changes are totals. The programs are deterministic and deliberately selected. Omitting one program tests concentration, without giving a population confidence interval.

The [C++ checker](study.cpp) and [RTL checker](../inputs/monitor_checks.svh) compare instruction order, PC, instruction bits, destination, value for nonzero writes, retirement and branch behavior against the references. The direction field is the post-BranchHandler instruction prediction carried to execution. Target errors count only both-taken cases. The redirect counter records taken redirect requests at the core boundary. Memory and ordering classify the accepted causes. The branch field is the simultaneous performance-counter indication. These labels need not sum to redirects. Update packets may be lost or still in flight at the endpoint. A logged training prediction can differ from a post-handler direction.

[Primary plan](../PLAN.md) · [Comparisons](summary.csv) · [Site movements](../inputs/movements.csv) · [Detector implementation and timing](../encoding/README.md)
