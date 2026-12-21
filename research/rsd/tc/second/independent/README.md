# Nine-program independent audit

The [checker](check.py) reads the three [validation archives](../validation/) directly. It verifies the nine accepted applications and the documented filterbank exclusion, decodes every RV32 conditional target, checks execution counts and taken counts at each address against the [functional references](../newapps/sites.csv), and checks the startup flags, retirement and error totals. All **99 logs** pass. All nine raw logs match the native logs byte for byte after removing mode identifiers. There are 601 program and PC pairs, 839,676 conditional executions and 493,412 taken outcomes. No guarded loop log reports a FIFO drop.

## Paired results

Percentages are geometric means of per-application cycle ratios minus one. Negative changes mean fewer cycles. Each program has weight one regardless of instructions or repeated work units. Errors are totals, so large programs have more influence on that column. See the [pair summaries](report.csv), [application changes](influence.csv) and [retired PC results](sites.csv). The first three rows below follow the [frozen plan](../validation/PLAN.md). The additional comparisons and class breakdowns are diagnostic.

| Candidate / reference | Cycle change | Faster / slower | Omit-one range | Error change |
|---|---:|---:|---:|---:|
| Joint / raw | −0.419% | 4 / 5 | −0.578% to −0.183% | −375 |
| BothJ / both | −0.430% | 6 / 3 | −0.496% to −0.196% | −588 |
| Joint / both | +0.123% | 3 / 6 | −0.113% to +0.428% | +947 |
| Both / raw | −0.541% | 6 / 2 | −0.643% to −0.316% | −1,322 |
| Exit / raw | −0.512% | 6 / 2 | −0.618% to −0.284% | −1,221 |
| ExitJ / exit | −0.348% | 5 / 4 | −0.458% to −0.103% | −499 |
| BothJ / raw | −0.969% | 7 / 2 | −1.131% to −0.803% | −1,910 |

Both and exit use the guarded dedicated loop table, respectively permitting overrides on the body and exit or only the exit. J enables joint history encoding. The loop arms all use half the original bimodal capacity. Base alone changes the geometric mean by −0.0022% and saves four errors relative to raw. The combined design looks useful on these fixtures. It does not follow that joint alone beats a dedicated loop predictor.

* Joint versus raw has a **positive median** of +0.0455%. Omitting any two applications still gives −0.699% to −0.037%. Its 375 fewer errors combine 819 fewer on 70 PCs with 444 more on 90. Projection alone saves 421 and improves six programs. Joint versus projection saves 0.0945% in geometric mean cycles but adds 46 errors and loses on six programs.
* BothJ versus both remains favorable when omitting any two applications, from −0.576% to −0.106%. The improvement is concentrated in the seven library programs (−0.560%). The two DSP programs together give +0.025%. The largest application improvement is cobs at −2.287%. Omitting cobs gives −0.196%.
* Joint versus both changes sign without fft (−0.113%, 63 fewer errors). Omitting cobs yields +0.428% and 1,278 more errors. The two prominent applications pull in opposite directions.

The report's min1 and max1 omit one program and min2 and max2 span all 36 omitted pairs. Excluding startup removes cycles before the first retirement. The influence table's corrected and introduced columns count **candidate** packet overrides relative to its own saved vote. These are not differences between two executions. Site residuals remove the largest absolute PC error change arithmetically. None of these calculations assigns cycle savings to a specific PC.

## Which code changed?

The [ELF and trace replay](locate.py) labels every PC using function symbols and dynamic entries and returns for the [named kernels](../newapps/qa.py). A PC visited in more than one category stays mixed. DSP initialization encompasses the calls to fft_init and iir_init including their callees. Other includes drivers, support code outside these calls and verification. The UTF-8 kernel definition covers the benchmark wrapper. The [locations](locations.csv) and [totals](attribution.csv) give the following changes in retired direction errors.

| Exclusive dynamic context | PCs | Joint − raw | BothJ − both | Joint − both |
|---|---:|---:|---:|---:|
| Named kernel | 359 | −237 | −569 | −24 |
| DSP initialization | 70 | −100 | +5 | +1,026 |
| Other | 161 | −36 | −19 | −51 |
| Mixed | 11 | −2 | −5 | −4 |

FFT PC 6428 is in [fft_convert during input conversion](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/kernel/fft/fft.c#L225-L288). It repeats twelve taken outcomes and one fallthrough 1,024 times. Raw, long, projection and joint each miss 1,029 times. Both misses eight times. IIR PC 6248 is the [volatile mask pass over the coefficients](https://github.com/tacle/tacle-bench/blob/c6a0d73e47bbd2bc86e34637156fb26dd4d5cf08/bench/kernel/iir/iir.c#L74-L104) in iir_init, repeated 108 times. Joint saves 110 versus raw at this PC. The IIR main kernel alone adds one error. Minmea PC 9312, saving 59, belongs to strlen. These are whole-program effects, with substantial contributions from work outside the named kernels.

The [period scan](periods.py) measures the longest period-12 suffix **before** each retired conditional outcome, across PCs. For width W, pW counts lengths at least W, activeW restricts them to W through W+126, and breakW counts outcomes ending that active repetition. It also counts completed runs at each individual PC, from the first visit or after a minority outcome through the next minority outcome. Zero-length runs count. A trailing incomplete run stays separate. A majority tie selects taken. These [offline counts](periods.csv) describe the retired stream. A predictor may use packet histories, earlier speculative outcomes and shared state. Indeed 510 PCs never follow a length-32 period-12 suffix. Of these 100 change error counts under joint versus raw (+84 net) and 105 under BothJ versus both (−132 net).

## COBS source and packet audit

The [source check](cobs.py) validates hashes, ELF symbols, the ROM fixture, branch operands and outcomes, and the complete ordered sequence of monitored updates in **each** of the 16 [block interventions](../cobs/PLAN.md). The two forward branches are inside cobs_encode at 0x1834 through 0x195b. The source mapping follows the register data flow and runtime tests.

| Byte PC | Instruction and test | Observed packet byte start / final halfword offset | Executions |
|---|---|---|---:|
| 6284 (0x188c) | `bnez a6,0x18d0` tests [source byte nonzero](https://github.com/cmcqueen/cobs-c/blob/a0f44d31e243e9c3d605ba9b7fe5e4c30d655384/cobs.c#L82-L89) | 0x1880 / 7 | 15,360 |
| 6360 (0x18d8) | `bgeu a2,a3,0x1940` checks [end of input](https://github.com/cmcqueen/cobs-c/blob/a0f44d31e243e9c3d605ba9b7fe5e4c30d655384/cobs.c#L96-L103) | 0x18d0 / 5 | 14,046 |
| 6364 (0x18dc) | `beq a4,t5,0x18ec` checks [length code 255](https://github.com/cmcqueen/cobs-c/blob/a0f44d31e243e9c3d605ba9b7fe5e4c30d655384/cobs.c#L103-L117) | 0x18dc / 7 on 14,042 visits and 0x18d0 / 7 on one | 14,043 |

Every run has 43,449 matching update records. All low 24 training-history bits match the corresponding retired prefixes. Direction disagreements in saved votes sum to the observed SITE errors at each monitored PC. This correspondence is checked here only. The [stratified results](cobs.csv) distinguish packet starts, outcomes and prior period lengths. The local/0 and short/7 endpoints reproduce raw and joint respectively.

* At PC 6284 errors fall from 791 to 579. Prior period lengths below 32 account for 11 of the reduction, 32–63 for 152, and 64–158 for 49. Longer cases see zero mistakes in both endpoints. There are 13 different completed lengths of nonzero-byte runs at this PC.
* At PC 6364 both endpoints miss **all 30 taken outcomes**, each beyond both countdown caps. The 151 to 36 improvement comes entirely from fewer false positives. Among fallthroughs with prior period below 32, errors fall from 119 to four. Even with the 32-bit view disabled at this site, enabling that view only in the 0x1880 block takes the long-history baseline from 155 to 36 errors here. A direct effect of changing this site's own 32-bit key cannot explain that contrast.
* The [generator](../newapps/data.py#L61-L71) forces 510 nonzero bytes in each 1,024-byte region. Each of the three work units uses the same 5,120-byte sequence. Branch outcomes depend on data and vary in run length. Generalization to naturally occurring inputs needs separate evidence.

## Reproduction

From this directory with Python 3.10 or newer and assertions enabled, compare the stored outputs against the checked-in logs. The second block additionally requires the [rebuilt application workspace](../newapps/README.md) and its RISC-V binutils on PATH. Set `newapps` to that scratch root containing `batch`, `src` and `work`.

```sh
set -eo pipefail
for t in report sites influence; do
    python3 -B check.py "$t" | cmp - "$t.csv"
done
python3 -B attribution.py | cmp - attribution.csv
```

```sh
python3 -B periods.py "$newapps/batch" | cmp - periods.csv
python3 -B locate.py "$newapps" | cmp - locations.csv
python3 -B cobs.py "$newapps" | cmp - cobs.csv
```
