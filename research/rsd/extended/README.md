# Seven BEEBS workloads for RSD

The seven candidates in [the frozen selection](SELECTION.md) passed on their
first build. [Calibration results](attempts.csv), [upstream output checks](reference.csv),
[body counts](manifest.csv) and [full branch counts](branches.csv) cover every
candidate. [The longer profile](long/manifest.csv) executes four times as many
repetitions with identical code. The [matched data inputs](INPUTS.md) were
selected separately after the default inputs. Their [calibration](pairs.csv),
[A results](pair-a/manifest.csv) and [B results](pair-b/manifest.csv) count
as seven additional *pairs*, all derived from the same seven programs.
There were no build, corruption-test or stock-control failures in these
28 cases. A separate clean rebuild reproduced every binary, ROM, hex, register
file and generated reference, calibration and count CSV byte for byte.

| Kernel | Default instructions | Body sites | Longer instructions | A/B conditional stream |
| --- | ---: | ---: | ---: | --- |
| dijkstra | 548,109 | 17 | 2,101,374 | Changed |
| levenshtein | 354,853 | 17 | 1,415,116 | Changed |
| fdct | 351,571 | 6 | 1,396,837 | Identical |
| aha-compress | 355,659 | 13 | 1,418,643 | Changed |
| strstr | 344,444 | 20 | 1,373,660 | Changed |
| tarai | 341,742 | 4 | 1,362,864 | Identical |
| cnt | 351,026 | 7 | 1,396,322 | Changed |

The [stream audit](streams.csv) compares every conditional PC and outcome from
reset through exit. Each pair has byte-identical executable code. Five pairs
change the stream. The tile change in fdct and the translated tarai arguments
leave control flow unchanged. These provide two data-only controls. The two
cnt inputs each execute 110,994 conditional branches with different outcomes.
A and B can have different total work, so compare predictors within an image
before aggregating ratios. The branch traces include initialization and checks.

## Method and interpretation

[prepare.py](prepare.py) extracts only the selected [BEEBS source files](https://github.com/mageec/beebs/tree/049ded9f3aeb5591f553879d3a0376b8614e9422/src)
and support header. The codeload tarball digest is
`0f608bdf00c30b6aaf7c5b81d887fa244281b581f0a69d326c9a5a5288286f31`.
The unmodified sources compile separately from the driver without link-time
optimization. Runs use RSD's CRT, loader, linker, the existing [byte routines](../workloads/runtime.c)
and [ASCII routines](../holdout/ascii.c). The integer code target is RV32IM
with Zicsr and Zifencei. The driver reinitializes and executes each default
kernel per iteration and calls the upstream verifier on the last output.
These are controlled runs of selected kernels outside the standard BEEBS harness.
The [input drivers](pairs.py) supply their own expected answers and call
BEEBS's unchanged kernels. For fdct and aha-compress they invoke the original
transform or packing functions directly.

The first Unicorn pass checks the exact number of dynamic calls, the body
interval, the verifier result and the exit. The second flips one low bit in
the returned a0 or in a named output immediately after the body. All 28
positive images return `600d0001` and every negative test returns zero.
The [E12 counter](../e12/count_reference.py) runs an additional Unicorn pass,
independently counting conditional branches, jumps and instructions and
checking the final registers. This cross-check shares the emulator.
Counts include the first instruction at exit PC `0x1004`. Body counts run
from the wrapper entry through its return, including callees. Individual
iteration results are overwritten and only the last is verified.

[Stock tests](stock.py) ran the original RSD design on [default](stock.csv),
[long](long/stock.csv), [A](pair-a/stock.csv) and [B](pair-b/stock.csv) images.
Each required PC goal, identical register x0 through x31 values, the correct
verification word and the Unicorn instruction count. These checks do not
cover every intermediate result, all memory or speculative paths. The Verilator
build used the pinned revision below with tracing disabled and warnings nonfatal.
No experimental predictor was used here. The programs have few distinct branch
sites and repeated data, so extrapolation to large applications is limited.

## Rebuild

Use Python 3.12.13, Unicorn 2.1.4, riscv64-elf-gcc 16.2.0 with RV32IM multilib,
binutils 2.47.20260726 and curl. Set `PROCESSOR` to the
[pinned RSD Processor tree](https://github.com/rsd-devel/rsd/tree/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor).
Run from this directory.

```sh
work=$(mktemp -d /tmp/rsd-extended-XXXXXXXX)
python3 -m venv "$work/venv"
py="$work/venv/bin/python"
"$py" -m pip install unicorn==2.1.4
"$py" -B prepare.py "$PROCESSOR" "$work"
mkdir "$work/long"
cp "$work/beebs.tgz" "$work/long/"
"$py" -B prepare.py "$PROCESSOR" "$work/long" --scale 4
"$py" -B pairs.py "$PROCESSOR" "$work"
"$py" -B audit.py "$work"
cmp "$work/streams.csv" streams.csv
```

The [audit](audit.py) compares generated files against the archived references
and stock summaries. For a fresh stock run, start in the directory above with
an unmodified RSD checkout. The following commands assume no existing build
changes and Verilator 5.052. Apply the build-only edits in a scratch checkout.

```sh
(
  cd "$PROCESSOR/Src"
  mkdir -p ../Project/Verilator/obj_dir
  sed -e '/^include Makefiles\/TestCommands.inc.mk/d' -e '/^include Makefiles\/EDA.inc.mk/d' Makefile > Pilot.mk
  sed -e 's/--trace /-Wno-fatal /' Makefiles/Verilator.inc.mk > Makefiles/Verilator.inc.mk.tmp
  mv Makefiles/Verilator.inc.mk.tmp Makefiles/Verilator.inc.mk
  make -f Pilot.mk -j2 sim/build
)
for profile in . long pair-a pair-b; do
  "$py" -B stock.py "$PROCESSOR" "$work/$profile" "$work/$profile/stock"
  cmp "$work/$profile/stock/stock.csv" "$profile/stock.csv"
done
```

For optional relocation controls, use a fresh directory per offset. The
three offsets below were checked in Unicorn and by the E16 reference script.
These additional 21 images have no stock run in this batch.

```sh
for pad in 4 64 256; do
  mkdir "$work/pad$pad"
  cp "$work/beebs.tgz" "$work/pad$pad/"
  "$py" -B prepare.py "$PROCESSOR" "$work/pad$pad" --pad "$pad"
  "$py" -B ../e16/reference.py "$work" "$work/pad$pad" "$pad"
done
```
