# Why GSM trains memory index 14

These four post hoc replays retain ordinary learning. A read-only monitor in the RSD RTL records both paths through `LoadQueue.sv` that can report a conflict. Direction prediction uses the ordinary [TC simulation build](../../../run/build.sh) with its DPI model. The [intervention runs](../README.md) are separate.

The store at `0x1ba8` (`sh a5,0(a0)`, `gsm_dec_LARp_to_rp`) and the younger load at `0x2038` (`lh s5,0(a6)`, `gsm_dec_Short_term_synthesis_filtering`) access the same two bytes starting at virtual address `0x8001fcee`, physical `0x02fcee`. Both have valid pipeline entries and sources, update asserted and flush clear at execution. The load maps to `(0x2038 >> 2) & 1023 = 14`.

| Run | Store cycle | First load cycle | Load minus store | Conflict source | Write cycle | Recovery cycle | Final load cycle |
|---|---:|---:|---:|---|---:|---:|---:|
| ct38 | 394290 | 394290 | 0 | Same cycle | 394291 | 394293 | 394371 |
| cl30 | 395268 | 395265 | −3 | Load queue entry 9 | 395269 | 395271 | 395332 |
| ct30 | 417958 | 417980 | +22 | None | — | — | 417980 |
| cl38 | 394099 | 394103 | +4 | None | — | — | 394103 |

In ct38 the queue reports no pick. The simultaneous load has queue pointer 9, following the store's boundary of 8 with queue head 8. In cl30 no load executes alongside the store. The queue selects entry 9 with a matching block, completed load and valid sources. Both writes occur with 536,517 retired instructions. Three cycles after the store executes, recovery includes the load in active-list slot 41 and excludes the store in slot 5. The original load does not retire. A newly renamed instance does.

The store retires at ordinal 536,518 and the load at 536,554 across all four runs. The first 37 renamed PCs spanning this pair in ct38, cl30 and cl38 exactly match the 37 retired PCs. This supports a memory-order replay on the observed control path. Squashing alone would be insufficient evidence of a wrong control path. In ct30 the branch at `0x1bb0` predicts taken on the loop exit. After removing the six flushed entries in slots 8 through 13 the same PC sequence remains. The other three runs predict this exit correctly. The observation identifies the immediate memory conflict but cannot isolate which prior branch decisions produced the execution timing.

## Checks and replay

From `research/rsd` run the first two lines for the offline check. For a new simulation set `batch` to the [transfer build](../../../transfer/) output with `gsm_dec.elf` and `gsm_dec.hex`. The build accepts a local RSD git repository via `RSD_SOURCE`.

```sh
here=tc/admission/memory/trigger
python3 -B "$here/verify_trigger.py"
scratch=$(mktemp -d)
"$here/build.sh" "$scratch/core"
"$here/run.sh" "$scratch/core" "$scratch/jobs" "$batch"
python3 -B "$here/verify_trigger.py" --replay "$scratch/jobs"
riscv64-elf-objdump -d "$batch/gsm_dec.elf" | grep -E '1ba8:|1bb0:|2038:'
```

[Raw evidence](trigger.tar.xz) includes every conflict, request and applied write plus a detailed window spanning retirement counts 536,350 through 536,750. [Training](training.csv) gives all 32 events. Ignore fields `ptr` through `match` when `picked=0`. [Observations](observations.csv) uses decimal addresses, bounded-window PC and serial ID matches, and one-based retirement ordinals adjusted for dual commit. Serial IDs wrap. [Summary](summary.csv) matches all 29 fields of the ordinary runs. The verifier also compares normalized deterministic logs against [the original run archive](../../train_0_transfer.tar.xz) after removing diagnostics, the inactive admission counter and simulator footer lines. The optional `--reference` argument additionally checks the original scratch summary CSV.
