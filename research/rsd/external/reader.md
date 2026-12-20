# Independent CBP 2025 branch extraction

The [selection](SELECTION.md) was fixed before testing. The [CBP 2025 organizers](https://ericrotenberg.wordpress.ncsu.edu/cbp2025-simulator-framework/) link the public [Zenodo trace collection](https://zenodo.org/records/15883615). [Arthur Perais, Saransh Jain and Rami Sheikh's reader](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h) supplies the record layout and the independent comparison. The [pinned simulator's instruction classes](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/sim_common_structs.h) define class 3 as a conditional branch. No traces, CBP source or compiled binaries are included here.

## Scope

For each category, use the first regular member in tar order from the first 25,165,824 bytes of its tar.xz archive. Directory entries are ignored. Retain architectural records 1 through 2,400,000 inclusive. One call to the official `TraceReader::readInstr` reads one architectural record. Using the simulator's `get_inst` would count separately issued pieces for some vector, memory and multi-output instructions.

[reader.cpp](reader.cpp) walks the raw gzip stream separately using zlib and the documented variable-length record layout. At each instruction it checks the 64-bit PC, class, direction, next PC, input and output register counts and conditional classification against the unmodified official reader. A short read or failed check terminates extraction. Conditional outcomes use the encoded taken flag. Each output entry is nine bytes in little-endian order, consisting of the low 32 bits of the byte PC, the 32-bit one-based architectural ordinal and the one-byte outcome. [reader.py](reader.py) independently checks the serialized length, distinct addresses, monotonic ordinals, bounds, warm-up count and outcome range. The 400,000 warm-up instructions remain in each file. The measurement window contains exactly 2,000,000 architectural instructions in each category.

| Archive | First regular member | Conditional records | Warm-up | Measured | Unique conditional PCs | With nonzero high word |
|---|---|---:|---:|---:|---:|---:|
| int | int/int_0_trace.gz | 310,089 | 16,906 | 293,183 | 299 | 297 |
| fp | fp/fp_0_trace.gz | 130,287 | 21,807 | 108,480 | 6 | 4 |
| media | media/media_0_trace.gz | 143,029 | 23,489 | 119,540 | 497 | 496 |
| compress | compress/compress_0_trace.gz | 250,253 | 41,366 | 208,887 | 361 | 360 |
| infra | infra/infra_0_trace.gz | 308,376 | 51,472 | 256,904 | 546 | 171 |
| web | web/web_0_trace.gz | 558,486 | 92,315 | 466,171 | 1,025 | 1,023 |

All 14,400,000 PCs are divisible by four. Within each window, zero distinct 64-bit instruction sites shared a low 32-bit PC. The same check passed for the conditional subset. Truncation can still change a hash that uses upper bits. Site counts are per trace and the small number of distinct FP branches limits generalization. The reader performs no prediction or algorithm selection.

## Checks and hashes

The two [public sample traces](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0/sample_traces) were read to EOF first. Both totals match the [simulator's published examples](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/README.md#sample-output-if-using-python-script-for-all-the-traces), with 997,741 instructions and 111,265 conditionals for FP, and 997,301 instructions and 128,874 conditionals for integer. All six selected traces then passed the same per-record checks. Repeating extraction reproduced all six output files and the complete [manifest](reader.csv) byte for byte.

The manifest records SHA-256 digests of the downloaded XZ prefix, the available portion of its first gzip member, the decoded bytes consumed by the selected instructions, and the emitted branch stream. For the two public examples the complete gzip file is hashed and no XZ digest applies. Member sizes describe full gzip files. Partial archives lack complete XZ and gzip trailers. These checks cannot authenticate the remaining bytes or establish full-file integrity. This is a small prefix study using separate warm-up and measurement windows, outside the championship's scoring protocol.

## Reproduction

Use Python 3.11 or later, Git, a C++17 compiler, zlib headers and a little-endian host. Run from this directory. The extractor itself does not fetch data. Existing branch files must be identical and are never overwritten.

```sh
work=$(mktemp -d)
git clone https://github.com/ramisheikh/cbp2025.git "$work/cbp"
git -C "$work/cbp" checkout --detach 607496629452740887dc1b90a46834cc90dda1e0
bash fetch.sh "$work/prefixes"
python3 -B reader.py "$work/cbp" "$work/prefixes" "$work/branches" > "$work/manifest.csv"
cmp reader.csv "$work/manifest.csv"
```
