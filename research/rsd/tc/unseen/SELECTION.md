# Independent RV32 transfer set

Frozen 20 December 2026 after source inspection and before compiling or emulating these programs. These 12 programs share no kernels with the 26 listed in [workloads](../../workloads/reference.csv), [holdout](../../holdout/reference.csv), [extended](../../extended/reference.csv) and [unseen](../../unseen/reference.csv). This is a purposeful sample of freestanding integer code. No predictor data enters selection, sizing, compilation, fault checks or rejection.

| Name | Fixed workload | Result to check |
| --- | --- | --- |
| lift | TACLeBench elevator controller, 1,001 cycles with zero stimulus | Upstream checksum |
| ammunition | TACLeBench DINO compiler arithmetic and bit-string test battery | Upstream aggregate test status |
| g723_enc | TACLeBench Sun G.723 encoder, 256 samples | Upstream output checksum |
| anagram | TACLeBench three phrases against 2,279 words | Upstream final phrase |
| isqrt | TACLeBench MiBench integer square roots, 1,001 inputs | Upstream fractional-word checksum |
| sudoku | PLB sparse constraint solver, first puzzle in sudoku.txt | Exactly one solution, all givens and all 27 groups verified |
| qoi | Reference image encoder and decoder over a 96 × 64 RGB test image with smooth, constant and textured regions | Image metadata and every pixel |
| lz4 | Block compression and decompression of 16 KiB of varied record data | Decoded length and every byte |
| puff | zlib reference DEFLATE decoder on a different generated document of about 10 KiB | Consumed length, output length and every byte |
| jsmn | Tokenize a generated array of 96 JSON records with nested values, escapes and varying fields | Token count, types, locations and extents |
| picohttp | Parse a concatenated stream of 128 varied HTTP requests | Consumed bytes, methods, paths, versions and header ranges |
| libcsv | Parse 320 varied CSV rows with quoted fields, delimiters, escaped quotes and line breaks | Row and field counts, lengths and every unescaped byte |

Use upstream application code and tests or the indicated independent answers for custom inputs. Inputs for standalone libraries are generated offline from fixed formulas. No I/O or randomized generation inside the measured execution. The benchmark harness runs through the RSD startup path at 0x1000 and the stop loop at 0x1004. Use the previous GCC RV32IM ISA and optimization settings and no padding. Each image must fit the physical memory map. The linker may use the full ROM and the RAM region below the unchanged stack top. Allow only porting work, such as freestanding library shims, ABI corrections and invoking the existing routines directly.

Aim for 0.5–2 million retired instructions. First run one invocation in Unicorn. If below 500,000, repeat the entire work unit enough times to reach 500,000, at most four invocations, resetting non-reentrant state as needed. One call is preferred otherwise. If the run would exceed the existing 3,000,000-instruction reference bound or memory limits, halve the input count on generated workloads until it fits. Keep the original TACLeBench and PLB inputs intact. Report all non-fitting, invalid and unverifiable jobs with the attempted repairs. Do not add replacements, skip inconvenient cases or size from RTL results.

Invert one low bit of an actual output after the final invocation and before verification. Require successful clean execution and rejection of corruption under fresh Unicorn instances. Compare full registers and opcode counts against the independent reference pass. Validate generated data against host-side references. Keep separate hashes for sources, images and expected results. Pass each successfully validated case on for RTL measurement, retaining any subsequent failures in the report.
