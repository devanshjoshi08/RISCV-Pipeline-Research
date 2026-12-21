# SoomRV loop predictor unit checks

From `research/rsd/tc`, these two offline checks use only Python and the tracked files.

```sh
d=second/loopcheck
python3 -B "$d/check.py"
python3 -B "$d/guard_check.py"
```

The checks validate pinned RTL and patch digests, archived stdout, the extracted lookup and the compressed mapping log. They do not run a simulator by default. The guard check also pins the guard bench and generator. Use Python with assertions enabled.

For independent regeneration, set `SOOM` to a pristine SoomRV tree at `e680967754fc79d727e9919011e5cdcaee2cdb25` and `LIB` to the Nangate45 typical Liberty file pinned by [run.py](../../../synthesis/run.py). The reference tools were Verilator 5.052 with C++17 and YoWASP Yosys 0.72 with ABC as in [rebuild.sh](../../../synthesis/rebuild.sh). Set `YOSYS` to the executable if it is outside PATH. Both Verilator builds use one job. The V8 script prints its temporary build directory and retains it for inspection. The guard script works on temporary copies and leaves the source tree untouched.

```sh
python3 -B "$d/check.py" --simulate
python3 -B "$d/guard_check.py" --soom "$SOOM"
RAYON_NUM_THREADS=1 python3 -B "$d/check.py" --map "$LIB"
```

## Frozen V8

[The C++ bench](test.cpp) checks [Trip](../loop/trip.sv) against an integer model with full 15-bit packet keys. It walks flush intervals explicitly, compares the combinational answer before the edge, and checks the registered answer and 32 valid bits after each edge. It also drives a second instance behind the prediction and training wires taken from [patch.py](../loop/patch.py) with synthetic fetch and update metadata.

- Both body directions, no allocation without a native error, steady runs of 2, 3, 17, 1,022, 1,023 and 1,024 body outcomes, changes in trip count, recovery of confidence and overrun. The supported confident interval is 3 through 1,022. The all-ones count cannot build confidence.
- Three colliding entries, aging and replacement, a pending exit, all 32 pending slots, immediate save forwarding, same-slot overwrite and training, stalled output and wrapped flush. V8 clears the tail even if no save occurs. One directed case checks precisely this behavior.
- Sixteen streams with known exits use body lengths 5, 17, 33 and 127, both directions and both override policies. These stream checks derive the next answer directly from the scripted sequence with stalls and delayed retirement.
- The second instance checks ordinary conditional BTB eligibility, a direction-only miss, other branch classes, suppression, raw prediction backup and offset mismatches. A further 25,000 seeded cycles stress mixed control inputs, including combinations that may never arise in the core.

[Expected stdout](expected.txt) records 71,404 edges per mode. The repeated activity counts describe the directly driven Trip, whose full-mode input varies independently of the gated instance. They do not measure workload coverage or prediction accuracy.

## Guard revision

[The guard bench](guard.cpp) checks the changed cleanup policy separately. [The generator](guard_test.py) applies [guard.py](../loop/guard.py) and extracts the resulting Trip, update FIFO wiring, read arbitration, active update register and prediction gates. It compiles the original SoomRV FIFO and update type. A separate five-place software queue models four data slots and an output register. Every edge checks the pending mask and update service. It also checks FIFO readiness and training eligibility when applicable.

[The replay](guard_expected.txt) passed 69,733 edges. With all 32 slots occupied, each of 32 redirect IDs was paired with each of 32 next-save IDs, with and without a save. The redirect slot always clears. The clockwise interval excludes the tail unless a save is being canceled. With no save, all 992 unequal endpoint pairs preserve the occupied tail. Twelve additional stalled redirects in the FIFO sequences bring that check count to 1,004.

The bench fills the FIFO while redirects inhibit pops, loses three incoming updates, accepts a simultaneous pop and push when full, and services ten updates. One offset mismatch and one unbacked record skip training. It checks simultaneous retire, loss and flush on distinct IDs, loss during a canceled save, and retirement with same-slot replacement on a normal cycle. The three `AUDIT FIFO` lines are expected.

The PC file, BTB, redirect source, predictor inputs and packet scheduling are driven by the bench. These tests do not establish pipeline liveness, legal ID reuse, or preservation of every correct-path prediction. The guard still drops the redirecting slot unconditionally. A canceled packet could retain an older branch, and the test does not model reinsertion of a corrected direction. Use full-core measurements to establish how frequently these situations arise.

## Nominal lookup cost

[The extractor](extract.py) exposes the 3,456 table bits and 544 pending bits as inputs, preserving the combinational lookup through the pre-register live and opinion outputs. The V8 bench compares this extraction against the original internal signals on every evaluation. The guard changes pending state transitions outside this lookup.

[The map](map.ys) uses a BUF_X1 driver, 4 fF load and no wire model. [The log](map.log.gz) reports 7,271 combinational cells, 7,872.536 µm² of mapped cell area and 2,721.51 ps from lookup key bit 0 to opinion. This cone includes table selection, pending key comparisons, counts and the final decision. It omits storage, updates, recovery, clock and register overhead, PC production, BTB and TAGE integration, placement and interconnect. It cannot establish a core frequency or a timing comparison against integrated competitors.
