# CVA6 tiny directed feasibility flow

`core_run_all.sh` executes eight hand-encoded RV64I images through the actual
`ariane`/`cva6` full core and converts probes through `cva6_rvfi`.  It compares
the complete retired architectural sequence (`pc`, instruction, destination,
write data, trap) and the terminal output signature between baseline and
candidate builds.  It does not use Spike, a RISC-V compiler, or a synthetic
retire signal.

Run `./core_run_all.sh`. Results live in `build/` and are ignored by git.  The
script compiles profile B as `SGF_SPECULATIVE=0` and profile C as
`SGF_SPECULATIVE=1`; those are the only compile-time differences between the
two binaries.  Verilator assertions are enabled in both builds.

The `stalled` scenario waits until its branch is at the issue head, then holds
the real accelerator issue-stall input for four clocks.  The exception scenario
installs a trap handler and executes an illegal instruction after a resolved
branch.  `late_fault` uses an older misaligned load (load-address-misaligned,
cause 4): the younger branch resolves and updates committed GHR one clock before
the older exception redirects, then never retires.  That test intentionally
demonstrates the resolution-versus-retirement ownership boundary.

## Resolution-trained performance flow

Read `PERFORMANCE_MODEL.md` before using the performance flow. It freezes the
microarchitectural approximation, matched B/C policy, predictor geometry, and
pilot gate used for the reported experiment.

Build all ten timing-neutral RV64 images with:

```sh
./benchmarks/build.sh
```

Run a single image with `benchmark_run.sh <workload> <baseline|candidate>
<image.hex> <expected-signature>`. Profile B is `baseline`; profile C is
`candidate`. Compare the resulting pair with:

```sh
python3 benchmark_compare.py \
  build/performance/baseline/<workload>.log \
  build/performance/candidate/<workload>.log \
  build/performance/baseline/<workload>.rvfi \
  build/performance/candidate/<workload>.rvfi
```

The comparator requires exact ordered architectural effects, matched retired
instruction and eligible conditional-branch counts, and the same functional
signature. Generated binaries, logs, and RVFI traces live under `build/`.
