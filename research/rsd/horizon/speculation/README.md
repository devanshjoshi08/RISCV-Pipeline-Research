# Does a younger redirect reveal an older mistake in time?

**Stop this trigger.** Even perfect hindsight selection from the eligible events falls below the [prespecified](PLAN.md) 0.25 actionable corrections per 1,000 retired instructions in all three cohorts. The timing of the warning is the key distinction. In the eight-program cohort the PC-pair alarm identified genuine older mistakes on 782 of 916 alarms, yet only 21 gave the required three ticks of lead.

## Scope

[Earlier work](../recovery/README.md) counted interruptions of ROB replay to assess tag refill latency. Here a selected younger **conditional** redirect is itself a signal that an older unresolved conditional might have sent the machine down the wrong path. Consider only the first such alert per older dynamic instruction and only when there is exactly one older conditional still waiting after current-cycle EX. An actionable alert needs that older branch to survive, miss its direction prediction, and reach the ordinary EX comparison at least three ticks after the alert. This allows a hypothetical two-tick response to lead by one tick. All other alarms count against precision. No predictor or recovery operation is changed.

[Per-program counts](programs.csv) and [policy comparison](summary.csv) use all 23 exposed images, exit-only loop override and window 0. All rates use entire-program retired instruction counts.

| Group | First alerts | Later retiring misses | Actionable if perfectly filtered | Perfect rate per 1,000 | PC-pair actionable / alarms | Useful precision |
|---|---:|---:|---:|---:|---:|---:|
| new9 | 2,557 | 973 | 416 | 0.097 | 89 / 479 | 18.6% |
| eight | 3,867 | 1,086 | 158 | 0.032 | 21 / 916 | 2.3% |
| long | 9,297 | 1,391 | 1,026 | 0.054 | 312 / 572 | 54.5% |

The PC-pair counter achieved the per-program threshold in zero programs. The strongest alternative captured 91, 19 and 280 actionable events respectively using only older PC XOR branch age. The pair's 89, 21 and 312 were concentrated too. Heatshrink supplied 82 in new9, rectpack 13 in eight and SMAZ 217 in long. The three-tick ceiling is specific to the first single-candidate warning after selection. An earlier trigger or multi-candidate policy would require a new test.

## Follow-up activity audit

After the primary result failed the gate, the [second pass](ACTIVITY.md) tied every selected conditional generation to its own retirement or to the older redirect that killed it. Removing the new W records restores every [first-pass log digest](original.sha256). All 178,615 selected conditional redirects are classified. Of these, 159,684 retired as mistaken predictions. The remaining 18,931 were squashed. Counting this difference as evidence for missed older **conditionals** is misleading. [Cause codes](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/Include.sv#L306-L314) identify 8,764 killed by indirect jumps (46.3%), 10,127 by conditionals and 40 by memory ordering. In sqlend, indirect jumps account for 4,736 of 4,758. Neither the indirect jump nor the superseding conditional is required to retire.

| Group | Squashed conditionals | By indirect | By conditional | By memory | Frontend enabled ticks | Replay ticks | Intervals with rename activity |
|---|---:|---:|---:|---:|---:|---:|---:|
| new9 | 1,904 | 73 | 1,831 | 0 | 5,345 | 4,087 | 166 |
| eight | 6,381 | 4,736 | 1,605 | 40 | 10,866 | 8,916 | 139 |
| long | 10,646 | 3,955 | 6,691 | 0 | 20,210 | 18,186 | 778 |

[Activity](activity.csv) uses disjoint intervals strictly after a squashed redirect and strictly before the next selected redirect of any kind. That next event can precede the ultimate squash. In 7,072 cases the killing redirect came exactly one tick later. Only 1,083 intervals had any valid rename lane. These falling-edge counts measure enabled IFetch, ROB replay state and valid rename outputs. They do not count distinct cache accesses or executed wrong-path instructions. Replay and fetch can overlap. Any benefit from useful speculative prefetching, delayed controls or saved work would need a causal intervention. The dominant distinction in these runs is between a wrong prediction that retires and a younger corrector that itself disappears.

## What counts as an indirect correction?

**The 8,764 indirect cutoffs exclude hardware-classified returns.** In this RV32IM stream [InstrDecoder](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/InstrDecoder.sv#L414-L436) classifies JALR with rs1 in x1/x5 and destination outside x1/x5 as BR_V_RET. The ALU assigns these FLUSH_RETURN (3). BR_V_JR and BR_V_JALR, including indirect calls, receive FLUSH_IBRANCH (4). An incorrectly predicted destination or failure to predict taken can cause either. Zero observed younger selected conditional generations were killed by cause 3. This does not establish zero return mispredictions elsewhere. Classification follows hardware register hints and can diverge from software intent.

The [matched sources](observed.sha256) include a direct-mapped [4,096-entry BTB](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchTargetBuffer.sv) with 16-bit tags and one destination per entry. Indirect corrections request a BT_CALL or BT_JUMP target update. Only one update source wins per tick. There is no separate history-indexed indirect target table. The [32-entry return stack](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/ReturnStack.sv) is enabled with an eight-entry recovery queue and late return support. A recognized BT_RETURN uses the stack target. The loop override applies only to conditional direction. Thus missing BTB predictions, competing updates, conflicts and varying targets can all contribute to this pattern. These observations cannot separate them or forecast the rate with an ITTAGE-class predictor.

## Observation and scope of inference

[Probe](probe.hpp) reads settled signals after every tick. It tracks conditional rename generations by seven-bit sequence number and removes squashed or retired ones. On both EX ports it decodes conditional opcodes, checks executed PC and records the per-port redirect. On every accepted conditional correction it requires a matching EX miss exactly one tick earlier, as expected from [IntALU](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/IntALU.sv) and [BranchSelector](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchSelector.sv). Simultaneous integer redirect proposals include indirect jumps. Those are measured separately from selected conditional events.

[Offline replay](check.py) checks each harness output and every dynamic retiring direction miss against the [passive retirement capture](../load/captures.tar.xz) and selected counts against [prior measurements](../recovery/trials.csv) where available. It simulates the three 64-entry filters chronologically, updating only after candidate retirement. Filtering leaves the alert stream fixed. Even detecting an older unresolved candidate and associating training with it costs hardware beyond 128 counter bits. A real machine would need the earlier fetch context, both possible destinations, precise state maintenance and a way to recover from a mistaken unsolicited correction. These observations estimate neither speedup nor energy. The workloads are small and previously studied.

## Prior work

[Armstrong et al.](https://users.ece.cmu.edu/~omutlu/pub/TR-HPS-2004-002.pdf) already explored using unusual wrong-path events to identify unresolved mistakes and begin recovery early. [Constantinou et al., 2026](https://arxiv.org/pdf/2601.13804#page=5) specifically include younger branch timing in speculative re-prediction and report limited benefits. [Eyerman et al.](https://www.computer.org/csdl/journal/ca/2020/01/09035395/1iO468OWjbW) consider preserving useful reconvergent work when misses overlap. [Pepi et al., ISPASS 2026](https://webs.um.es/aros/papers/pdfs/cpepi-ispass26.pdf) explain the effects of wrong paths on both instruction and data streams. This small test isolates an ordinary selected redirect as the cue. It establishes no priority.

## Reproduction

From this directory, run `python3 -B check.py` for offline verification. [Observations](observations.tar.xz) contain the unmodified harness output plus four line types. D gives zero-based dynamic ordinal, PC and retirement tick. TOTAL gives all selected redirects, simultaneous integer requests and selected conditional count. E gives trigger tick, younger PC, cause, count of unresolved older conditionals, first indicator, sole older PC, rename tick, sequence gap, older EX tick, miss flag, retire tick and one-based ordinal. Missing fields are zero. W gives the younger branch's own retire tick, squash tick and cause, exclusive interval stop, frontend enables, replay ticks and valid rename lanes.

For a fresh capture use the [matched build](../../tc/cross/window/build.sh) and existing verified image batches. These commands require the generated Verilator files, a C++17 compiler and the indicated scratch paths or equivalents. [Hashes](observed.sha256) identify the tested sources and object archive. The [wrapper](run.py) uses two single-threaded simulators and writes into work/. The second command regenerates the archive and CSVs, so run in a disposable copy with sibling studies intact.

```sh
z=/tmp/epoch-tc.nsR7uhRo
c=/tmp/tc-cross.yYVNyBxk
python3 -B run.py "$c/window/matched" "$z/newapps/batch" "$z/finalapps/batch" "$c/apps/batch"
python3 -B check.py --write
```
