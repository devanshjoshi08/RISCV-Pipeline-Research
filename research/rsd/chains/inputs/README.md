# CBP 2025 validation regions

The [selection](SELECTION.md) reserves the second regular member of each of six archives in [CBP2025 Full Traces](https://doi.org/10.5281/zenodo.15883615), version 15883615, by Saransh Jain and Rami Sheikh. The [Zenodo metadata](https://zenodo.org/api/records/15883615) lists CC BY 4.0. Consult the record and its [readme](https://zenodo.org/records/15883615/files/readme.txt) for source terms. The public dataset includes championship training data and emphasizes high miss rates and performance sensitivity. A fresh archive member provides a holdout by trace identity within this study. It does not establish independent applications or representative sampling. This directory contains no trace bytes or prediction measurements.

## Captured inputs

All six second members are named `GROUP/GROUP_1_trace.gz`. The 14,400,000 verified records include 2,400,000 warm-up records. They contain 1,884,999 conditional instructions including 313,681 in warm-up. The repacked windows contain 349,501,743 uncompressed bytes. The [transfer ledger](SELECTION.md) reports 657,564,096 newly obtained unique archive bytes. These counts exclude metadata, headers and reader source files.

The integer, media and infrastructure prefixes initially ended during a record at 124, 113 and 87 million archive bytes respectively. The 308 million byte compression prefix ended before the second member. We extended the same ranges until the selected records were complete. A web request returned HTTP 504 and was retried in smaller pieces. All final range sizes and digests passed. No input was replaced.

## Reproduce from this directory

The quick check only inspects the manifests and prior selection. For a complete offline check, supply the local range directory's parent and the pinned CBP source root as two arguments.

```sh
python3 -B extract.py
python3 -B extract.py "$work" "$cbp"
```

For a new acquisition outside the repository, use Python 3.10+, curl, C++17, zlib and a little-endian host. Only four source files from the [pinned CBP revision](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0) are required. The offline script checks each source digest before building a standalone reader in scratch.

```sh
set -eu
work=$(mktemp -d /tmp/cbp-chains.XXXXXXXX)
cbp="$work/cbp"
mkdir -p "$cbp/lib"
rev=607496629452740887dc1b90a46834cc90dda1e0
for name in trace_reader.h sim_common_structs.h gzstream.cc gzstream.h
do
    curl -fsSL --max-filesize 140000 "https://raw.githubusercontent.com/ramisheikh/cbp2025/$rev/lib/$name" -o "$cbp/lib/$name"
done
python3 -B fetch.py "$work"
python3 -B extract.py "$work" "$cbp"
```

[fetch.py](fetch.py) accepts `--cache DIR` with the six original 24 MiB `GROUP.xz` prefixes and `--media FILE` with the [later media extension](../../cbp-later/inputs.csv) from byte 25,165,824 through 47,999,999 inclusive. Omit either option to fetch those ranges. Existing complete chunks are checked and reused. [ranges.csv](ranges.csv) lists half-open byte offsets and SHA-256 for each chunk. Each archive's final range is its 64 KiB tail. Its index and footer CRCs are checked, confirming one XZ block. No full-archive checksum is claimed. All network ranges use HTTP Content-Range and exact length checks.

## Interpretation of the checks

[extract.py](extract.py) decompresses each XZ prefix, verifies the first tar member against the prior manifest and advances to its padded end. It validates the next regular header and consumes the beginning of its gzip data. [The independent decoder](../../external/reader.cpp) and the unmodified [CBP TraceReader](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h) compare instruction fields to establish the byte boundary after 2,400,000 architectural records. The first 400,000 are warm-up. The extractor repacks exactly this interval and runs both readers again to EOF, verifying the same statistics, conditional ordinals and branch bytes. The parent gzip trailer and the XZ block checksum are outside the downloaded prefixes. Per-range, extracted-byte and branch-stream hashes make this partial extraction reproducible, without certifying unvisited suffixes.

[inputs.csv](inputs.csv) records member paths, declared sizes, byte offsets to member data in the uncompressed tar, prefix hashes, reader counts and output hashes. `source_bytes` excludes the tail. The canonical `record_sha256` covers raw uncompressed records. `input_sha256` covers the regenerated `windows/GROUP.gz` at gzip level 1 with zero timestamp. A different zlib encoder can change this container hash, in which case the checker reports the difference and still requires identical record and branch bytes. `branches/GROUP.br` uses the [existing nine-byte format](../../external/reader.md) with a truncated PC. Use the full gzip records for 64-bit addresses. No predictor is built or invoked.

## Code overlap

Compare each new window to the union of the two [earlier](../../cbp-time/windows.csv) and [following](../../cbp-later/inputs.csv) windows of member zero in the same category. After checking all raw hashes, [overlap.cpp](overlap.cpp) reads instruction fields via TraceReader and ignores branch outcomes, targets, operand values and accessed data addresses. At each full PC record a signature of instruction class and both ordered lists of register identifiers. Exclude PCs that show more than one signature from signature matching.

[overlap.csv](overlap.csv) counts unique shared addresses and addresses with the same signature. A run starts at any observed PC with signatures at 24 consecutive four-byte addresses, irrespective of dynamic order. Runs overlap. Compare each new run to old runs at the same PC and anywhere in that category. The last column counts unique new PCs covered by at least one matching run at any address. These are coarse features, without exact opcodes or immediates. Matches may come from common libraries, startup sequences or shared program code. Low overlap can also arise from distinct phases in the same binary.

Pass the two existing directories containing the previous gzip windows to replay this comparison. It uses no predictor. Add `--emit` to print the table.

```sh
python3 -B overlap.py "$cbp" "$prior_a" "$prior_b" "$work/windows"
```

**Media shows extensive reuse.** Of 23,759 new media PCs, 23,747 have the same signature at the same address in the prior union. Of 19,566 new runs, 19,556 match there at the same address. This is consistent with another region of the same code. The record provides no program identities to confirm it. Integer and floating point each have 117 new PCs covered by matching runs. The corresponding counts are 282 for compression, 556 for infrastructure and 1,133 for web. Treat these six inputs as distinct trace members. Do not infer application-level independence or remove media based on this audit.
