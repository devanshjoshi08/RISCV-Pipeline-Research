# E18 to E30 reproduction

[Decision and evidence](../DISCOVERY.md) · [26-program table](programs.csv) · [All paired comparisons](results.txt) · [Earlier pipeline](../README.md)

## Offline

From research/rsd with Python 3.11+ and the standard library, run `bash check.sh`. It checks both SHA-256 manifests, earlier R0–E17 results, observer replay, scoring and the retained logs. Enable assertions. It reads archived data without running benchmark binaries. For an optional C++17, Verilator and Yosys SAT check, run `bash discovery/test.sh`. With YoWASP installed in an isolated directory, set PYTHONPATH to its package root and YOSYS to the full path to the executable. The deliberate bit-flip test must yield a counterexample. The checker exits unsuccessfully if that mutation passes.

The [archive tool](records.py) pairs program, digest and independent reference, checks registers and final PC, work counts, settings, service conservation and counters. The 1,573 E22–E30 full-core records include controls, diagnostics and repeated trials. E28 is trace-only. Compressed archives contain the raw simulator outputs and code digests. Host paths, times and nonfunctional simulator text can change. E18–E19 retain separate observer records covering 33 runs. The compiler and stock checks have their own archives and are outside those totals. Never add the counts as if they were independent programs.

## Rebuild

Use a case-sensitive shell with absolute scratch paths without spaces. Follow the [R0–E17 preparation](../README.md), including the pinned RSD source and RV32 toolchain. In the shell below, prior is the directory printed by replay.sh, extension is the work directory printed by extensions.sh. Retain the directories it produces. Follow [the extended workload recipe](../extended/README.md#rebuild) including long, paired and relocated images and the [eight-program build](../unseen/README.md#reproduce). Use the extended working directory as extended and the unseen batch subdirectory as unseen. The first trace extraction needs Unicorn. Set UNICORN_PYTHON to an interpreter with Unicorn 2.1.4 and NumPy. Download scripts require network, Git and curl. CBP extraction also requires zlib. If cached, RSD_SOURCE may point to a local clone with the pinned commit.

From research/rsd, pass the prebuilt directories to the following scripts. Supply paths to the four variables first.

```sh
set -euo pipefail
export JOBS=4
old="$prior/bench"
extra="$extension/extra-input"
layouts="$extension/layouts"
log=$(mktemp)
bash e19/reproduce.sh "$old" "$extra" "$layouts" |tee "$log"
w=$(head -1 "$log")
bash discovery/inputs.sh "$w" "$extended" "$unseen"
bash discovery/cores.sh "$w" "$old" "$extra" "$layouts" "$extended" "$unseen"
```

The drivers create fresh checkouts and reject existing output locations. [Serial replay](screen.sh) requires e22a's generated trimmed header in addition to the traces. The stage scripts were executed separately, then all retained simulator tables were checked against their scratch originals using [compare.py](compare.py). The serial command was rerun from compiled sources. The combined sequence above has not been executed as a single fresh network-to-results job. The independent reviews document their own commands. Additional reproductions cover [capacity](../e28/README.md), [alternate compiler](../compiler/README.md), [replacement and schedules](../lengths/README.md), [loop feedback](../loop-feedback/README.md), [first](../cbp-time/README.md) and [later](../cbp-later/README.md) CBP timing, [hardware](../synthesis/FULL.md) and [proof](../proof/README.md). No protected benchmark binaries or application traces are redistributed.

## Reading results

Every row of results.txt uses a pair on the same image, instruction count, conditional count and memory-clearing setting. Cycles are 100 times the geometric mean of test/control ratios minus 100. Negative means fewer cycles. W/T/L counts strict cycle improvements, ties and regressions. Errors are summed changes in retired conditional direction errors. dMPKI is the arithmetic mean of the per-program changes in misses per thousand retired instructions. The last column drops only the single largest cycle benefit. Rows labeled -mat exclude matmult-int for sensitivity and always accompany full results. Inputs, compiler variants and placements are correlated. These are deterministic full-image simulations with no confidence interval claimed for a larger population.

Stage numbers scope the model names. ct is compact TAGE. wg is GEHL. In E25 and E27 onward cl is a reduced TAGE with a matched speculative loop predictor and xl uses 120 extra bits. In earlier stages the loop counts were serviced only. A model number of 30 uses raw history, 31 the phase representation, 32 the same marker without age, 33 period one, 35 a fixed run count, 36 a backward-branch count and 37 a packed run-length representation. E23 serial screening uses policy numbers from phase.hpp instead. See [the decision](../DISCOVERY.md) before using pre-guard results.
