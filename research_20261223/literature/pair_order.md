# CBP25 paired memory mapping and omitted writes

## Provenance and scope

[CBP25's simulator description](https://ericrotenberg.wordpress.ncsu.edu/cbp2025-simulator-framework/) specifies scheduling by register and memory dependencies with oracle disambiguation. The local m2 large reader SHA-256 a66ebc1f892c67e26b460295e13eafc6bfa7105b99860e3c16c96eb92cfa3b32 has Git blob 93f8c00e75b1e3f7263acc5fe769fa460e0c518f, matching [the pinned public reader](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h#L45-L65). There is one aggregate address and size, plus address-mode markers. [Store pieces](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h#L520-L561) consume consecutive payload registers. [Load pieces and addresses](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h#L610-L641) use ordered outputs and increasing addresses after [base writeback handling](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h#L748-L850). With value prediction off the [scheduler](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L463-L548) checks register timestamps and pending stores by byte address. [It records](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L624-L651) result availability and store execution timestamps.

[A64 STP](https://www.scs.stanford.edu/~zyedidia/arm64/stp_gen.html) and [LDP](https://www.scs.stanford.edu/~zyedidia/arm64/ldp_gen.html) place the first assembly operand at the lower address. The trace's ordered list is separate from assembly order. [The independent scalar and frame checks](../interactions/halves/checkpoint.md) establish descending address order for the witnessed GPR payload lists. [AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst#L1228-L1240) requires a frame record to hold the previous frame pointer below LR where such records are used. Of 1,117,358 call-linked frame constructions and restores, all place X30 first in the raw list. These are repeated witnesses from the same code, not independent replications. Pair-to-pair comparisons alone can mask two matching inversions.

[The measured violations](../memory/symbols/PAIR.md) concern the model's own assumptions. For example, X11 from int_1_0 macro 450636 supplies the higher half at 450641, scalar 450657 reads that address and its dependent 450660 issues 41 modeled cycles before X11's register-ready timestamp. The prior observation differs and the intervening recorded memory explanation is unique under the proposed mapping. Missing stores, virtual aliases or unobserved context switches remain threats to any such witness. Neither the architecture nor this evidence fixes a real CPU's internal micro-op order or rules out speculation. Reversing addresses alone preserves the simulator's register order. Reversing payloads preserves increasing addresses. These legal interpretations have different schedule effects. Hold predictions fixed for direct timing and separate changes in predictor decisions. The observed timing sensitivity is small and heterogeneous, with no established end-to-end ranking reversal.

## Previous limitations

The older [CVP2 v2.2 README](https://github.com/eric-rotenberg/CVP/blob/cvp2v2.2/README.md#L5-L22) discusses imperfect inference of addressing mode and store pairs, base writeback dependence, missing or uninitialized memory, virtual aliases, SP handling and ambiguous SIMD width. Its [example memory checker](https://github.com/eric-rotenberg/CVP/blob/cvp2v2.2/mypredictor.cc#L767-L829) handles a candidate DC ZVA and checks consecutive [store operands](https://github.com/eric-rotenberg/CVP/blob/cvp2v2.2/lib/uarchsim.cc#L596-L614). [Its reader](https://github.com/eric-rotenberg/CVP/blob/cvp2v2.2/lib/cvp_trace_reader.h#L393-L401) also computes increasing addresses. The trace formats differ. No evidence here establishes the specific order problem in CVP2. The public issue and PR histories screened for [CBP25](https://github.com/ramisheikh/cbp2025/pulls?q=is%3Apr), [CVP](https://github.com/eric-rotenberg/CVP/pulls?q=is%3Apr) and [CBP-NG](https://github.com/AmpereComputing/cbp-ng/pulls?q=is%3Apr) did not reveal a targeted correction. Further private or nonindexed discussions could exist.

The all-zero 64-byte strides reported in the scalar checks are compatible with [DC ZVA](https://support.arm.com/documentation/ddi0601/2024-06/AArch64-Instructions/DC-ZVA--Data-Cache-Zero-by-VA?lang=en). Block size depends on [DCZID_EL0](https://support.arm.com/documentation/ddi0601/2025-12/AArch64-Registers/DCZID-EL0--Data-Cache-Zero-ID-Register). The pattern identifies observed effects only. The data do not reveal the opcode, cache policy or hardware completion instant.

## Independent check of the two inferred SIMD writes

At …4480 and …4484 all [596 candidate records](pair/index.csv) across six media windows use X9=0 with equal V0 halves. The latter PC always follows the former immediately and its base is 16 bytes greater. The observed index cannot distinguish shifts. [STR SIMD&FP register addressing](https://www.scs.stanford.edu/~zyedidia/arm64/str_reg_fpsimd.html) permits shift 0 or 4 for 128-bit stores, 0 or 3 for 64-bit stores. A 16-byte effect at base given X9=0 is supported. Extending a factor of eight to arbitrary X9 is unjustified.

[Scalar-only checks](pair/width.csv) read no paired payloads. They track both candidate words through the next scalar 8-byte load, erase everything on a control discontinuity, and invalidate overlapping stores including all pairs. With only unambiguous scalar prior observations, changed old data support all four words.

| PC suffix | Byte offset | First scalar matches | Known scalar prior | Changed and matched |
|---|---:|---:|---:|---:|
| 4480 | 0 | 298/298 | 168 | 168 |
| 4480 | 8 | 298/298 | 167 | 140 |
| 4484 | 0 | 298/298 | 167 | 97 |
| 4484 | 8 | 298/298 | 186 | 63 |

Reproduce from this directory using the preexisting [compressed record reader](../frontier/trace.hh). The PC candidates came from the interactions analysis. Small address diversity limits independent generalization.

```sh
mkdir -p .work
for name in index width
do
  clang++ -std=c++20 -O3 -Wall -Wextra pair/$name.cc -lz -o .work/$name
  .work/$name ../scratch/traces/cbp/media_{0,1}_*.gz > .work/$name.csv
  cmp .work/$name.csv pair/$name.csv
done
```
