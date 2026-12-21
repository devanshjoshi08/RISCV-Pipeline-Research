# Reproduce the confirmation test

Run from `research/rsd/tc`. The offline check uses Python 3.10 or later. The optional logic test uses Icarus Verilog with SystemVerilog enabled.

```sh
m=second/memory
python3 -B "$m/verify_memory.py"
python3 -B "$m/score.py"
bash "$m/test.sh"
```

For simulation follow [the original setup](../../README.md) and [transfer build](../../admission/REPRODUCE.md). Use absolute paths for the six existing batch directories. In the same shell set `RSD_SOURCE` to a local RSD git repository or leave it unset to use the upstream repository. The stock [TC builder](../../run/build.sh) checks out revision `3ac575a1b997d826173ef9e7c890a5a1a1a94f32` in a fresh directory. The wrapper inserts [one extra patch](patch.py) before building. The archived experiment used Verilator 5.052 and a maximum of four jobs. The ordinary RSD simulation and direction models are unchanged apart from memory training and observations. The branch table remains the usual DPI model, with RSD and the memory policy in RTL.

```sh
m=second/memory
w=$(mktemp -d)
bash "$m/build.sh" "$w/core"
bash "$m/run.sh" smoke "$w" "$old" "$extra" "$extended" "$unseen" "$fresh" "$transfer"
python3 -B "$m/smoke.py" "$w"
bash "$m/run.sh" full "$w" "$old" "$extra" "$extended" "$unseen" "$fresh" "$transfer"
python3 -B "$m/verify_memory.py" --replay "$w"
python3 -B "$m/score.py"
```

## What the checks establish

- The [archive](memory.tar.xz) holds 196 jobs with simulator logs, image digests, full register dumps and serial output. The 24 initial probes comprise four direction settings on each of two programs under each of three memory modes. Eight confirmation probes are reused in the 180-job confirmation grid. The separate 16 native and rotating probe logs must reproduce the original normalized deterministic logs and all summary fields.
- The verifier reconstructs 360 control rows from [ordinary jobs](../../run/), [transfer jobs](../../admission/), [rotating jobs](../../admission/memory/) and [E29](../../../e29/). It checks code hashes, registers, serial output, architectural counts, end conditions, mode settings, original summaries and service counters. Legacy request logging stops after 40 events. Its prefix must match the applied writes. Equality of normalized logs omits simulator footer lines, an inactive training-mode marker, zero local-loop diagnostics when comparing older executables, and the new monitor. The memory policy and erasure count are checked separately.
- Every new job records each request, including those past the legacy cap. The monitor samples the actual write enable after policy selection. The checker recomputes matches from the preceding four indices, verifies every decision and reconciles the legacy prefix and total count. Request counts can exceed recovery counts. The memory predictor receives the former. All jobs with no native requests must reproduce the native logs. Each rotating probe checks the attempted clear schedule and collisions.
- `--replay` additionally verifies the patched RTL digest, scratch summaries, exact reuse of probe outputs and deterministic simulation output versus the archive. To regenerate the archive and tables in a fresh output copy without existing results, use `--record "$w"` on the verifier and `--record` on the scoring script. Existing evidence is never overwritten.
- The [unit test](test.sv) exercises reset, idle cycles, boundary indices, immediate repeats, three versus four intervening requests, duplicate eviction, admission bypass and the full 16-bit rotation wrap.
