# Independent audit of the six longer applications

**The adjacent-window test saves 0.0473% in cycles against matched exit-only prediction and 0.0237% against the extra-history-bit control.** Both comparisons split three faster, three slower, with no ties. The break-even clock-period increases are about 0.04737% and 0.02371% respectively. The larger difference from ordinary TAGE includes the separate loop predictor and a smaller bimodal table.

[Predeclared contrasts](../window/PLAN.md) · [Program results](runs.csv) · [Paired changes](paired.csv) · [All comparisons](summary.csv) · [Largest site changes](extremes.csv)

| Candidate / control | Cycle change | Faster / slower | Median | Omit one, range | Direction errors |
|---|---:|---:|---:|---:|---:|
| Repeat / exit-only | −0.0473% | 3 / 3 | −0.0059% | −0.0598 to −0.0234% | −421 |
| Repeat / older bit | −0.0237% | 3 / 3 | −0.0028% | −0.0415 to −0.0008% | −48 |
| Repeat / full override | −0.0225% | 4 / 2 | −0.0142% | −0.0880 to +0.0376% | −109 |
| Repeat / literal exit | −0.0760% | 4 / 2 | −0.0350% | −0.0952 to −0.0357% | −640 |
| Combined / repeat | +0.0171% | 3 / 3 | +0.0034% | −0.0056 to +0.0385% | +53 |
| Repeat / ordinary raw | −0.4139% | 4 / 2 | −0.3756% | −0.5088 to −0.2145% | −1,573 |
| Exit-only / ordinary raw | −0.3668% | 4 / 2 | −0.2511% | −0.4513 to −0.1548% | −1,152 |
| Repeat / long | −0.3328% | 4 / 2 | −0.3045% | −0.4944 to −0.1171% | −1,092 |
| Repeat / joint | −0.3140% | 4 / 2 | −0.2839% | −0.4827 to −0.0956% | −698 |

Geometric means weight programs equally. Negative cycle changes favor the candidate. Event counts are summed differences. Starting at first retirement, cycle 4,113 in all runs, gives −0.0474% against exit-only and −0.0238% against the older bit.

SMAZ and Quadsort account for 417 of 421 net errors saved against exit-only. Against the older bit, Quadsort alone saves 115. Across all sites that comparison saves 1,173 errors and adds 1,125. **Redirects increase by 188** while the branch performance signal falls by 127. All four additional memory-order redirects occur in TOML. These event labels do not partition redirects. No both-taken conditional target mismatch or ordering flush appears in any job.

Omitting Quadsort leaves only a 0.0008% cycle advantage over the older bit. In a post-hoc check of all 15 omitted pairs, 14 retain a gain over exit-only and 13 over the older bit. Without SMAZ and Quadsort, Repeat costs 0.0019% versus exit-only. Without Quadsort and TOML, it costs 0.0185% versus the older bit. This is a concentration check on purposively selected programs.

## Attribution

The [reference split](phases.csv) found five shared PCs, three across SMAZ and its verifier and two across the TOML driver and library. The original site counts yield only [bounds](paired.csv). The [passive replay](retirement.tar.xz) resolves the phases at retirement. Stripping the new records exactly reproduces the original logs.

[Measured phases](timing.csv) · [Phase comparisons](regions.csv)

The benchmark body alone gives **−0.04874% against exit-only** and **−0.02359% against the older bit**. Omitting Quadsort leaves −0.000085% in the second comparison. Against exit-only the error changes are zero before the body, −5 in driver code, −418 inside selected calls and +2 after the body. Against the older bit they are 0, −8, −41 and +1. Of the 195 extra errors at SMAZ’s shared `memcmp` site 7552 versus the older bit, 192 occur in calls and three during verification.

The body spans first through last retirement in `benchmark_body`, including the driver and [specified calls](phases.py). Retirement slots in different phases can share a cycle. For additive counts, `charged` assigns each gap to the next retirement, with reset delay assigned to startup. Calls and driver interleave. These measures describe one continuous run, including the influence of prior training.

## Training limits

The [packet diagnostic](packets.csv) selects Repeat’s most frequent correct and incorrect changed-vote addresses per program, keeping ties. At YXML packet addresses 8352 and 10192 the loop predictor logs 524 correct changes each. Each packet has a single observed candidate conditional. At PCs 8356 and 10204, seven consecutive taken outcomes immediately precede 530 of 538 and 529 of 536 local not-taken outcomes. These two PCs account for 1,047 of 1,052 errors saved versus ordinary raw. They incur 36 errors with Repeat and 35 with exit-only. The stronger ordinary comparison thus tracks the shared loop policy. Quadsort PC 11864 has exactly 824 repeats of seven taken then one not-taken.

SMAZ packet 6168 logs 273 correct and 1,116 incorrect changes. The retired site there incurs 775 more errors than raw even as the image saves 11,052 cycles. Packet addresses can cover multiple sites. Only qualifying [loop updates](../../second/loop/README.md) report changes, so these votes cannot establish causal attribution. No FIFO overflow appears in 36 guarded-loop logs. Updates may still be pending at termination. Each program crosses the same number of [periodic usefulness clears](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TageTable.sv#L107-L117) under all policies. Their position relative to training can still differ.

## Recheck

From here, the first two commands require only Python 3.11 or later. [The verifier](verify.py) reads all three original archives and checks the banners, exact grid, architectural and retirement totals, all 7,990 site records and aggregate error counters. Native and raw logs agree byte for byte after raw's three option lines. [The phase checker](timing.py) validates the extra records, including each region's site counts, errors, targets and the six native/raw pairs. Both checks use archived evidence. The complete architectural replay against each trace happens inside [the original runner](../../second/core/study.cpp).

```sh
python3 -B verify.py
python3 -B timing.py
```

To rebuild the phase evidence, set `A` to the full [application build](../apps/README.md), `W` to the three original [Verilator builds](../window/build.sh), and `R` to an empty scratch directory. Use the same toolchain. [Relinking](relink.py) compiles the [additional checker](retirement.hpp) against copies of the frozen model archive and runtime objects. These inputs remain byte-identical. The [runner](replay.py) checks every original log before using the new measurements.

```sh
python3 -B phases.py "$A"
python3 -B packets.py "$A/batch"
python3 -B relink.py "$W" "$A" "$R"
python3 -B replay.py "$R" "$A/batch" --workers 3
python3 -B timing.py --logs "$R/logs"
```
