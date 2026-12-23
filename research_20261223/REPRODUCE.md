# Reproduce the research archive

Start from the repository's research directory, `research_20261223`. The research began at parent revision `e317dfc`. The experiment folders retain sources, checksums, raw result tables, discovery trials, stronger controls, and failures. See [README](README.md) for the topic index and paper leads.

## Checks without model or trace downloads

```sh
python3 -B boundsearch/verify.py
python3 -B audit/scd/groups.py
python3 -B literature/scd/suffix.py
shasum -a 256 -c replay/archives.sha256
```

The probability witnesses use Python exact fractions. The graph proof uses an opaque per-vertex distance oracle. These independent checks do not test trained weights or silicon.

## Hardware and simulator reproduction

- Run the [handoff scripts](hinge/PLAN.md) on Apple Silicon with clang and Python. For example, `sh hinge/repeat.sh quiet pulse third` creates a new destination under scratch. Use the [independent challenge](audit/trio/RESULTS.md) to compare a different protocol and check the compiler-generated response dependency.
- The [Aeron benchmark](aeron/PLAN.md) retrieves a pinned upstream C client, verifies its SHA-256 manifest and compiles only the hot paths needed for the in-memory tests. Begin with `sh aeron/build.sh smoke && scratch/aeron/smoke`. The full layout test runs with `sh aeron/layout.sh`.
- Follow [trace download and verification](inputs/README.md) for CBP25, SPEC, server and graph inputs. The independent predictor checks use the derived PIP and anchor event tapes under `audit/`. The [eligibility replay](eligible/PLAN.md) and [Berti bounds](valid/README.md) describe the simulator rebuild. Some early pilots use intermediate binaries from the original workspace.
- The [MusicGen replay](audit/integer/RESULTS.md) and [masked diffusion tests](order/RESULTS.md) require compatible Apple Silicon and MLX for timing. Use the pinned downloads and manifests in each lane. [Gauss input preparation](audit/gauss/PROTOCOL.md) reconstructs the temporary numeric checkpoint and observations from the original public artifacts.
- The [ANN study](memory/ann/RESULTS.md) obtains SIFT and Fashion-MNIST independently and compares the result to [native implementations](interactions/native_ann/results.md).

## Restore optional predictor captures

The [replay directory](replay/) contains three compressed collections of derived branch prediction tapes, hit logs, simulator JSON and accompanying summaries. These are experimental outputs from the later eligibility panel. The original benchmark trace prefixes are separate inputs. A clean checkout can restore the captures to their original paths under the ignored scratch tree.

```sh
shasum -a 256 -c replay/archives.sha256
for capture in replay/eligibility-later-mode-*.tar.zst; do
    zstd -dc "$capture" | tar -xf -
done
shasum -a 256 -c replay/eligibility-captures.sha256
```

Restore from a clean checkout or a fresh copy of the research directory to preserve existing local captures. The scripts consume these archives' files after extraction. The repository also includes the fixed-format PIP streams and the compressed anchor logs directly in `audit/`.

## Archive scope

GitHub carries the research implementation and evidence, including archived negative results, original source patches, and selected replay inputs. The local workspace retains bulk upstream traces, downloaded checkpoint weights, short-lived build trees, dependency caches, and intermediate reruns. The trace and model acquisition scripts preserve source locations and checksums. Those external inputs and transient files are outside the Git archive.
