# Independent offline RSD checks

Run from this directory with Python 3.10 or newer. The scripts use only the standard library and read the archives without extracting files to disk. They do not use the simulator's results parser.

```sh
python3 -B verify.py
python3 -B attribution.py
python3 -B test_verify.py
```

[verify.py](verify.py) expects 592 jobs. The [primary design grid](../run/PLAN.md) contains 496 DPI jobs and 48 paired RTL jobs. The [post-hoc controls](../run/extra.sh) add 48 DPI jobs. The `--primary-only` switch checks just the original six archives. When monitoring a build, `--scratch DIR` allows incomplete live directories to stand in for missing archives. This mode reports partial counts and cannot certify completeness.

| Input set | DPI | Paired RTL | Post-hoc DPI |
|---|---:|---:|---:|
| Earlier development, 18 programs | 252 | 18 | 18 |
| Earlier transfer, 8 programs | 112 | 8 | 8 |
| New transfer, 11 programs | 132 | 22 | 22 |

The script constructs the ordered job keys from the five source reference tables and explicit setting lists. Each archive must contain exactly four regular files per job in the declared order. The checks cover all 29 CSV columns, input image digest, every final register, stop PC, zero floating-point register dump, empty serial file, mode and service settings, terminal reason, model reads and writes, service accounting and missing or overflow events. The published archives contain image digests. Rebuilding the [new images](../unseen/README.md) independently verifies the bytes represented by those digests.

For the old settings, the script checks the complete E27 archive and both E29 hardware paths for each of the 26 earlier programs. There are 156 settings shared by E27 and the new DPI grid. The check requires exact equality for every summary field and a digest of the normalized log, including the cache, predictor and queue statistics and retirement markers. Normalization removes simulator source location and wall-time lines, per-event SITE records, the RTL lane-comparison line, and inactive local-loop counters absent in earlier builds. It does not ignore differences in deterministic timing counters.

All 48 paired hardware jobs must match the corresponding DPI rows and normalized logs. Their three RTL archives contain 52,620,152 lane comparisons and 5,009,548 retired conditionals. Every SITE line contributes to the direction error count and an ordered PC/outcome digest. The older programs use the agreed E29 raw and phase digests. The new programs use the [independent RV32 checker](../unseen/rv32.c). An identical PC/outcome stream does not imply identical speculative histories. The test checks the logged number of lane comparisons and the simulator's mismatch assertions. The archive has no per-lane transcript for independently reconstructing every internal prediction.

## Attribution check

[attribution.py](attribution.py) independently enumerates all 4,096 twelve-bit templates as strings, reconstructs every paired event, checks the [147 attribution rows](../run/attribution.csv) and verifies the exact phase labels against [reference digests](regions.csv). These digests were calculated from the independent RV32 execution, one byte per retired conditional. Supply `--regions DIR` to compare directly against the files regenerated with [the workload audit](../unseen/audit.py).

| Interval | Retired conditional | Raw misses | P12 misses | Corrected | Regressed | Decoded low 29 differ |
|---|---:|---:|---:|---:|---:|---:|
| Before wrapper | 49,279 | 44 | 44 | 0 | 0 | 0 |
| Setup and driver | 38,106 | 2,647 | 2,691 | 590 | 634 | 14,186 |
| Application calls | 1,486,229 | 56,170 | 56,434 | 12,387 | 12,651 | 406,146 |
| After wrapper | 120,577 | 158 | 133 | 46 | 21 | 507 |
| **Total** | **1,694,191** | **59,019** | **59,302** | **13,023** | **13,306** | **420,839** |

The last column compares the two histories actually associated with each paired branch at fetch. Their inputs can diverge even when the retired paths agree. The column is not a count of failures to decode a single shared input stream.

[test_verify.py](test_verify.py) mutates a hardware record in memory. It tests bad image digests, register dumps, serial output, PC, outcome, settings, lane count, terminal reason, cache counters, queue statistics and each summary column. One mutation flips the prediction and actual outcome together so the miss count is preserved. The ordered path check rejects it.
