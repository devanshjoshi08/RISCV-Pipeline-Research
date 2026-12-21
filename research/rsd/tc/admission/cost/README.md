# Training-side departure detector

The exact predicate compares the 29 newest history bits against a
period-12 continuation, then tests whether the serviced outcome differs
from bit 11. Bit zero is newest. This accepts shorter periods dividing
12 as well. The comparator reads the saved pre-outcome word at service.
It adds no checkpoint or predictor bits.

| Separately mapped circuit | Gates | Levels | Area µm² | ABC ps | Buffered Liberty ps |
|---|---:|---:|---:|---:|---:|
| Raw suffix alone | 32 | 4 | 38.038 | 204.93 | 227.87 |
| P12 suffix alone | 24 | 4 | 39.368 | 245.95 | 270.48 |
| Raw suffix and outcome | 29 | 4 | 42.294 | 270.92 | 296.43 |
| P12 suffix and outcome | 26 | 4 | 39.634 | 215.12 | 241.56 |
| Conventional service strobes | 5 | 3 | 7.448 | 120.96 | 144.08 |
| Raw service strobes with rule | 69 | 6 | 86.450 | 277.53 | 303.06 |
| P12 service strobes with rule | 37 | 5 | 66.500 | 256.11 | 281.38 |

[The complete local measurements](cost.csv) include equivalent RTL
spellings and separate paths from history, outcome and other controls.
The control example consumes the service strobe, highest-bank hit,
provider and final predictions, actual outcome and saved history. It
generates permission to train the ordinary provider, permission to
train the alternate, and ordinary and direct allocation requests.
Alternate training still needs its original eligibility conditions.
A direct request still needs longest-bank replacement checks. Its
allocation may fail. A longest-bank hit suppresses alternate training
on departure while ordinary provider training remains enabled.

The four strobes add 79.002 µm² for raw and 59.052 µm² for P12 relative
to the same 7.448 µm² conventional logic. These totals already include
the detector. With a split raw comparison and literal-or-extended P12
expression matching [the C++ policy](../patch.py), the additions are
74.480 and 46.018 µm². The raw detector alone with outcome then costs
38.570 µm² versus 39.634 µm² for P12. Even the ordering of the detector
areas changes with Boolean spelling. The full P12 control path from
other controls takes 203.53 ps in the main mapping versus 144.08 ps
in the baseline. The late provider or final prediction can matter even
if history is available early.

These are unplaced, isolated combinational measurements. They exclude
prediction and provider selection, replacement, usefulness, aging,
write-data and write-enable changes after the four strobes, fanout
on existing training signals, routing and sequential checks. All
inputs start together. Adding these delays to a published predictor
period would be incorrect. The [prior block layouts](../../physical/README.md)
do not include this admission policy.

## Correctness

For raw history r, the comparison is r[28:12] = r[16:0]. For the
encoded word h, the [circuit](detect.sv) tests

```text
low     = h[21:12] == h[9:0]
upper   = h[28:22] == h[16:10]
marker  = h[29] == h[5]
match   = low && (marker || upper)
depart  = match && (y != h[11])
```

The seven upper comparisons are needed for a literal 29-bit match
when the thirtieth bit breaks periodicity. For instance, from zero
history, feed one followed by 29 zeroes. The raw and P12 words are
both 0x20000000. The marker fails while the low 29 bits match. A
serviced one qualifies. When the low bits and marker match together,
the upper age field can be ignored.

[The inductive SAT check](invariant.sv) covers 61 unconstrained bits.
Reset establishes the relation between raw and encoded history. If
low and marker hold, the raw word is fully period-12 and its newest
22 bits equal the encoded ones. Otherwise the newest 29 bits agree
and the raw word is not fully periodic. The proof checks agreement
with literal bit-by-bit expansion and preservation under either
outcome using the [phase function](../../../synthesis/phase.svh).
Thus equal outcome streams, including resuming from paired checkpoints,
give identical decisions. It does not require equal decisions on two
processor runs that have already diverged. The [mapped proofs](mapping.log.gz)
also check each of the 13 gate-level circuits against the primary RTL
for all input assignments.

## Measurement and reproduction

YoWASP Yosys 0.72 maps each circuit separately through ABC with the
pinned typical Nangate45 library, BUF_X1 input drive, 4 fF output loads
and no wire loads. LEF dimensions independently verify area. A second
calculation propagates rise and fall times from explicit BUF_X1 drivers
with 10 ps external transitions. It interpolates [Liberty tables](../../../synthesis/timing.py)
and propagates independent worst slews and arrivals, which can be
pessimistic. The [fixed-netlist sweep](sweep.csv) includes 1 and 16 fF
loads and 5 and 30 ps input transitions. Only the two P12 control
variants at 16 fF exceed a capacitance and table bound. Their values
are extrapolations.

No native OpenSTA executable was available. The local STA binary
requires Linux and the experiment excluded Docker. The reported
timings use ABC and the independent Liberty traversal. An optional
[OpenSTA script](sta.tcl) is supplied for cross-checking. The generated
driver harness compiles with all 13 mapped netlists in Icarus. The STA
script itself has not been executed.

Start here with Python 3.12 and the [pinned YoWASP environment](../../../synthesis/README.md).
Set YOSYS to its executable if it is absent from PATH. Use a fresh
scratch directory. The scripts fetch and check Liberty and LEF when
they are absent.

```bash
src=$PWD
work=$(mktemp -d)
cd "$work"
python3.12 -B "$src/map.py"
python3.12 -B "$src/report.py"
cmp cost.csv "$src/cost.csv"
cmp sweep.csv "$src/sweep.csv"

# Optional cross-check on hosts with OpenSTA
python3.12 -B "$src/wrapper.py"
for net in raw_exit p12_exit raw_control p12_control raw_baseline; do
    ARM=$net sta -no_init -exit "$src/sta.tcl" > "$net.sta.log"
done
```
