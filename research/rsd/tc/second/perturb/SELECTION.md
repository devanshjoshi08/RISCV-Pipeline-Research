# Frozen COBS sensitivity protocol

Specified on 2026-12-20 before generating or measuring any new inputs. Only the original layout and run counts were inspected. Keep every one of the following 13 cases. Reject any build that fails input or replay checks and report the failure. No predictor measurements are used here.

The only editable bytes in the original RV32 image are the 5,120-byte source array at 0x2ed4 and 5,131-byte expected frame at 0x1ac8. Neither code nor addresses change. The original contains 438 zeros and 439 zero-separated runs, including the terminal two nonzero bytes. Five long runs each contribute two 254-byte chunks. The expected COBS frame size equals input length plus one plus ten full chunks for these cases.

- **Control** copies the original image byte for byte, rebuilding its expected frame independently.
- **Permutations 1–4** use Python 3.12 random.Random with seeds 101–104. Shuffle the 438 nonterminal runs as whole byte strings, including zero-length runs. Retain the final run as is.
- **Redistributions 1–4** use seeds 201–204. Reserve the same two terminal bytes. Uniformly choose ten distinct nonterminal slots to receive 254 nonzero bytes each. Partition the remaining 2,140 nonzero bytes into 438 random nonnegative lengths by uniform sampling of separator positions. Resample the partition only if a part reaches 254. Stream the original nonzero bytes in original order into the resulting runs. Keep all 438 zeros.
- **Text records 1–4** use the first 5,120 bytes of the pinned public C files ini.c, cobs.c, minmea.c and cmp.c, respectively. Frame ten long records by changing the first newline at or beyond 254 nonzero bytes of each record to NUL, capped at offset 359 if necessary. In the remainder, replace each newline with NUL and cap any uninterrupted record at 253 bytes. Require ten full 254-byte chunks. This uses actual source text with synthetic record boundaries. The zero count is allowed to change. It is a separate sensitivity group.

Rebuild only data and reference arrays, then confirm ELF segment consistency, unchanged instruction bytes and addresses, successful output verification and complete Unicorn replay against the retirement reference. Report functional counts. The RTL owner runs any predictor measurements separately.
