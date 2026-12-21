# Independent short-bank replay

Run from `research/rsd` with Python 3 and a C++17 compiler. The first command checks the losslessly packed logs. The second checks an existing directory of uncompressed runs. Both build a single temporary executable and compare every output row. Use `--write` only to regenerate the three tables.

```sh
python3 -B tc/survival/audit/check.py
python3 -B tc/survival/audit/check.py --raw "$SURVIVE"
```

[check.py](check.py) uses the study's [log decoder](../readlogs.py) and an independent [event replay](replay.cc). It compares the stripped stdout of all 30 jobs to the archived [window](../../cross/window/long.tar.xz) and [route](../../cross/route/long.tar.xz) runs. Replacing L timestamps with the earlier Q prefix and dropping A records also reproduces all 12 [prior service logs](../../cross/votes/served.tar.xz) by SHA-256. Both exit and repeat match [prior per-image totals](../../cross/votes/programs.csv) for updates, regular requests, providers, pre-override errors and changed votes.

## Ordering checks

For each image and mode begin with zero tags, no allocated generations, zero counters and empty directories. The first recorded read in each run follows initialization. Recompute all three keys from the packet PC, updated history and mode by chunk folding. On regular requests the [monitor](../watch.svh) also asserts that saved lookup keys and history agree with training.

Merge regular requests in lookup order with **all** training records, including nonregular requests. A lookup sees allocations strictly earlier than its read tick. A tag written at tick t appears at t+1. A counter update at t samples the pre-edge counter, commits at t+1 and first appears at t+2. An update already saturated in the requested direction produces no assignment. This detail matters for consecutive writes to the same counter. The replay follows [BranchPredictionTable](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/BranchPredictionTable.sv), including delayed weak initialization on allocation. The base updates on every request. A short provider updates the row given by its training key even if ownership has changed.

Check every outgoing tag and sign at allocation against reconstructed state. With a regular base or short provider, require the longest matching short bank or base to agree with the recorded provider and verify both prediction and alternate. With provider 4 verify the alternate. The two longest banks' allocations are unobserved, so the replay takes the winning IDs above 3 from the log. The replay uses recorded allocations and does not infer the usefulness policy or random allocation choice.

## Lifetimes

[life.csv](life.csv) counts all generations and regular provider wins. A same-tag allocation begins a new generation. An initial zero tag can win implicitly. Its replacement never counts as an eviction or contributes a directory entry. Once allocated, even a zero tag is real. Each lookup credits the generation present on its read edge. A subsequent change by training time increments `changed_at_train`. Only the selected provider earns a use, even when its alternate agrees or a later override changes the direction. A different allocating packet increments `other_owner` for real providers. `beat_alt` and `lost_alt` compare pre-override prediction against the alternate on the actual outcome.

Over the 30 jobs, 59,693 allocations produced 48,156 replacements, including 101 same-tag replacements. Of the replaced generations, 24,721 had no regular winning use. Another 1,609 were still unused among 11,537 live at cutoff. The share unused at displacement rose from 29.6% at width 4 to 38.8% at width 8 and 57.2% at width 16. The 6,346,756 regular short-provider wins included 80,624 implicit hits. In 197 cases a provider's generation changed between lookup and training. The five modes reuse the same six inputs.

## Displaced votes

[demand.csv](demand.csv) checks only regular lookups in short banks longer than the recorded provider. `shadow` holds the last displaced generation in each bank and row. `all` holds the latest displaced generation per complete bank, row and tag. A resident tag in these banks would contradict provider selection. The two corresponding `_longest` cases retain just the longest match per lookup. [The single slot](../SLOT.md) keeps the globally latest outgoing nonzero tag, bank, row and sign. Zero leaves that slot unchanged. It supplies at most one candidate. `resident_at_train` counts matches whose tag has returned by the pre-edge training tick.

[longest.csv](longest.csv) aggregates these mutually exclusive bank choices within each mode and directory. `wrong` counts backed-up direction errors on matched lookups. It is an optimistic coverage ceiling. `disagree` counts outgoing signs differing from the backed-up direction. Of those, `fix` would correct a wrong direction and `harm` would spoil a correct direction. Their sum must equal `disagree`. The `same_` fields restrict to the allocating packet after bank selection. `overridden` and `override_` restrict to observable pre-override versus backed-up changes. The L stream cannot reveal loop selections that agree. **All totals here precede loop-priority filtering.** The separate Y capture is needed for exact arbitration.

For exit, the per-row shadow matches 306,661 requests with 9,329 errors. Its signs disagree 15,237 times, correcting 4,083 directions and spoiling 11,154. For repeat they disagree 25,618 times, correcting 4,352 and spoiling 21,266. Even restricting these cases to the same allocating packet leaves 4,328 corrections against 21,175 spoiled directions for repeat. Both generous directories spoil more than they correct in each mode aggregated over the six images. The single slot likewise corrects 165 and spoils 629 on exit, versus 139 and 388 on repeat. Small exceptions occur by image. These are held-stream sign comparisons without training the displaced counters or changing fetch. They give no measured cycle effect.
