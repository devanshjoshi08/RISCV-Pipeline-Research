# Gaussian verification on released PushT numbers

23 Dec 2026, 11:22 UTC. Scope, input provenance, code references and predeclared comparisons are in [PROTOCOL.md](PROTOCOL.md). Internal denoising states only. There is no simulated or real robot roll-out, media or control output.

## Findings

A 100-step forward request on eight recorded inputs with an eight-transition proposal and one target bonus took 62.88 ms on average with the collapsed backward controller versus 113.97 ms with sequential evaluation. The geometric mean paired speedup was 1.817×. The comparison includes conditioning and model calls after loading weights. It is a preliminary CPU observation on a single mapping of one released checkpoint. Each pair uses a shared seed. Later latent vectors need not coincide because these methods consume noise differently.

| Variant | Mean ms | Mean model calls | Mean evaluated rows | Mean verification µs |
|---|---:|---:|---:|---:|
| Sequential | 113.97 | 100.00 | 100.00 | 23.46 |
| Token reflection | 63.69 | 15.00 | 116.50 | 9.72 |
| Collapsed reflection | 62.88 | 14.50 | 116.13 | 10.40 |
| Two gates | 62.78 | 14.50 | 116.13 | 10.04 |
| Numerical CDF | 62.38 | 14.38 | 115.88 | 14.33 |
| STOP rejection | 62.74 | 14.63 | 116.00 | 21.76 |

The collapsed controller carries probability z into a row with density ratio r. When reached on a mismatch it reflects with probability max(z−r,0)/(1−zr). The two-gate control first tests z(1−r)/(1−zr), then max(z−r,0)/(z(1−r)). After passing the first gate it divides the same uniform by the first threshold to obtain a conditionally uniform draw. This made all eight emitted sequence hashes match exactly. The numerical CDF control uses the analytic Gaussian tail and bisection. Both that control and STOP rejection use unscaled reflection when z=1. Time inside verification, including score comparison, clean estimate, bonus and random draws, is below 0.04% in each configuration. There is no support here for an end-to-end advantage of the collapsed rule. The improvement over sequential inference is shared across controls and driven by batching.

The [self-speculative literature](https://arxiv.org/pdf/2606.13426#page=8) motivates reusing the last verified score. The held clean proposal uses that transition's clipped clean estimate as a constant throughout a drafted block. This corresponds to an affine score that depends on the freshly proposed state. In a secondary comparison with the initial target step enforced everywhere, width eight needed 111.0 evaluated rows with held clean, 182.875 with held epsilon, 175.375 with held score and clipping, and 238.5 without clipping. Width four yielded 109.75, 142.625, 139.0 and 175.375 rows. These are exploratory, specific to prior-input carry and the model. The measured wall times between the two study runs drifted substantially with machine load. Compare paired methods within the primary panel only. The held-state method needs independent comparison to prior drafters and other data before claiming novelty or utility.

## Correctness checks and limits

* The checkpoint was parsed by static opcode inspection, ZIP slice retrieval and numeric CRC/SHA checks, without executing the checkpoint. Recorded dataset means and extrema match the stored normalizer. See inputs.py and inputs.txt.
* The NumPy FP64 implementation matched the custom CPU network on nine random-latent examples within 1.081e−6 max absolute and 1.35e−7 relative L2. 8,160 scalar outputs matched across mixed batches of 1–16 versus singleton. The input and weights are FP32. The scheduler uses FP64. No claim of bitwise official PyTorch equivalence.
* A separate replay on ids 3 and 15 reconstructed the schedule, score ratios, acceptances, reflected corrections and CDF/rejection identities. All 1,355 actual model rows matched singleton inference. Across 1,200 emitted transitions, 1,007 proposals, 40 reflected corrections, four CDF corrections and five accepted rejection samples the largest numerical discrepancy was 1.94e−14. Replay checks finite transcripts and code consistency. The distributional argument is separate in the [block derivation](../../cohort/BLOCK.md).
* Single-thread Accelerate on a shared Apple M5 host. No host isolation, cold-start or first model load in timing. No task quality, hardware speedup generalization or benefit specific to the new coupling is inferred.

## Reproduction

Work in this directory. Optional refresh via `python3 -B inputs.py` uses public archives and the existing system zstd library. Compare its output to inputs.txt before using any refreshed weights. Normal operation uses the two frozen numeric cache files.
 
```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
c++ -O3 -std=c++20 -ffp-contract=off -framework Accelerate probe.cc -o probe
c++ -O3 -std=c++20 -ffp-contract=off -framework Accelerate infer.cc -o infer
./probe
uv run --offline --no-project --python 3.12 --with numpy==2.4.2 python3 reference.py
uv run --offline --no-project --python 3.12 --with numpy==2.4.2 python3 replay.py
./infer > trial_pilot.csv
./infer 8 0 > trial_panel.csv
python3 score.py trial_panel.csv
python3 -B hold.py > trial_held.csv
```

probe.cc also writes probe.csv. Use a separate working copy to retain frozen logs when rebuilding.
