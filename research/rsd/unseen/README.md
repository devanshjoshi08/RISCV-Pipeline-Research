# E23 validation inputs

The [selection](SELECTION.md) lists eight new programs chosen before calibration. They are separate from the eighteen development programs in [the frozen design](../e23/FREEZE.md). The programs use seven BEEBS source trees and one Embench source tree. Repeated calls inside a binary share inputs and do not count as new samples.

| Program | Calls | Total instructions | Conditional sites in wrapper and callees |
|---|---:|---:|---:|
| bubblesort | 9 | 418,083 | 8 |
| ctl-stack | 60 | 428,114 | 30 |
| cover | 686 | 393,038 | 6 |
| duff | 623 | 394,685 | 5 |
| expint | 333 | 397,972 | 7 |
| recursion | 280 | 397,556 | 24 |
| stringsearch1 | 85 | 412,443 | 41 |
| qrduino | 1 | 586,814 | 235 |

The eight runs total 3,428,705 instructions and 770,823 conditional branches from reset through the exit boundary. [Manifest](manifest.csv) counts within the wrapper exclude startup and verification. [Branch totals](branches.csv) cover the entire run. The exit instruction at 0x1004 counts once in the total instructions and is excluded from the jump count. A complete run and individual repetitions of its input answer different questions. The varied program sizes and small site counts warrant per-program reporting.

## Verification

[The first build](attempts-first.csv) recorded seven passes and one failure. Both stringsearch1 search routines needed the missing abort declaration for an oversized pattern. The [compiler errors](first-errors.txt) are retained. The freestanding runtime now declares abort and traps if that path is reached. The upstream pattern length is three. No source inputs or benchmark implementations changed. The seven initial successful images retained their digests.

[The builder](prepare.py) reuses the [earlier wrapper and validation code](../extended/prepare.py) with an additional overlap-safe byte move routine for QR encoding. The QR adapter invokes one original body iteration at a time. For each kernel the builder runs the upstream verifier in Unicorn with a clean output and again after changing one bit just before verification. For QR the injected fault targets the byte addressed by strinbuf. For duff the upstream code uses the array named source as its destination. All [eight final builds](attempts.csv) returned 600d0001 and all faults returned zero in [the register references](reference.csv). The wrapper checks the last result only.

The separate [opcode counter](../e12/count_reference.py) uses the same emulator. The [stock RTL check](../extended/stock.py) provides an independent architecture execution. [All eight stock runs](stock.csv) matched every integer register, final PC, result word and committed instruction count. An initial text comparison in the additional [audit](audit.py) rejected the 0x prefix in the stock register dump. The audit now compares the hexadecimal values numerically. Validation covers the final state and selected outputs. The stock cycle counts are integrity records. No E23 predictor configuration participates in image selection or calibration.

## Reproduce

Use Python 3.12.13 with Unicorn 2.1.4, riscv64-elf-gcc 16.2.0, binutils 2.47.20260726, curl and Verilator 5.052. Start from this directory and use a clean [RSD source tree at the pinned revision](https://github.com/rsd-devel/rsd/tree/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor). Build stock RSD with the makefile-only adjustments in [the existing stock instructions](../extended/README.md#rebuild). Use a scratch checkout for that build. Set PROCESSOR to the absolute path of its Processor folder.

```sh
work=$(mktemp -d /tmp/rsd-unseen-XXXXXXXX)
python3 -B prepare.py "$PROCESSOR" "$work/batch"
python3 -B ../extended/stock.py "$PROCESSOR" "$work/batch" "$work/stock"
python3 -B audit.py "$work/batch" "$work/stock"
```

The batch folder contains one named .hex and .regs file per program, every CSV needed by the RV32 driver, and the intermediate upstream sources, ELF files, binary images and ROMs. The preparation script validates both source archive digests. To verify a second build, rerun prepare.py with a fresh output folder and pass that folder to audit.py against the same stock results. Two clean builds here produced byte-identical CSV, binary, ROM, hex and register files.
