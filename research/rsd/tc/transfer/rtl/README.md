# Hardware replay of the additional RV32 cohort

The eight [eligible images](../README.md) each run twice on the same RSD RTL build. Mode ct30 uses raw history and ct38 uses P12. The [16 summaries](rtltransfer.csv) and [archived job files](rtltransfer.tar.xz) retain both runs, including all retired conditional SITE records. The archive contains a digest of each image in place of the executable itself.

**P12 saves 3,322 direction misses while taking 14,424 additional cycles.** The raw runs took 6,779,939 cycles and P12 took 6,794,363. The arithmetic mean of per-program cycle changes was +0.1633%. Four programs have fewer direction misses, three have more and one ties. The verifier checked 1,978,632 retired conditional predictions and a logged total of 27,148,604 lane comparisons.

| Program | Raw misses | P12 misses | Whole difference | Kernel difference | Cycle difference |
|---|---:|---:|---:|---:|---:|
| bitcount | 811 | 473 | −338 | −340 | −5,921 |
| bitonic | 5,346 | 5,498 | +152 | +157 | +3,964 |
| cjpeg_transupp | 6,072 | 5,990 | −82 | −81 | −1,151 |
| h264_dec | 77 | 77 | 0 | 0 | 0 |
| adpcm_dec | 142 | 143 | +1 | +1 | +840 |
| gsm_dec | 4,145 | 799 | −3,346 | −3,346 | +11,417 |
| powerwindow | 9,847 | 10,151 | +304 | +300 | +5,892 |
| khash | 1,834 | 1,821 | −13 | −12 | −617 |
| **Pooled** | **28,274** | **24,952** | **−3,322** | **−3,321** | **+14,424** |

Inside application calls, 10,781 corrections and 7,460 regressions reduce misses from 27,876 to 24,555. Setup and driver work account for one net correction. Startup and finish each have zero net change. Without gsm_dec the seven other jobs have 24 more misses overall, 25 more in application calls and 3,007 more cycles. Their equally weighted mean difference still favors P12 by 0.371 misses per thousand conditionals. This is a concentrated result sensitive to the choice of aggregation.

## A same-history collision in the hardware logs

The [largest absolute site change](focus.csv) is the branch at byte PC 8244 (0x2034) in `gsm_dec_Short_term_synthesis_filtering`. This site was selected after inspecting the data. Of 24,960 executions, raw misses 3,122 and P12 misses 11. The 3,111 net corrections account for 93.65% of the pooled reduction. Across gsm_dec, branch recoveries also decrease from 4,292 to 952 while cycles increase. The logs do not isolate the cause of that timing change.

At this site the pair of logged words 528349151 (raw) and 83752927 (P12) occurs 3,047 times. In **every** such instance the same PC and raw word occur exactly 12 and 6 retired conditionals earlier. The three P12 words decode to the same period-six template with ages 35, 41 and 47. Both preceding answers are always not taken. At age 47, 3,044 answers are taken and three are not taken. Raw always predicts not taken on those 3,047 exits. P12 corrects 3,041 errors and introduces three. The verifier checks the ordered triples against both logs. The focus table groups the entire site's predictions by both logged histories and the actual direction. Its age field is nonzero only for active countdowns.

## What is checked

[The verifier](verify_rtl.py) constructs the ordered jobs from the admission log, register reference and architectural branch counts. It uses the [independent parser](../../audit/verify.py) to recover all 29 summary fields from archived data. It checks mode, image digest, stop state, registers, empty serial output, event accounting, retired errors and the lane comparison count against the two reads per cycle. Lane counts and the absence of RTL mismatch assertions come from the simulator. The archive does not contain a stand-alone transcript of every speculative lookup.

For each program and mode, the verifier checks SHA-256 over the ordered byte PC and direction pairs against the [independent RV32 execution](../audit.csv). It also matches every retired PC and direction across modes. [Masks](masks.csv) store run-length encoded phase labels from the RV32 checker, one label per retired conditional. Labels 0 through 3 represent startup, initialization and driver, the designated application function including callees, and all work after the repetition wrapper. The verifier checks mask digests, interval counts, boundaries and application invocation counts. With a rebuilt batch it also recomputes the masks from the binaries.

[Paired attribution](phases.csv) counts a correction when raw is wrong and P12 is right, and a regression in the reverse case. Differences are P12 minus raw. The [site table](sites.csv) groups by program, phase and decimal byte PC, including sites where the two models agree. The [sensitivity table](sensitivity.csv) retains all programs in the first row, then omits each in turn. It reports pooled differences and arithmetic means of the individual programs' differences per 1,000 conditional events in the named interval. The mean cycle change uses each program's full raw cycles as denominator. Per-event comparisons describe two separately steered executions. They cannot assign cycles or a causal effect to one interval.

## Reproduction

Run `python3 -B verify_rtl.py` here with Python 3.10 or later for offline verification. To regenerate the phase masks as well, supply `--batch "$batch"` with the [rebuilt reference batch](../reproduce.sh), a host C compiler and the RISC-V binutils on the path. The optional record mode expects a fresh destination with no earlier archive or derived tables.

Run the following commands from the RSD research directory to create a new evidence set. The core path contains the RTL build under Processor. Use a new output directory and the eight-program reference batch.

```sh
python3 -B tc/run/execute.py "$rtl_core" "$output" /tmp/x /tmp/x "$batch" \
    --cohort extra --grid ct30,ct38 --jobs 2
python3 -B tc/transfer/rtl/verify_rtl.py --record "$output" --batch "$batch"
```
