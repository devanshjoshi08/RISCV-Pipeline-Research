# E24 paired direction outcomes

Across the eight transfer binaries, E23 records **2,925 fewer retired conditional direction misses**. Of that net difference, 2,692 (92.0%) occur with an unsaturated count in the current E23 history. Five branch sites contribute 2,601 (88.9%) of the total. One of them initializes a benchmark array. These are event counts pooled across binaries. They describe where predictions differed, with no estimate of cycles caused by a particular site.

## Paired evidence

Each [SITE record](../e24/patch.py) carries the retired PC, recorded pre-branch history, predicted direction and actual direction. [attribute.py](attribute.py) pairs ct30 and ct31 records at the same one-based ordinal within an image, requiring the same PC and outcome. It checks equal image digests, every program count and miss total and all 1,972 image/PC totals against the [E24 audit](../e24/audit.py). All 2,043,458 pairs matched. A correction is wrong in ct30 and right in ct31. A regression is the reverse. Positive net means fewer misses in ct31.

| Images | Paired events | Misses ct30 | Misses ct31 | Corrections | Regressions | Net |
|---|---:|---:|---:|---:|---:|---:|
| Development, 18 | 850,343 | 35,113 | 33,863 | 6,166 | 4,916 | +1,250 |
| Transfer, 8 | 770,823 | 23,423 | 20,498 | 8,710 | 5,785 | +2,925 |
| Alternate input B, 7 | 422,292 | 34,338 | 34,317 | 8,083 | 8,062 | +21 |

Classify each pair by the current **ct31** word using the [E23 decoder](../proof/README.md). L counts the periodic suffix of the history supplied to that predictor. The fetch lanes share a history snapshot and BTB eligibility, speculation, repair and training order can affect the two paths. L can differ from both the number of retired branches and the trip count. Zero reset is a saturated zero prefix. The last three columns show corrections / regressions.

| State | Pattern | Development | Transfer | Input B |
|---|---|---:|---:|---:|
| Nonperiodic | Other | 4,776 / 4,821 | 5,984 / 5,754 | 7,715 / 8,005 |
| 22–29 | Uniform | 62 / 39 | 5 / 2 | 0 / 0 |
| 22–29 | Alternating | 4 / 3 | 0 / 0 | 1 / 3 |
| 30–156 | Uniform | 1,106 / 42 | 2,383 / 26 | 367 / 54 |
| 30–156 | Alternating | 218 / 6 | 338 / 3 | 0 / 0 |
| 157+ | Uniform | 0 / 5 | 0 / 0 | 0 / 0 |
| 157+ | Alternating | 0 / 0 | 0 / 0 | 0 / 0 |

On transfer, all 2,750 disagreements at L = 30–156 have different stored words and ct30 equal to the entire 30-bit template implied by ct31. Across all states, 586 corrections and 493 regressions occur at **identical** stored words. The split for differing words with matching decoded low 29 is 2,771 / 58. For differing decoded low 29 it is 5,353 / 5,234. Different predictor contents, aliases, BTB behavior or service timing can change a prediction even at identical history. Differing words need not produce different folded keys or providers. These observations alone cannot isolate the causal effect of a count, or establish the improvement over a loop predictor.

## Sites behind the transfer result

The signed targets come from the actual RV32 branch encodings. ELF disassembly independently confirmed the sites below in the original unseen batch.

| Image and symbol | Branch → target | Corrections / regressions | Net | Main observation |
|---|---|---:|---:|---|
| cover, swi120 | 0x16e4 → 0x16dc | 679 / 2 | +677 | 678 corrected untaken exits at uniform L = 118 |
| cover, swi50 | 0x1700 → 0x16f8 | 676 / 3 | +673 | 675 corrected untaken exits at uniform L = 49 |
| cover, swi10 | 0x1720 → 0x1718 | 0 / 6 | −6 | All six at nonperiodic words |
| duff, initialise_benchmark | 0x1814 → 0x1808 | 620 / 0 | +620 | 619 corrected untaken exits at uniform L = 101 |
| duff, duffcopy | 0x1788 → 0x17b0 | 2 / 0 | +2 | Both at nonperiodic words |
| expint, expint | 0x17bc → 0x17f8 | 325 / 0 | +325 | Every correction at alternating L = 101, forward branch taken |
| expint, expint | 0x17c8 → 0x17a4 | 0 / 2 | −2 | Alternating L = 96 |
| expint, expint | 0x17dc → 0x17d4 | 321 / 15 | +306 | 312 corrected untaken exits at uniform L = 48 |

The [shared driver](../extended/prepare.py#L93) calls initialization on each repetition. In duff the 100-element source fill runs 623 times and its branch retires 62,300 times. Only two of the 622 net savings in duff occur inside duffcopy. Excluding the initializer site's net leaves +2,305 across transfer. Also excluding cover leaves +961. These arithmetic exclusions keep the original trajectories. Removing initialization from execution could change later behavior. In cover the two large gains occur in compiled loop backedges of the benchmark itself. In expint the forward exit at 0x17bc alternates with the backward branch at 0x17c8. That one exit contributes 325 of the 338 alternating corrections at L = 30–156.

The remaining transfer programs include stringsearch1 (+384), bubblesort (−20), qrduino (−34), ctl-stack and recursion (both unchanged). In qrduino alone 5,355 corrections compete with 5,389 regressions. Development gains include +177 in statemate's memset and +170 in fdct's memcpy. Input B's +21 includes −345 on cnt, +171 on fdct and +195 on aha-compress. Repeated inputs share program identities. They remain a separate sensitivity check.

## Reproduction

Run `python3 -B attribute.py` here with Python 3.10+ and the standard library. The default reads [the E24 archive](../e24/records.tar.xz), E24's checked CSVs and [opcodes.csv](opcodes.csv) offline. The archive stores hashes in place of the image bytes. The opcode sidecar preserves only the observed 32-bit branch words taken from the hash-verified images. Use `--live /tmp/rsd-e18` with the original run directories to check both logs byte for byte, verify both code images and regenerate the sidecar. Use `--out DIR` for a separate output directory.

* [programs.csv](programs.csv), [sites.csv](sites.csv) and [states.csv](states.csv) preserve all observed programs, sites and state classes, including zero deltas. Columns prefixed with nt count events whose actual outcome was untaken.
* [groups.csv](groups.csv) and [detail.csv](detail.csv) split each cohort or PC by state, pattern and whether the two 30-bit words differ. decoded29_diff compares ct30's low 29 against the reconstructed ct31 low 29. Missing cells have no events.
* [active.csv](active.csv) reports exact lengths, outcome and whether ct30 equals the full ct31 template for unsaturated cells with at least one disagreement. The events column includes all paired occurrences of that cell.
* [disagreements.csv.gz](disagreements.csv.gz) retains each differing prediction with both history words, directions and common outcome. These are E24 logs before the [E27 lane guard](../e27/DESIGN.md).
