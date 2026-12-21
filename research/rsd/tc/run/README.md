# Out-of-order simulation ledger

[Protocol](PLAN.md) · [Later checks](EXTENSION.md) · [All matched cycle contrasts](summary.csv) · [Per-event attribution](attribution.csv) · [Independent audit](../audit/README.md)

All primary and follow-up variants use the [same pinned out-of-order RSD](https://github.com/rsd-devel/rsd/tree/3ac575a1b997d826173ef9e7c890a5a1a1a94f32) with the [E27 guard and service convention](../../e27/DESIGN.md). Simulations cover whole programs including initialization, training and validation. RSD is a functional and cycle model of this core, not an ISA compliance statement or a commercial RISC-V CPU model.

## Matching state

| Prefix | Direction predictor bits including control state | Loop bits | Total |
|---|---:|---:|---:|
| ct | 3,072 tagged banks, selectors and aging plus 1,024 base | 0 | 4,096 |
| cl | 3,072 plus 392 base | 512 three-way learner plus 120 speculative | 4,096 |
| lp | 3,072 plus 512 signs and 64 shared hysteresis | 440 four-way learner including live counts plus 8 generator | 4,096 |

The [compact TAGE design](../../compact/tage.hpp) has four tagged banks, 64 entries each. Each prefix gets a 30-bit live word plus every required 30-bit checkpoint. The table budget excludes that common history cost, the target buffer, shared queue, branch metadata, ports, wires and clock tree. Relative to a 10-bit history the 21 saved words modeled in the physical slice would add 420 saved bits, plus 20 live bits. Relative to the raw 30-bit control the encoded word adds zero bits. The physically modeled table is ct. Equal logical bits do not imply equal ports, delay, recovery complexity or area across predictors.

[cl](../../e25/README.md) and [lp](loop.hpp) are **dedicated speculative loop controls**, distinct from the reference TAGE-SC-L implementation. The latter compact variant uses eight tagged entries, confidence, trip and live counts, replacement, a bias toward or away from loop predictions, and shared hysteresis to pay for it. Both rewind to serviced counts on redirects and clear. A serviced count can lag and service can be out of order. Neither is an ideal in-order replay. Trace controls separately give the dedicated loop table immediate actual outcomes. The installed CBP simulator has its own update and repair semantics.

| Mode | Stored history |
|---|---|
| 30 | Raw outcome shift register |
| 31 / 32 | P2, or P2 with the countdown suppressed |
| 35 / 36 | 22 raw bits plus eight-bit continuation count or backward count |
| 38 / 39 | P12, or P12 with the countdown suppressed |
| 40 / 41 | Exact compatible families through period 5 or 12 |

## Evidence

The 26 development programs are disjoint sets of [18](dev.csv) and [8](eight.csv). Each has 14 primary rows. [Eleven newer programs](new.csv) have 12 each. [Post-hoc controls](extra_new.csv) include cl38 on all programs and mode 41 on the new programs. Rows in `extra26` and `extra11` reuse primary controls. Count each program only once. The two table lookups run with the same history in a fetch packet. Branch admission requires a BTB hit. E27 suppresses the second lane after a taken unconditional. Corrections, stalls and table service can alter the history relative to retirement. Retirement order and register checks enforce equal architectural work. The in-flight update stream can differ, as the [shadow experiment](../shadow/README.md) demonstrates.

The 496 primary simulations with C++ tables, 48 independent SystemVerilog table replays, and 48 follow-ups reproduce all 156 overlapping E27 settings. All 48 hardware replay rows match their software counterparts, with 52,620,152 actual lane checks. See [RTL development](rtldev.csv), [RTL eight](rtleight.csv) and [RTL transfer](rtlnew.csv). Each table has a corresponding .tar.xz with image hashes, registers, serial output and the original simulation log. Raw sites are preserved in the RTL archives. The [per-event classifier](attribute.py) bins P12 by the least divisor of 12 in the template for full unsaturated words. `word_changed` compares history words, not actual index/tag pairs. [Independent readout checks](../referee/histories.csv) distinguish the latter.

For each pair report 100 times the geometric mean cycle ratio minus 100, equally weighting programs. Negative favors the candidate. Summed cycle and error changes weight longer programs, so signs can differ. MPKI uses retired instructions. The median, sign counts and leave-one-program range expose concentration. The exact sign tail excludes ties and is descriptive, without multiplicity correction or a random-sampling assumption for the suite. The previously observed [matmult-int memory effect](../../audit/e27.md) remains in all development results.
