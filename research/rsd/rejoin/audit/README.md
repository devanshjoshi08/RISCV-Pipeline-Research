# Independent wrong-path writeback census

[The reuse plan](../reuse/PLAN.md) asks whether squashed results could supply useful work on the resumed path. This check establishes only how many already completed instructions have a later matching PC and instruction word. The subset is the same three exposed long programs used in [timeliness](../../horizon/timeliness/README.md).

| Program | Retired direction misses | Squashed OP / OP-IMM with earlier WB | Match in 16 | Match in 32 | Distinct first matches in 32 | Match in 32 including same-tick WB |
|---|---:|---:|---:|---:|---:|---:|
| SMAZ | 56,463 | 221,995 | 126,694 | 166,095 | 129,331 | 178,676 |
| quadsort | 17,429 | 85,833 | 39,241 | 48,286 | 45,755 | 52,251 |
| tinyregex | 6,396 | 11,353 | 553 | 1,879 | 1,851 | 3,024 |

The [summary](summary.csv) counts each killed instruction once if its PC and 32-bit word occur within the next 16 or 32 retiring instructions after the owner, including across further redirects. The first match uses the earliest such ordinal for each candidate. Distinct first matches collapse repeated credits to one retiring instruction across all episodes. On SMAZ 37,377 strict matches have multiple later occurrences in 32 instructions. The large difference between matched operations and distinct destinations matters before asking whether any operands agree.

## Identity, completion and recovery

- [The observer](census.hpp) samples the settled falling edge of the unchanged matched SoomRV model with exit-only loop support and window zero. At nonredirect rename it copies the PC and word from the core's predecode map indexed by seven-bit sequence. It asserts a free slot and clears on true retirement or squash. Sequence numbers and physical tags can recur. The third ALU lane lacks a PC read in this configuration, so the EX PC cannot identify every integer operation.
- The registered redirect's sequence cuts the younger open half of the modulo-128 range. A selected conditional correction must correspond to a matching EX miss one tick earlier. We remove younger slots on every redirect, retain a candidate list only with that owner and discard it if an older redirect subsequently kills the owner. [Superseded corrections](branches.csv) total 5,639, 832 and 1,654 respectively. Replay outputs with mispredFlush asserted never count as retirement. The baseline checks every architectural event, and no conditional target errors occurred.
- A completed operation requires a nonzero destination, a physical tag and a valid, paired flags and result output on its own integer lane 0, 1 or 2 one tick after matching execution. The flags carry the sequence. Both outputs must allow commit and carry the same destination tag as rename and EX. The primary cut requires WB strictly before the redirect. Same-tick data is a separate sensitivity because the younger ROB write is suppressed. A combinational forwarding proposal alone never qualifies.
- OP and OP-IMM use FU_INT. LUI and AUIPC are separate rows. Multiply/divide, rename-only constants and memory results are excluded. The branch-capable ports also assign FLAGS_BRANCH to integer opcode values 8–10 because SUB, SRA and LUI share codes with indirect branches. The observer checks the expected flag per lane and operation. Requiring only FLAGS_NONE would silently exclude these results.
- PC and word alone cannot validate inputs, value, dynamic identity after recovery, surviving physical versions, bypass lead, available bandwidth or a ready consumer. The horizon admits matching loop iterations and intervening recoveries. The candidate pool excludes younger work already killed before this correction. These measurements give no cycle benefit.

## Evidence and verification

[census.tar.xz](census.tar.xz) stores a row M for every surviving direction correction with zero-based retiring ordinal, PC, retirement tick, redirect tick, cause, younger slots and number of qualifying inclusive writebacks. Each A row holds sequence distance, PC, word, WB lead, lane and a 32-bit match mask with the next retirement at bit zero. The archived speculation logs alone lack killed ALU identities and writeback timing.

From this directory, the first command compares all ordinary output, every retired direction miss and every owning redirect against the [separate speculation capture](../../horizon/speculation/observations.tar.xz), then reproduces both tables. With the [pinned long inputs](../../tc/cross/apps/manifest.csv), the second command also checks every candidate word against the ROM and recomputes all match masks against the architectural trace. The third is an optional single-worker capture check using the original compiled model. Its build files are temporary.

```sh
python3 -B verify.py
python3 -B verify.py "$BATCH"
python3 -B run.py "$MATCHED" "$BATCH"
```
