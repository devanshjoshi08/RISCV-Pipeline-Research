# Predictor layout experiment

Use a fresh scratch directory. The commands below assume this directory
as the starting directory. They write intermediate netlists, databases and
timing reports into scratch. No technology libraries, executables or model
files need to be committed. Physical databases can take several GB.

The upstream mapping uses the same pinned Python 3.12, YoWASP Yosys 0.72,
Icarus Verilog 13 and C++17 compiler as the
[earlier synthesis experiment](../../synthesis/README.md#technology-and-reproduction).
The build uses curl, shasum and uv. Supplying the optional `full/` directory
from that experiment skips recomputing its netlists. The hashes are checked
in either case.

```bash
src=$PWD
work=$(mktemp -d /tmp/predictor-layout.XXXXXXXX)
cd "$work"
bash "$src/prepare.sh"  # optional argument /absolute/path/to/full
```

The runs used the [Precision Innovations OpenROAD Debian 11 release](https://github.com/Precision-Innovations/OpenROAD/releases/tag/2024-12-14)
v2.0-17598-ga008522d8 including OpenSTA, on one thread per layout. With
that version already available, set `OPENROAD` to its executable. The
alternative below extracts binaries and runtime libraries in scratch and
uses Docker only as a Linux runtime. On Apple Silicon it requires working
Linux x86-64 emulation. The image used was debian:bookworm-slim on arm64.
The script digest-checks the OpenROAD package and a subset of Debian
Bullseye packages needed to run the executable. A stale Debian mirror can
require fetching exact packages from its archives.

```bash
bash "$src/docker-openroad.sh"
export OPENROAD=$PWD/local-openroad
```

Reproduce using the following commands. Each run starts with identical
pin assignments. The two phase control variants reuse the shared
lookup netlist and the same glue module. Placement optimizes each arm
independently. OpenROAD may produce different layouts across platforms.
Compare the recorded timings, endpoint groups, electrical limits and
placement diagnostics as well as raw file digests.

```bash
for d in raw_serial phase_split phase12; do
    bash "$src/flow.sh" "$d"
    bash "$src/flow.sh" "$d" rc endpoints
    if test -d "$work/tools"; then
        export PYTHONPATH=$work/tools
        export YOSYS=$work/tools/bin/yowasp-yosys
        export YOWASP_CACHE_DIR=$work/cache/yowasp RAYON_NUM_THREADS=1
    fi
    python3 -B "$src/links.py" "$YOSYS" global "$d" > "$d/links.log"
done
bash "$src/directed.sh"
python3 -B "$src/vectors.py" "$work" > vectors.log
python3 -B "$src/annotation.py" "$work" > annotation.log
python3 -B "$src/areas.py" "$work"
python3 -B "$src/summarize.py" "$work"
python3 -B "$src/interconnect.py" "$work"
python3 -B "$src/sweep.py" "$work"
python3 -B "$src/endpoints.py" "$work"
cmp raw_serial/pins.tcl phase_split/pins.tcl
cmp raw_serial/pins.tcl phase12/pins.tcl
```

Each step accepts the saved databases from the previous steps. For instance
`bash "$src/flow.sh" phase12 fix` restarts the buffered layout at its saved
clock tree. The `global` step only reproduces the discarded trial before
repair. Its results are invalid for comparison. The `fix` step starts from
the saved clock tree and performs the lane alias and tie-cell repairs
before routing. The package uses the
[ORFS Nangate45 platform](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/bf9f1d2b54e0a34cd87dc9c09b47aa2719a8d15b/flow/platforms/nangate45)
including the modified macro LEF, track pattern, layer RC, power grid,
routing adjustments and nominal typical Liberty. For corner sensitivity,
[the library mirror](https://github.com/SanidhyaSaxena21/8-point-FFT-Accelerator/tree/f934f7fd3653c336041d80573d2cfaa0c94984c9)
contains the same typical Liberty without the ORFS physical-only TAPCELL_X1,
plus fast and slow versions. The digest file and
[consistency check](verify_libs.py) pin and validate all views. A difference
in FILLCELL_X2 area between LEF and Liberty is irrelevant to these layouts
since they do not insert filler cells.

For an independent check of the saved figures, run the following commands
from a new scratch directory. Here `src` points to the original source
directory. Rebuilding the component areas, pin-load audit and bus
capacitances requires the full scratch files produced in the previous step.

```bash
python3 -B "$src/summarize.py" "$src/reports"
python3 -B "$src/sweep.py" "$src/reports"
python3 -B "$src/endpoints.py" "$src/reports"
for f in paths physical checks sensitivity coverage rc_sweep endpoints; do cmp "$src/$f.csv" "$f.csv"; done
```

Detailed routing is a separate, time-limited experiment. With the Docker
helper, repeat the same two jobs using `python3 "$src/cap_route.py" raw_serial`
and `python3 "$src/cap_route.py" phase12` in scratch. They record progress
at 600 seconds and exit with status 124 if TritonRoute still has work at
1,200 seconds. To run without time limits use
`bash "$src/flow.sh" raw_serial route` or substitute another design.
Only after a completed detailed route with zero DRC errors should the
optional `extract sta final` steps be evaluated. These steps are excluded
from the default experiment.

[The retention script](retain.py) creates the compressed reports under
the current directory from a completed scratch run. Run it from another
empty directory with `python3 -B "$src/retain.py" "$work"`.
The included `reports/inputs.sha256` lists scratch file digests for
provenance including databases and netlists excluded from this package.
Technology inputs and mapped netlists have separate digest files in
the source directory.
