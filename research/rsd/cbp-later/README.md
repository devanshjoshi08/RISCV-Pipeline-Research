# CBP timing on later windows

[Results and verification record](outcomes.md) · [Selection before extraction](SELECTION.md) · [Input manifest](inputs.csv) · [All measured counts](results.csv) · [Contrasts](summary.txt) · [Compressed logs](logs.json.xz)

## Window and model

Use records 2,400,001 through 4,800,000 inclusive from the same first regular gzip member per category as [the first test](../cbp-time/README.md). A fresh simulator processes just those 2.4 million architectural records. Records 2,400,001 through 2,800,000 warm up predictor and core. Measure the final two million instructions, using the full counters minus the first epoch. This includes the final zero-instruction completion interval. Disjoint records from the same application remain related observations. This design compares the same procedures on different phases of execution, outside the championship's scoring protocol.

The simulator is [CBP 2025 revision 6074966](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0). The [original adapter](../cbp-time/interface.patch), its [license](../cbp-time/NOTICE) and [timing assumptions](../cbp-time/README.md) apply. The [only additional patch](period.patch) selects the period-one control. All use the unmodified 4,096-bit CompactTage with separate 30-bit histories. Policy numbers 0, 1, 3 and 4 in raw logs correspond to E23 modes 30, 31, 32 and 33.

As in the first test, conditional outcomes update history in correct-path fetch order. A wrong prediction stalls fetch without modeling wrong-path instructions. Training follows the execution callback with the saved prediction-time history and current provider. There is no extra access or port-contention penalty for the predictor. Pending training at EOF remains recorded. Elapsed cycles are the simulator's own timing metric. The logged whole-run delay diagnostics include warm-up.

## Extraction and failures

The original [Zenodo archive prefixes](https://zenodo.org/records/15883615) supply five complete later windows. The 24 MiB media prefix ran out at additional record 2,185,614. The first extraction also stopped the media case because the script did not recognize the reader's specific end-of-prefix diagnostic. The [attempt log](attempts.csv) retains both events. After adding that diagnostic to the retry condition, the next extraction reconfirmed the same short read. Requesting bytes 25,165,824 through 47,999,999 added 22,834,176 bytes for media alone. No extra member was needed.

[extract.py](extract.py) checks each earlier decoded byte prefix against its [known digest](../external/reader.csv). It cuts after exactly those bytes, then uses [the independent decoder and upstream TraceReader](../external/reader.md) to identify the next 2.4 million records. A second pass reads each rebuilt gzip to EOF and verifies that branch bytes and all statistics agree. The record and branch digests in the manifest identify the data independently of gzip output formatting. Partial archives cannot establish full-file integrity. No upper-word PC collisions or unaligned PCs were found within any new window. The predictor sees low 32-bit byte PCs. Truncation can still alter a PC hash.

[evaluate.py](evaluate.py) verifies the counter totals, per-epoch errors and every conditional lookup against the extracted byte PC, outcome and independently computed register. The register check reconstructs phase history from raw outcomes and a run counter. The [run list](runs.csv) records process status. The [logs](logs.json.xz) map each group and raw policy number to its complete simulator output. Trace data, binaries and generated predictor lookup files stay outside the repository.

## Reproduction

Python 3.11 or newer, Git, C++17, make, zlib, curl, tar and a little-endian host are needed. Use the source and prefixes from [the original reader instructions](../external/reader.md). The scripts preserve the original checkout and build in a fresh scratch directory. The extractor makes only a bounded additional public range request on a short prefix.

```sh
work=$(mktemp -d /tmp/rsd-cbptime-later.XXXXXXXX)
bash build.sh /tmp/rsd-e18/cbp "$work"
python3 -B extract.py "$work" /tmp/rsd-e18/cbpdata > "$work/inputs.csv"
python3 -B simulate.py "$work" --workers 2
python3 -B evaluate.py "$work"
python3 -B archive_check.py
python3 -B report.py | cmp - summary.txt
```

Evaluation checks against the retained tables by default. The original attempt recovered the media case separately using --groups media and an extra.csv in the scratch directory. A clean rerun uses one inputs.csv. The optional --save switch refreshes retained tables and logs after all checks pass. Exact compressed hashes and log format can depend on toolchain versions. The recorded builds used Apple clang 21.0.0, Python 3.15.3 and zlib 1.2.12 on arm64 macOS.

Without raw data, `python3 -B archive_check.py` independently checks timing, misses, full and measured totals and all 42 logs across both sets of windows. Run `python3 -B report.py` to reproduce all summary contrasts. Each category has equal weight in the geometric mean of paired cycle ratios. Miss counts are summed over identical instruction lengths.
