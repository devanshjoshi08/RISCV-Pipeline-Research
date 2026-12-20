# Which branches need the global table?

20 December 2026 · Independent static review of E12 and E14, including the generated E12 Verilator C++. No new simulations.

**The simple chooser is competitive.** In [E14](../e14/analysis.txt) it beats the tagged control on 8 of 11 images but takes 0.689% more cycles by geometric mean. On ud it costs 10,685 cycles and on slre 9,517. These are particularly useful tests of a policy that routes some branches away from the global table. All eleven images are now exploratory.

## Hardware interpretation

- [E14](../e14/hybrid.svh#L9-L29) saves both directions and trains its selector on disagreements. The bit order is consistent. The [patch](../e14/patch.py#L9-L21) reuses the two provider bits. Both direction arrays train even when unselected, including jumps under [mode 0](../e14/run.py#L33-L36). Disagreements count serviced predictions, including speculative traffic.
- The global component uses 1,024 entries indexed by PC bits 11 through 2 XOR history. [Standalone g10](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/FetchUnit/Gshare.sv#L13-L21) uses 2,048 entries and shifts history left one bit within its index. The PC component drops from 2,048 to 512 entries. The selector shares its index. E14 changes both capacity and which branches collide.
- [E12](../e12/patch.py#L36-L45) saves a bank number. It checks the current partial tag when serviced and skips mismatches. A replacement with the same tag is invisible. [Usefulness and allocation](../experiments/tagged.svh#L58-L85) use service-time directions. A fetch miss followed by a new matching allocation can still train the base. Report changed providers and skipped updates separately.
- The generated E12 C++ captures both lane predictions before training, consistent with [service.svh](../e12/service.svh#L26-L54). One serviced event can read and modify several tables in one clock. Equal 4,096-bit arrays and equal event rates leave the costs of SRAM ports, read–modify–write logic, queue payloads and lookup delay unresolved.

## Direct competition

[BOOM](https://docs.boom-core.org/en/latest/sections/branch-prediction/backing-predictor.html#jump-and-jump-register-instructions) handles JAL and JALR separately from conditional direction prediction. [YAGS, §§2–3](https://american.cs.ucdavis.edu/academic/readings/papers/yags.pdf#page=3) describes a BTB bias counter that can bypass both prediction and training, then proposes tagged exceptions to a PC bias. [PMPM, §5.3](https://jilp.org/vol9/v9paper3.pdf#page=14) found no benefit from an extra 1,024-entry bias filter on its much larger predictor with a bimodal base. [Hybrid Myths, §§4.2–4.4](https://web.eecs.umich.edu/~tnm/papers/hybridmyth01.pdf#page=4) already separated aliasing gains from predictor specialization. [XiangShan](https://docs.xiangshan.cc/projects/design/en/kunminghu-v2r2a/frontend/BPU/TAGE-SC/#training-flow) already forwards recent counter updates.

## Falsify a narrower hypothesis

**Can a branch that rarely needs global prediction harm other branches mainly by occupying the update queue?** First force each E14 component alone, keeping both trained. Separate jump handling in all arms. Use a fixed list of biased PCs from a separate training input as a diagnostic. Use local predictions for those PCs in all arms. Compare three global update policies.

1. Train the global table for every conditional branch.
2. Suppress global writes for listed PCs while retaining their queue slots and service time. This tests destructive interference.
3. Remove those requests before global arbitration. This additionally tests queue delay. Preserve local and selector updates on a separately costed path or this last comparison changes the learner.

Log same-PC and cross-PC collisions, enqueue-to-service latency, provider replacements, retired conditional errors and paired cycles. Repeat with an ideal second service slot and a diagnostic table keyed by full PC and history. If only step 2 helps and the gain disappears without collisions, ordinary filtering explains it. A step 3 benefit that disappears with immediate service supports a queue effect. [E12’s small bandwidth effect](../e12/analysis.txt) makes that a demanding test. For a hardware proposal, replace the diagnostic list with a costed online rule and compare with bias filtering and YAGS at matched total cost on unseen inputs.
