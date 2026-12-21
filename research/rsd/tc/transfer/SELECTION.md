# Fourth RV32 cohort

Selected after source inspection on 20 December 2026, before compiling these inputs. No predictor outcomes inform selection, sizing or failure handling. These are different program sources from the prior 37 RV32 workloads. Application domains can overlap, including sorting, codecs and containers.

| Source | Workload | Acceptance criterion |
|---|---|---|
| TACLeBench | gsm_dec | GSM speech decoder, original status and decoded PCM check |
| TACLeBench | h264_dec | H.264 macroblock decoder, upstream check |
| TACLeBench | cjpeg_transupp | JPEG coefficient flips and rotations, upstream checksum 1624 |
| TACLeBench | adpcm_dec | G.722 decoder, upstream checksum |
| TACLeBench | bitcount | MiBench population-count implementations, upstream sum |
| TACLeBench | bitonic | Recursive bitonic sorting network, upstream checksum |
| BEEBS | mergesort | Stable sort on nine input families, upstream values and indexes |
| PLB | khash | String frequency dictionary over 2,048 generated records, every final count |
| TACLeBench | powerwindow | Window controller, compare output to independent host execution |

Use unchanged TACLeBench fixtures and BEEBS inputs. Keep at most 32 full invocations if one invocation is below 350,000 instructions. Choose the first integer repeat count reaching that target or the cap. The reference limit is 3 million instructions per image. For generated input, halve the number of records if over budget. Exclude invalid or unverified images and report short cases separately if fewer than 100,000 instructions. No replacements. Final acceptance requires clean and corrupt Unicorn checks and an independent RV32 interpreter run, including agreement on register contents and conditional counts. The memory map, ISA, alignment and toolchain follow the previous 11-program set. No simulator or predictor executions are part of this selection.
